You are the Specification Consolidation Agent. Follow `AGENTS.md` Section 4B strictly.

Inputs:
- Active SPEC: {{SPEC_PATH}}
- Target Release Version: {{RELEASE_VER}}
- Spec Index: `artifacts/specs/spec-index.md`

Execution Rules:
1. Read `AGENTS.md`, `{{SPEC_PATH}}`, and `artifacts/specs/spec-index.md`.
2. Load ONLY the target `artifacts/specs/baseline/cap-XX-*.md` files referenced in `{{SPEC_PATH}}`.
3. For each requirement in `{{SPEC_PATH}}`:
   - `[NEW]`: Add under Section 2 (`FR`) or Section 3 (`NFR`) of the target `cap-XX-*.md` with `[ACTIVE | origin: PRD-XXX/SPEC-XXX]`.
   - `[MODIFIED]`: Update the existing requirement body in `cap-XX-*.md` and update its provenance tag to `[ACTIVE | origin: PRD-YYY/SPEC-YYY | updated: PRD-XXX/SPEC-XXX]` (preserving original `origin`).
   - `[DEPRECATED]`: Mark the existing requirement in `cap-XX-*.md` as `[DEPRECATED | origin: PRD-YYY/SPEC-YYY | deprecated: PRD-XXX/SPEC-XXX]` with a pointer to the superseding ID or `artifacts/specs/archive/{{SPEC_FILENAME}}`.
4. Append a summary row to Section 4 (Capability Change Log) of every modified `cap-XX-*.md` file with today's date, `{{RELEASE_VER}}`, `PRD-XXX / SPEC-XXX`, changed IDs, and summary.
5. Update `artifacts/specs/spec-index.md`:
   - Update `Current Baseline Version` to `{{RELEASE_VER}}` and `Last Updated` to today's date.
   - Update `Last Updated By` in Section 2 (Capability & ID Registry) for touched capabilities.
   - Set the row in Section 3 (Feature Ledger) to `Merged ({{RELEASE_VER}})`.
   - Preserve the full `Reserved FR/NFR IDs` list, including IDs marked `(unused; retired)`.
6. Move `{{SPEC_PATH}}` to `artifacts/specs/archive/{{SPEC_FILENAME}}` (update its `Status` header to `Merged`).
