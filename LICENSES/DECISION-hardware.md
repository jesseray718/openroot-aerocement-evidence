# Hardware layer license election — HELD (per maintainer decision 2026-12-27; see record below)
#
# Per the dissemination brief, TWO candidate structures are prepared for `hardware/**`:
#
# Option W — CERN-OHL-W-2.0 (weakly reciprocal hardware license)
#   Official text: https://cern-ohl.web.cern.ch/licences/CERN-OHL-W-2.0.txt
#   Chosen when: designs may be manufactured/fabricated downstream and reciprocal
#   sharing of design files (not merely documentation) is desired.
#
# Option S — Creative Commons CC-BY-SA-4.0 (same license as the docs layer)
#   Official text: https://creativecommons.org/licenses/by-sa/4.0/legalcode.en
#   Chosen when: simplicity/uniformity across the repo matters more than hardware-specific
#   reciprocity; CC-BY-SA is jurisdiction-neutral and widely understood.
#
# MECHANISM WHILE PENDING: hardware files carry the SPDX expression
#     SPDX-License-Identifier: CC-BY-SA-4.0 OR CERN-OHL-W-2.0
# which lets any downstream user pick either license TODAY. Once the maintainer decides,
# the OR-expression collapses to the single chosen identifier in: (a) every hardware file
# header, (b) .reuse/dep5, and (c) this file (record decision + date + decider here).
#
# DECISION RECORD (partial, per maintainer closeout 2026-12-27):
# - Docs layer CONFIRMED CC-BY-SA-4.0; software layer CONFIRMED GPL-3.0-or-later; both with
#   explicit no-patents posture (licenses confer only the rights stated in their texts).
# - HARDWARE ELECTION HELD: CERN-OHL-W-2.0 remains the candidate ONLY IF reciprocal
#   design-file sharing is desired; otherwise the election stays pending a SEPARATE decision
#   record. No royalty license is adopted in the public bundle automatically.
# - Copyright/maintainer: Jesse Ray McMillen (GitHub: jesseray718), single holder.
# Final election still requires: decider, date, rationale, OR-expression collapse, and
# vendored official text (instructions above remain in force).
#
# FINAL DECISION RECORD: [HELD — pending separate decision record]
#
# VENDOR-INSTRUCTION: at decision time, download the verbatim official text from the URL
# above into this directory (e.g. CERN-OHL-W-2.0.txt or CC-BY-SA-4.0.txt), record the
# retrieval date + SHA-256 of the fetched text, and delete the losing option's stub note.
