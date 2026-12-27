---
description: Draft and validate an active Feature SPEC (SPEC-XXX) from a Lean PRD (PRD-XXX)
---

# Workflow: `/prd-to-spec`

1. Read `AGENTS.md`, `artifacts/specs/spec-index.md`, and the target Lean PRD (`artifacts/prds/prd-XXX-<slug>.md`).
2. Identify **only** the touched `CAP-XX` files in `artifacts/specs/baseline/` and read them. Do not load unrelated capability baselines.
3. Follow `.harness/prompts/writer.md` to draft `artifacts/specs/active/spec-XXX-<slug>.md` using `artifacts/specs/active/feature-spec-template.md`, allocating the next free `FR-XXX` / `NFR-XXX` IDs within each `CAP-XX` range.
4. Complete the SPEC PRD-to-SPEC Coverage Matrix: every concrete PRD `In Scope` bullet must map to one or more defined, testable FR/NFR requirements; no `Out of Scope` item may be implemented.
5. Update `artifacts/specs/spec-index.md` Section 3 (Feature Ledger) with a status matching the SPEC (`Draft` for a draft SPEC; `Active` for `Ready for Dev` or `In Verification`), list every claimed ID in `Reserved FR/NFR IDs`, and record the exact delta IDs.
6. Run the deterministic linter:
   ```bash
   python3 .harness/validate_spec.py artifacts/specs/active/spec-XXX-<slug>.md artifacts/prds/prd-XXX-<slug>.md artifacts/specs/spec-index.md
   ```
7. Review the generated SPEC against `.harness/prompts/critic.md`. Fix any issues and re-run `validate_spec.py` until it passes with exit code `0`.
8. After critic approval, change the SPEC status from `Draft` to `Ready for Dev` and the Feature Ledger status from `Draft` to `Active`. Keep the complete Reserved FR/NFR IDs list intact and run `validate_spec.py` once more to verify the status transition.
