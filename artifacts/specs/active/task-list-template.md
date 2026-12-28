# TASKS-XXX: <Feature Title>
<!-- TASK suffix must match its parent PRD-XXX and SPEC-XXX suffix. -->
- **Parent PRD:** PRD-XXX (`artifacts/prds/prd-XXX-<slug>.md`)
- **Active SPEC:** SPEC-XXX (`artifacts/specs/active/spec-XXX-<slug>.md`)
- **Target Capabilities:** CAP-XX (`baseline/cap-XX-<slug>.md`), CAP-YY (`baseline/cap-YY-<slug>.md`)
- **SPEC Status Gate:** Ready for Dev *(do not generate tasks from a `Draft` SPEC)*
- **Last Updated:** YYYY-MM-DD

> **Template Rules:**
> - **Group by Capability (`CAP-XX`), scope tasks by deliverable/PR size** (typically 0.5–2 days each) — avoid one giant task per capability and avoid unnecessary 1-to-1 micro-tasks.
> - A single task **may tag multiple closely related `FR-XXX`/`NFR-XXX` IDs** (e.g., `[SPEC-XXX][FR-001][FR-002][NFR-001]`) when they share the same component, workflow, or test suite.
> - Every active (`[NEW]`, `[MODIFIED]`, `[DEPRECATED]`) `FR-XXX` and `NFR-XXX` in the SPEC must appear in at least one **Implementation** task and one **Test/Verification** task.
> - NFRs may be attached to relevant FR tasks' `Done when:` criteria or grouped into a shared cross-cutting verification task.
> - Do **not** create tasks for PRD `Out of Scope` items, Spec-Level Non-Goals, or IDs marked `(unused; retired)`.
> - All commits and automated tests for a task must include the bracketed tags `[SPEC-XXX][FR-XXX]` (or `[SPEC-XXX][NFR-XXX]`).
> - **Archiving:** This is a reference task list owned by engineering. When `SPEC-XXX` moves from `artifacts/specs/active/` to `artifacts/specs/archive/` (Merged or Abandoned), move `tasks-XXX-*.md` to `artifacts/specs/archive/` alongside it.

## 1. PRD-to-Task Traceability Summary `[MANDATORY]`
> Verify that every `PRD In-Scope Outcome` from the SPEC's Coverage Matrix is covered by one or more task IDs.

| PRD In-Scope Outcome (verbatim) | Mapped Requirement IDs | Mapped Task IDs | Status |
| :--- | :--- | :--- | :--- |
| <Copy from SPEC Coverage Matrix> | `FR-XXX`, `FR-YYY`, `NFR-XXX` | `T-01`, `T-02` | Pending \| Done |

## 2. Implementation Tasks (Grouped by Capability) `[MANDATORY]`

### Target: CAP-XX (<Capability Domain>)

- [ ] **T-01** `[SPEC-XXX][FR-XXX][FR-YYY]` — <Short imperative deliverable/PR title>
  - **Type:** Implementation | Interface | Migration | Deprecation
  - **Depends on:** None | `T-XX`
  - **Target Layer / Files:** <Module, API, UI component, or config key>
  - **Done when:**
    - `FR-XXX`: <Testable completion condition matching the SPEC requirement>
    - `FR-YYY`: <Testable completion condition matching the SPEC requirement>
- [ ] **T-02** `[SPEC-XXX][FR-XXX][FR-YYY]` — <Short imperative test/verification title>
  - **Type:** Test
  - **Depends on:** `T-01`
  - **Verification Method:** Unit | Integration | Acceptance (Gherkin/EARS) | Manual
  - **Done when:**
    - `FR-XXX`: <Automated test tagged `[SPEC-XXX][FR-XXX]` passes>
    - `FR-YYY`: <Automated test tagged `[SPEC-XXX][FR-YYY]` passes>

### Cross-Cutting / Shared NFR Verification *(use when NFRs span multiple tasks)*
- [ ] **T-03** `[SPEC-XXX][NFR-XXX][NFR-YYY]` — <Shared benchmark, security, or resource verification title>
  - **Type:** Test | Benchmark | Security Check
  - **Depends on:** `T-01`
  - **Verification Method:** Automated test | Load/Resource benchmark | Security scan
  - **Done when:**
    - `NFR-XXX`: <Measurable threshold from SPEC verified and evidence recorded>
    - `NFR-YYY`: <Measurable threshold from SPEC verified and evidence recorded>

## 3. Verification Gate Checklist (`Ready for Dev` -> `In Verification`) `[MANDATORY]`
- [ ] Every active `FR-XXX` and `NFR-XXX` in `SPEC-XXX` has all Implementation and Test tasks checked off.
- [ ] Every PRD `In Scope` outcome in Section 1 has status `Done`.
- [ ] Commits / PR diff and automated tests reference `[SPEC-XXX][FR-XXX]` / `[SPEC-XXX][NFR-XXX]`.
- [ ] No PRD `Out of Scope` items were implemented.
- [ ] SPEC status updated to `In Verification` (Feature Ledger in `artifacts/specs/spec-index.md` remains `Active`).
