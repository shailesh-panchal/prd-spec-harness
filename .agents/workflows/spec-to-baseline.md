---
description: Consolidate a shipped Feature SPEC (SPEC-XXX) into capability baselines and archive it
---

# Workflow: `/spec-to-baseline`

1. Read `AGENTS.md`, `artifacts/specs/spec-index.md`, and the target active spec (`artifacts/specs/active/spec-XXX-<slug>.md`).
2. Load **only** the target `artifacts/specs/baseline/cap-XX-*.md` files referenced by the active spec.
3. Follow `.harness/prompts/merger.md` to:
   - Merge `[NEW]`, `[MODIFIED]`, and `[DEPRECATED]` requirements into the target `cap-XX-*.md` files with proper provenance tags.
   - Append a summary row to each modified capability's Change Log.
   - Update `artifacts/specs/spec-index.md` (`Current Baseline Version`, `Last Updated`, `Last Updated By`, and Feature Ledger row set to `Merged (vX.Y)`).
   - Preserve the full `Reserved FR/NFR IDs` list, including IDs marked `(unused; retired)`.
   - Move `artifacts/specs/active/spec-XXX-<slug>.md` to `artifacts/specs/archive/spec-XXX-<slug>.md` with `Status: Merged`.
4. Run the merge validator:
   ```bash
   python3 .harness/validate_merge.py SPEC-XXX spec-XXX-<slug>.md vX.Y
   ```
5. Fix any reported errors and re-run until `validate_merge.py` passes with exit code `0`.
