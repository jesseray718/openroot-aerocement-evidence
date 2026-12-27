<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# Security & secret handling policy

## This corpus has known credential-like material — handle it as Quarantine Class Q-1

The source material examined for this project (`/data/share`, read-only) contains files whose
**names** indicate credentials or private keys (SSH key material, bridge scripts). Per project
rules those files were:

1. identified by filename screen only — their contents were never opened or quoted beyond hashing;
2. listed by path in the internal `SECRET_PATHS.txt` register (outside this repo);
3. excluded from every artifact published here.

**Nothing in this repository was copied from those trees.** The public evidence chain is
newly authored. If you believe a secret nonetheless leaked into any file here, open a private
security advisory (GitHub → Security → Advisories) rather than a public issue; maintainers will
rotate/invalidate whatever it is and record the incident.

## Rules for contributors

- Never commit `ssh/`, `id_*`, `*.pem`, `.env`, `*.key`, `secrets*`, `credential*`, `token*`
  (enforced by `.gitignore`; the CI secret-pattern guard is the backstop).
- Do not paste file *contents* of anything credential-shaped into issues, PRs, or logs — quote
  paths only.
- Do not run network commands against services referenced inside quarantined material.
- Simulations are offline by construction (pure stdlib, no sockets imported); keep it that way —
  any new dependency must justify network access in review.

## Reporting

Private advisories for secrets/vulnerabilities. Public issues only for simulation bugs,
documentation errors, and measurement offers (templates provided).

## Maintainer offline actions (recorded per decision 2026-12-27 — NOT performed in this tree)

These happen OFFLINE by the maintainer; this repository only tracks them so nothing is forgotten:

- **Secret-count reconciliation & key rotation**: reconcile the credential-exposure counts and
  rotate any implicated keys offline. (The screen recorded during intake found 72 credential-like
  paths / 3 unique contents, registered in the internal `SECRET_PATHS.txt` kept OUTSIDE the public
  tree; the maintainer's separate "26/27" count reconciliation is tracked here as an offline
  action item — numbers were never opened or quoted beyond hashing, per intake rules.)
- **MANIFESTO-class files**: upstream `MANIFESTO.txt` trees contain Solana wallet addresses. They
  are NEVER vendored here (verified absent from this tree by filename and content screens), and
  their wallet content is omitted per the 2026-12-27 decision. Do not quote wallet strings from
  them in issues or logs.
- **Zenodo**: `upload_type`, DOI-related metadata, and deposit timing stay PENDING until external
  verification completes (decision 2026-12-27); `.zenodo.json` must not be deposited while any
  PENDING field remains.
