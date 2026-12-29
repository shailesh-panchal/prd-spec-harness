---
marp: true
theme: default
paginate: true
title: PRD, SPEC, and Engineering Workflows
description: A walkthrough of the repository's three agent workflows
---

# From Product Intent to Verified Requirements

## How this repository's workflows move work forward

`PRD → SPEC → TASKS → Implementation → Capability Baseline`

Each workflow has a clear input, gate, output, and traceability responsibility.

---

# The workflow map

| Workflow | Starts with | Produces / changes |
| --- | --- | --- |
| `/prd-to-spec` | Ready Lean PRD | Active Feature SPEC + Feature Ledger |
| `/spec-to-task` | Ready for Dev SPEC | Engineering reference task list |
| `/spec-to-baseline` | Shipped and verified SPEC | Updated baselines + archived SPEC |

The SPEC is the bridge: it turns product outcomes into testable requirements, then those requirements drive implementation and eventually become baseline behavior.

---

# 1. `/prd-to-spec`: define the feature contract

**Purpose:** Turn a Lean PRD into a testable delta SPEC.

**Inputs:** `AGENTS.md`, engineering profile, matching PRD, `spec-index.md`, and only the affected capability baselines.

**Before drafting:**

- Product and engineering configuration must be concrete.
- PRD must include measurable goals, actors, scope, non-goals, constraints, dependencies, and decisions/open questions.
- Every in-scope outcome must be capable of mapping to a testable requirement.

---

# `/prd-to-spec`: review, draft, validate

1. Propose requirements grouped by capability, with acceptance criteria and PRD traceability.
2. Present open questions and decisions needed; wait for human review before claiming IDs.
3. After approval, draft the SPEC and map every PRD in-scope outcome.
4. Sync claimed IDs, deltas, and status in the Feature Ledger.
5. Run the validator and critic review; fix and revalidate.

**Output:** A `Draft` SPEC while decisions remain, or `Ready for Dev` after review and resolution of all open questions.

**Guardrail:** PRDs are write-once inputs in this workflow. Ask the human to update a PRD separately if it needs changes.

---

# 2. `/spec-to-task`: plan implementation work

**Purpose:** Turn an approved SPEC into a practical engineering checklist.

**Inputs:** Parent PRD, `Ready for Dev` SPEC, task planner prompt, and task-list template.

**Prerequisite gate:** The SPEC must have a complete PRD-to-SPEC coverage matrix and no unresolved open questions. If it is still Draft, return to `/prd-to-spec`.

---

# `/spec-to-task`: produce traceable tasks

- Group tasks by the same capability areas as the SPEC.
- Split work into reviewable vertical slices, typically 0.5–2 days.
- Cover every active FR/NFR with both an implementation task and a test/verification task.
- Give each task objective `Done when:` criteria and retain `[SPEC][FR/NFR]` tags.
- Exclude non-goals and retired IDs; verify all PRD in-scope outcomes are covered.

**Output:** `tasks-XXX-<slug>.md` for engineering handoff.

**Ownership:** Engineering tracks execution. This workflow does not change the SPEC status or index.

---

# 3. `/spec-to-baseline`: consolidate shipped behavior

**Purpose:** Move verified feature requirements into the living capability baselines.

**Inputs:** `AGENTS.md`, `spec-index.md`, shipped active SPEC, its referenced capability baselines, and target release version.

**For each affected CAP:**

- Merge NEW, MODIFIED, and DEPRECATED requirements with correct provenance.
- Append a Capability Change Log entry.
- Update baseline version and registry metadata.

---

# `/spec-to-baseline`: close the feature loop

1. Set the Feature Ledger row to `Merged (vX.Y)` and preserve every reserved ID.
2. Move the SPEC from `active/` to `archive/` with merged status.
3. Run `validate_merge.py`; fix findings and rerun until it passes.

**Output:** Capability baselines are the current source of truth; the archived SPEC remains as feature history.

**If canceled:** Use the Abandoned closeout path in `AGENTS.md`; retain claimed IDs and archive without merging requirements.

---

# Traceability stays connected

```text
PRD outcome
    ↓ coverage matrix
SPEC requirement [FR/NFR]
    ↓ implementation + verification tasks
Code, commits, and tests tagged [SPEC][FR/NFR]
    ↓ verified release
Capability baseline + change log
```

The Feature Ledger in `spec-index.md` tracks feature status and claimed IDs across the lifecycle. Requirement definitions belong in SPECs and capability baselines, not in the index.

---

# Quick status guide

| Stage | SPEC status | Ledger status | Next workflow |
| --- | --- | --- | --- |
| Requirements being drafted/reviewed | `Draft` | `Draft` | `/prd-to-spec` |
| Approved for engineering | `Ready for Dev` | `Active` | `/spec-to-task` |
| Implementation verification underway | `In Verification` | `Active` | Verify, then close out |
| Shipped and consolidated | Archived, `Merged` | `Merged (vX.Y)` | Complete |
| Canceled | Archived, `Abandoned` | `Abandoned` | Complete |

---

# Discussion

## Start with the artifact that matches the work

- New or changed product behavior → PRD, then `/prd-to-spec`
- Approved feature needs an engineering plan → `/spec-to-task`
- Verified and shipped feature needs consolidation → `/spec-to-baseline`

Keep requirement IDs, acceptance criteria, and ledger status aligned at every handoff.
