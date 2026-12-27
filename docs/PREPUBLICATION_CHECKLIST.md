<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# Pre-publication checklist

Every item must be checked off (with date + initials recorded below) BEFORE `git push`, Zenodo
deposit, or any external sharing. Nothing in this repository has been pushed or published; no
service has been contacted. Items 1–5 are mandated by the dissemination brief; 6–8 are project
discipline carry-overs.

## 1. Secret scan — MANDATORY, run again immediately before publication

- [ ] Run a content scan over the staged tree: private-key headers, `ssh-rsa AAAA`, GitHub PAT
      patterns (`ghp_…`), AWS access-key patterns (`AKIA…`), `.env` contents, bearer tokens.
      (CI's secret-pattern guard covers key/PAT/AWS shapes; extend locally for anything else.)
- [ ] Re-run the NAME screen used during intake (`ssh/`, `id_*`, `*.pem`, `.env`, `credential*`,
      `token*`, `secret*`) against the staged tree — filename matches are blocking regardless of
      content scan result.
- [ ] Confirm `SECRET_PATHS.txt` and `_work/` registers are NOT inside the repo tree (they list
      quarantined paths; publishing the list itself aids attackers).
- [ ] Confirm no file under `docs/sections/` quotes quarantined content (they quote paths only —
      spot-check by grepping for known quarantine directory names in prose contexts).
- Recorded: ________________ (date/initials)

## 2. License decision — MANDATORY

Status per maintainer closeout **2026-12-27**: docs layer CONFIRMED CC-BY-SA-4.0; software layer
CONFIRMED GPL-3.0-or-later (explicit no-patents posture: licenses confer only rights stated in
their texts); hardware election **HELD** pending a separate decision record — CERN-OHL-W-2.0 stays
candidate only if reciprocal design-file sharing is desired; no royalty license adopted in the
public bundle.

- [ ] Hardware layer final election completed and recorded in `LICENSES/DECISION-hardware.md`
      (CERN-OHL-W-2.0 vs CC-BY-SA-4.0): decider, date, rationale. *(HELD as of 2026-12-27)*
- [ ] Official text of the elected hardware license vendored into `LICENSES/` from the URL in the
      stub; retrieval date + SHA-256 of the fetched text recorded; losing stub note deleted.
- [x] Software layer confirmed: **GPL-3.0-or-later** (2026-12-27). Docs layer confirmed:
      **CC-BY-SA-4.0** (2026-12-27). Recorded in `LICENSES/README.md`.
- [ ] All OR-expressions collapsed to single identifiers once the hardware election lands:
      hardware file headers, `.reuse/dep5`, `CITATION.cff`, `.zenodo.json`, `LICENSES/README.md`.
- [ ] `reuse lint` clean (CI job currently informational — make it blocking once elections land).
- Recorded: licensing status update applied 2026-12-27 (JRM); final hardware election PENDING.

## 3. Copyright holder name — MANDATORY

- [x] Copyright string locked per 2026-12-27 decision: **Jesse Ray McMillen (GitHub:
      jesseray718)** applied to file headers across all layers, `.reuse/dep5` stanzas,
      `CITATION.cff` authors, `.zenodo.json` creators, `CODEOWNERS` handles, `Upstream-Contact`.
      Conflicting collective/royalty headers must be quarantined/archived, never mixed in (none
      present at adoption time; re-screen before push).
- [ ] Remaining `[PENDING …]` fields resolved where they are NOT deliberate hold markers:
      `CITATION.cff` date-released/repository-code/commits, `.zenodo.json` upload_type/license/
      publication_date, `.reuse/dep5` Source URL — all legitimately PENDING under hold-release
      until the remote exists and external verification completes (SECURITY.md "Maintainer
      offline actions").
- [ ] Grep gate: `grep -rn "PENDING" .` returns nothing outside historical decision records and
      the deliberate hold markers listed above.
- Recorded: holder string applied 2026-12-27 (JRM); hold-marker exceptions enumerated above.

## 4. Removal of unsupported numbers — MANDATORY

- [ ] The **131.8 kW** figure (and its kin: "134% efficiency", "COP 21972", ">220% service
      multiplier", "30 m stack") appears NOWHERE in this repo except where explicitly named as a
        REMOVAL TARGET in prose (e.g., checklist text above, Section F/A findings). Verify with:
      `grep -rniE "131\.8|21972|134%|220%" docs/ hardware/ README.md` — hits must be in
      removal-context sentences only.
- [ ] Every surviving quantitative claim carries an [M]/[S]/[L]/[A] label traceable to a cited
      path, a committed script, or a declared assumption. No bare numbers in tables.
- [ ] Denominator rule spot-check: no ratio is called COP/efficiency without its definition
      string attached (ledger AC-T-011/012 discipline). R_th-class values carry the standing
      waste/exhaust-heat-conditional label (maintainer decision 2026-12-27; see Section E).
- [ ] Retired-figure register `docs/DEPRECATIONS.md` complete: any newly retired number gets a
      row there with its upstream appearance class; no public correction blast is issued.
- Recorded: deprecation register created 2026-12-27 (JRM); 131.8 kW retirement locked.

## 5. What was held out — MANDATORY disclosure section

- [ ] Public statement (README "Provenance & exclusions" section) records that: credential-like
      files were identified by name-screen only, never opened beyond hashing, listed by path in an
      internal register kept OUT of the public repo, and excluded from every artifact; upstream
      corpus was cited-by-path but not vendored (mixed/unclear licenses); round-1 outputs remain
      at their original paths untouched.
- [ ] No held-out content's NAME appears in any issue template, log sample, or figure caption.
- Recorded: ________________ (date/initials)

## 6. Verification suite green

- [ ] `bash scripts/ci_run_sims.sh` exits 0 from a clean clone; sim9 prints TOTAL with zero
      **FAIL** rows; regenerated figures match committed ones (SVG text diff).
- Recorded: ________________ (date/initials)

## 7. Measurement-status honesty pass

- [ ] README states plainly: zero measured values exist in the underlying corpus; every result is
      theoretical/derived; the cheapest conclusion-changing measurement is named (Section B E1 /
      film-thickness coupon).
- Recorded: ________________ (date/initials)

## 8. Final gate sequence (order matters)

1. items 1→5 complete and recorded above
2. fresh-clone test of item 6
3. create remote; push WITHOUT history of any quarantined blob (`git log --all --diff-filter=A --name-only | grep -iE "ssh|pem|env"` must be empty)
4. deposit to Zenodo only after `.zenodo.json` PENDING fields resolved and item 1 re-run against
   the deposited archive contents.

- Recorded: ________________ (date/initials)
