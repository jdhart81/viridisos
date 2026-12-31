# Changelog

## Unreleased

- `GET /nodes` serves every canon result as a node: decisions, building blocks and
  the data tests that support or contradict a decision node's assumptions.
- Preview and certify API responses now carry a `share` block beside the
  result: the open source link, how anyone can verify or recompute it for free,
  and where to run their own. It sits outside the certificate, so nothing that
  is hashed or signed changes.

## 0.1.3 — successor DOI intake refresh

- Binds the seven-paper read-only research intake to verified public Canon
  commit `792f246ef46c7316cd5353cf83874ab454bbe02a` and the seven
  CC-BY-4.0 release-reconciled Zenodo successor DOIs.
- Adds public CI across Python 3.10 and 3.12 plus software citation metadata.
- Keeps every result at `BACKLOG_NO_WRAPPER`; DOI publication does not imply a
  product adapter, certification readiness, or Canon-spine admission.

## 0.1.2 — sealed local release candidate

- Keeps release verification outside the candidate tree so caches and build
  metadata cannot drift the sealed payload.
- No runtime, research-intake, or module behavior changes from 0.1.1.

## 0.1.1 — local release candidate

- Adds a read-only seven-paper research-intake registry for the 2026-08-15 wave.
- Preserves all seven results as `BACKLOG_NO_WRAPPER`; no product or spine
  readiness is inferred from publication or formal proof.
- Corrects package metadata for current PEP 639 tooling and clarifies that the
  demo performs local recomputation of a self-rooted development certificate.

## 0.1.0 — local release candidate

- Defines the Apache-2.0 reference-runtime payload and CC-BY-4.0 documentation.
- Adds contribution, conduct, security, governance, roadmap, support, and mark
  boundaries.
- Packages the open runtime, reference modules, API, and tests while excluding
  production trust-root, mark authorization, settlement, and deployment assets.

This entry records a local candidate. It does not claim a public repository,
package release, production deployment, or outside adoption.
