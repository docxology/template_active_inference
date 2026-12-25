# AGENTS — Discussion Outlook

Local automation guidance for the `discussion_outlook` IMRaD **Discussion** section.

- **Scope:** manuscript prose fragments for this section only.
- **Invariants:** every quantitative claim must trace to a generated artifact
  (validated by `src/gates/claim_ledger.py` via `validate_manuscript`); do not introduce
  unbound numbers or fabricated citations.
- **Rendering:** fragments here are assembled by the rendering pipeline; edit the
  source fragments, never the assembled `output/` copies.
- **Tracks:** keep cross-track (analytical / pymdp / sheaf) claims consistent.
