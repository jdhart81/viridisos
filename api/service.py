"""ViridisOS service + pure request dispatch (L4 seam).

Holds the registry + certifier and exposes the platform operations. `dispatch()` is a
pure function (method, path, body) -> (status, dict) so it is testable without sockets;
`app.py` wraps it in a stdlib HTTP server. No business logic lives in the transport layer.

Endpoints:
  GET  /modules
  GET  /research-kernels
  GET  /auto-kernels              kernels the canon entered from PROVEN engine results
  GET  /nodes                     every canon result as a decision, building-block or evidence node
  POST /modules/{id}/preview      {inputs}
  POST /modules/{id}/certify      {subject, inputs}
  POST /certificates/verify       {certificate_id, module_id, inputs}
  GET  /standard
"""

from __future__ import annotations

from typing import Optional

from runtime.module import CertifyBlocked
from runtime.registry import ModuleRegistry
from runtime.canon_kernel_registry import CanonKernelRegistry
from runtime.canon_auto_kernels import CanonAutoKernels
from certification.certifier import Certifier
from certification.standard import STANDARD


SOURCE_URL = "https://github.com/jdhart81/viridisos"
PRODUCT_URL = "https://viridisconservation.com/viridisos"


def share_block(kind: str, module_id: str, certificate_id: str = "") -> dict:
    """What travels with a result so whoever receives it can check it and run their own.

    Kept outside the certificate itself, so it never changes what is hashed or signed.
    """
    block = {
        "source": SOURCE_URL,
        "run_your_own": PRODUCT_URL,
        "license": "Apache-2.0",
    }
    if kind == "certificate":
        block["verify"] = {
            "how": "POST /certificates/verify with certificate_id, module_id and the same inputs, "
                   "or recompute the module from the open source. Free, no account needed.",
            "certificate_id": certificate_id,
            "module_id": module_id,
        }
        block["note"] = ("Certificates from this reference runtime are self-rooted development "
                         "certificates, not authoritative Viridis certificates.")
    else:
        block["note"] = "This is a preview, not a certificate. Recompute it from the open source."
    return block


class ViridisOSService:
    def __init__(self, registry: ModuleRegistry, certifier: Optional[Certifier] = None,
                 research_registry: Optional[CanonKernelRegistry] = None,
                 auto_kernels: Optional[CanonAutoKernels] = None):
        self.registry = registry
        self.certifier = certifier or Certifier()
        self.research_registry = research_registry or CanonKernelRegistry()
        self.auto_kernels = auto_kernels or CanonAutoKernels()
        self._issued = {}   # certificate_id -> Certificate (for verify-by-id)

    def list_modules(self) -> dict:
        return {"modules": self.registry.list_modules()}

    def list_research_kernels(self) -> dict:
        return self.research_registry.as_dict()

    def list_auto_kernels(self) -> dict:
        return self.auto_kernels.as_dict()

    def preview(self, module_id: str, inputs: dict) -> dict:
        module = self.registry.get(module_id)
        try:
            return module.preview(inputs).to_dict()
        except KeyError as e:
            raise ValueError(f"missing required input: {e.args[0]}") from e

    def certify(self, module_id: str, subject: str, inputs: dict) -> dict:
        module = self.registry.get(module_id)
        try:
            cert = self.certifier.issue(module, subject=subject, inputs=inputs)
        except KeyError as e:
            raise ValueError(f"missing required input: {e.args[0]}") from e

        self._issued[cert.certificate_id] = cert
        return cert.to_dict()

    def verify(self, certificate_id: str, module_id: str, inputs: dict) -> dict:
        cert = self._issued.get(certificate_id)
        if cert is None:
            return {"valid": False, "reason": "unknown certificate_id"}
        module = self.registry.get(module_id)
        return {"valid": self.certifier.verify(cert, module, inputs)}

    def standard(self) -> dict:
        return STANDARD


def dispatch(service: ViridisOSService, method: str, path: str, body: Optional[dict]) -> tuple[int, dict]:
    if body is None:
        body = {}

    if not isinstance(body, dict):
        return 400, {
            "error": "bad request",
            "detail": "body must be a JSON object",
        }

    parts = [p for p in path.strip("/").split("/") if p]

    try:
        if method == "GET" and path == "/modules":
            return 200, service.list_modules()

        if method == "GET" and path == "/research-kernels":
            return 200, service.list_research_kernels()

        if method == "GET" and path == "/auto-kernels":
            return 200, service.list_auto_kernels()

        if method == "GET" and path == "/nodes":
            nodes = service.auto_kernels.nodes()
            return (200, nodes) if nodes is not None else (404, {"error": "no node register in this canon release"})

        if method == "GET" and path == "/standard":
            return 200, service.standard()

        if method == "POST" and len(parts) == 3 and parts[0] == "modules" and parts[2] == "preview":
            inputs = body.get("inputs", {})
            if not isinstance(inputs, dict):
                return 400, {
                    "error": "bad request",
                    "detail": "inputs must be a JSON object",
                }

            result = service.preview(parts[1], inputs)
            return 200, {**result, "share": share_block("preview", parts[1])}

        if method == "POST" and len(parts) == 3 and parts[0] == "modules" and parts[2] == "certify":
            inputs = body.get("inputs", {})
            if not isinstance(inputs, dict):
                return 400, {
                    "error": "bad request",
                    "detail": "inputs must be a JSON object",
                }

            cert = service.certify(
                parts[1],
                body.get("subject", ""),
                inputs,
            )
            return 200, {**cert, "share": share_block("certificate", parts[1], cert["certificate_id"])}

        if method == "POST" and path == "/certificates/verify":
            inputs = body.get("inputs", {})
            if not isinstance(inputs, dict):
                return 400, {"error": "bad request", "detail": "inputs must be a JSON object"}

            return 200, service.verify(
                body.get("certificate_id", ""),
                body.get("module_id", ""),
                inputs,
            )

        return 404, {"error": "not found"}

    except CertifyBlocked as e:
        return 409, {"error": "blocked", "detail": str(e)}  # A-1/A-3 → 409 Conflict

    except KeyError as e:
        return 404, {"error": "not found", "detail": str(e)}

    except (ValueError, TypeError) as e:
        return 400, {"error": "bad request", "detail": str(e)}
