---
description: Generate a reference engineering task list (TASKS-XXX) from an approved Feature SPEC (SPEC-XXX) and its parent PRD
---

# Workflow: `/spec-to-task`

1. Read `AGENTS.md`, the parent Lean PRD (`artifacts/prds/prd-XXX-<slug>.md`), and the target active SPEC (`artifacts/specs/active/spec-XXX-<slug>.md`).
2. **Prerequisite Gate:** Confirm the SPEC has `- **Status:** Ready for Dev`, a complete **PRD-to-SPEC Coverage Matrix**, and no unresolved open questions. If the SPEC is still `Draft` or has open questions, stop and report the blockers (use `/prd-to-spec` to resolve them first).
3. Follow `.harness/prompts/task-planner.md` and `artifacts/specs/active/task-list-template.md` to generate `artifacts/specs/active/tasks-XXX-<slug>.md`:
   - Group tasks under `### Target: CAP-XX (<Capability Domain>)` matching the SPEC.
   - Scope tasks as reviewable, PR-sized vertical slices (0.5–2 days each); allow multi-ID bracketed tagging (`[SPEC-XXX][FR-001][FR-002][NFR-001]`) for closely related requirements.
   - Ensure every active (`[NEW]`, `[MODIFIED]`, `[DEPRECATED]`) `FR-XXX` and `NFR-XXX` appears in at least one **Implementation** task and one **Test/Verification** task, with objective per-requirement `Done when:` criteria.
   - Do **not** include PRD `Out of Scope` items, Spec-Level Non-Goals, or IDs marked `(unused; retired)`.
   - Populate Section 1 (`PRD-to-Task Traceability Summary`) and verify 100% coverage of all PRD `In Scope` outcomes.
4. Do **not** modify `artifacts/specs/spec-index.md` or change the SPEC status from `Ready for Dev`.
5. Hand off `artifacts/specs/active/tasks-XXX-<slug>.md` to engineering as a reference task list; engineering owns execution and tracking and carries `[SPEC-XXX][FR-XXX]` / `[SPEC-XXX][NFR-XXX]` tags into commits and tests.
6. **Archiving:** When `SPEC-XXX` moves from `artifacts/specs/active/` to `artifacts/specs/archive/` (Merged or Abandoned), move `tasks-XXX-<slug>.md` to `artifacts/specs/archive/` alongside it.
