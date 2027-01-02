# PRD-to-SPEC Harness Guide

This guide describes the repository harness: its purpose, end-to-end workflows, scripts, prompts, validators, and Git pre-commit guardian.

## Purpose and Boundaries

The harness moves a feature through a traceable lifecycle:

```text
Lean PRD -> active Feature SPEC -> implementation and verification
         -> capability baseline merge -> archived SPEC
```

It helps agents and developers produce testable requirements, keep PRD/SPEC IDs paired, allocate FR/NFR IDs from capability ranges, maintain the Feature Ledger, and prevent selected governance violations from entering a Git commit.

The harness does not replace the governance rules in `AGENTS.md` or `.agents/rules/spec-governance.md`. Those files define required behavior. Scripts provide prompt orchestration and deterministic checks for a subset of those rules. In particular, the PRD readiness and repository configuration gates are agent instructions; `validate_spec.py` does not fully validate them.

## End-to-End Flow

```mermaid
flowchart TD
    A[Configure repository settings and Product name] --> B[Complete matching PRD]
    B --> C[Writer drafts SPEC with Draft status]
    C --> D[Record Draft ledger row and reserve requirement IDs]
    D --> E{validate_spec.py passes?}
    E -- No --> C
    E -- Yes --> F{Critic approves?}
    F -- No --> C
    F -- Yes --> G[promote_spec.py sets Ready for Dev and Active]
    G --> H[validate_spec.py checks promoted status]
    H --> I[Implementation]
    I --> J[Set SPEC to In Verification; ledger stays Active]
    J --> K[Verify and ship]
    K --> L[Merge requirements into capability baselines]
    L --> M[Set ledger Merged; archive SPEC]
    M --> N[validate_merge.py]
    N -- Fail --> L
    N -- Pass --> O[Closed traceable feature]
```

Before starting, configure `.agents/rules/engineering-profile.md` and the Product field in `artifacts/specs/spec-index.md`. The matching PRD must also pass the readiness gate in `AGENTS.md`. Do not proceed with SPEC drafting while either gate is incomplete.

## Files and Responsibilities

### Scripts

| File | Purpose | Main inputs and outputs |
| :--- | :--- | :--- |
| `.harness/run_prd_to_spec.sh` | Orchestrates writer, lint, critic, and promotion for an active SPEC. | Takes a PRD path; writes the active SPEC and updates the Feature Ledger. |
| `.harness/run_spec_to_baseline.sh` | Orchestrates a shipped SPEC merge and retries merge corrections. | Takes an active SPEC path and release version; updates capability baselines and index, then archives the SPEC. |
| `.harness/validate_spec.py` | Deterministic lint for active SPECs. | Takes SPEC, PRD, and index paths; reports structural, coverage, range, status, and reservation errors. |
| `.harness/promote_spec.py` | Promotes an approved draft. | Takes SPEC and index paths; changes SPEC `Draft` to `Ready for Dev` and ledger `Draft` to `Active`. |
| `.harness/validate_merge.py` | Checks a baseline consolidation. | Takes SPEC ID, archived SPEC filename, and release version; checks archive move, provenance, change logs, ledger status, and reserved IDs. |
| `.harness/ci_spec_guard.py` | Git pre-commit guardian for staged changes. | Reads staged Git paths/diffs and invokes `validate_spec.py` for changed active SPECs. |
| `.harness/install_hooks.sh` | Installs the repository pre-commit hook. | Creates `.git/hooks/pre-commit`, which runs `ci_spec_guard.py`. |

### Prompts

| File | Role |
| :--- | :--- |
| `.harness/prompts/writer.md` | Instructs the writer to read `.agents/rules/domain-glossary.md`, the PRD, index, and only touched baselines; draft requirements using `spec-template.md`, add `US-X` scenarios, complete the PRD coverage matrix (`In Scope`, `REQ-XX`, `BR-XX`), and reserve IDs. |
| `.harness/prompts/critic.md` | Independently reviews PRD coverage & duplicate mappings, domain glossary compliance, `US-X` capability mapping, baseline collisions, engineering constraints, requirement syntax, and testability. It returns `STATUS: APPROVED` or `STATUS: REJECTED`. |
| `.harness/prompts/merger.md` | Applies active SPEC deltas to capability baselines, updates provenance and change logs, updates the index, and archives the SPEC (and its reference task list if present). |
| `.harness/prompts/task-planner.md` | Generates a reference engineering task list (`tasks-XXX-<slug>.md`) from a `Ready for Dev` SPEC using `task-list-template.md`, grouped by `CAP-XX` with multi-ID tags (`[SPEC-XXX][FR-XXX][FR-YYY]`). |
| `.harness/prompts/prd-references.md` | Organizes local PRD supporting documents under `artifacts/prds/references/prd-XXX/` and indexes them in `README.md` without modifying the write-once PRD. |

### Antigravity Workflows

- `.agents/workflows/prd-to-spec.md` — slash-command workflow for drafting, validating, reviewing, and promoting a Feature SPEC from a Lean PRD.
- `.agents/workflows/spec-to-task.md` — generates a reference engineering task list (`artifacts/specs/active/tasks-XXX-<slug>.md`) from an approved `Ready for Dev` SPEC.
- `.agents/workflows/spec-to-baseline.md` — consolidates a shipped SPEC into capability baselines and archives it (alongside its `tasks-XXX-<slug>.md` if present).
- `.agents/workflows/add-capability.md` — registers a new `CAP-XX`, allocates non-overlapping `FR`/`NFR` ranges in `spec-index.md`, and creates its baseline file from `cap-baseline-template.md`.

## PRD-to-SPEC Workflow

Run:

```bash
./.harness/run_prd_to_spec.sh artifacts/prds/prd-018-example.md
```

The script derives `artifacts/specs/active/spec-018-example.md` from the PRD filename and uses `artifacts/specs/spec-index.md` as the index. It makes up to three writer attempts:

1. Read the writer prompt and substitute `{{PRD_PATH}}` and `{{SPEC_PATH}}`.
2. Invoke the configured agent to draft the SPEC with `Draft` status and a matching `Draft` ledger row. The row must list all claimed IDs.
3. Run `validate_spec.py`. On failure, pass its output to the writer as feedback and retry.
4. Start a fresh critic session. If rejected, pass the critic output back to the writer and retry.
5. On `STATUS: APPROVED`, call `promote_spec.py`, then rerun `validate_spec.py` to check the `Ready for Dev` / `Active` status pair.
6. Exit successfully only after promotion and final validation succeed. Promotion or final validation failure exits with an error; it is not fed back through the writer retry loop.

### `AGENT_CMD`

The default is `codex exec --full-auto`. The scripts write the rendered prompt to `.harness/writer-prompt.log`, `.harness/critic-prompt.log`, or `.harness/merger-prompt.log` before invoking the agent.

```bash
# Default Codex execution
./.harness/run_prd_to_spec.sh artifacts/prds/prd-018-example.md

# Print/render the writer prompt for a manual workflow
AGENT_CMD=print ./.harness/run_prd_to_spec.sh artifacts/prds/prd-018-example.md

# Use another installed agent command
AGENT_CMD=gemini ./.harness/run_prd_to_spec.sh artifacts/prds/prd-018-example.md
```

`AGENT_CMD=print` saves the writer prompt and exits before lint, critic review, or promotion. The manual operator must continue those steps. The shell variable is expanded as command words, so complex commands with quoting or shell operators may not work as expected.

## SPEC Status and ID Reservation

| SPEC status | Feature Ledger status | Transition |
| :--- | :--- | :--- |
| `Draft` | `Draft` | Writer starts the draft and claims its requirement IDs. |
| `Ready for Dev` | `Active` | Critic approved; the CLI calls `promote_spec.py`. |
| `In Verification` | `Active` | Implementation is complete and verification begins; update the SPEC status. |
| `Merged` | `Merged (vX.Y)` | Shipped deltas are consolidated and the SPEC is archived. |
| `Abandoned` | `Abandoned` | Feature is canceled; archive without a baseline merge. |

`PRD`, `SPEC`, `FR`, and `NFR` numeric suffixes have a minimum width of three digits and can grow beyond 999 (for example, `SPEC-1000` and `FR-1000`). Existing IDs are never renumbered or re-padded. `CAP-XX` identifiers retain their existing format.

Capability FR/NFR ranges are pools for their capability. A number that has never been claimed remains available within that capability. When extending a range, update the registry first and check that the new range overlaps no current or historical allocation. Once a SPEC claims an individual ID, keep it in the Feature Ledger's **Reserved FR/NFR IDs** cell. If its requirement is dropped or the feature is abandoned, mark the ID `(unused; retired)` and never reuse it. Preserve reservations when merging.

## SPEC Validator: `validate_spec.py`

Usage:

```bash
python3 .harness/validate_spec.py \
  artifacts/specs/active/spec-018-example.md \
  artifacts/prds/prd-018-example.md \
  artifacts/specs/spec-index.md
```

The validator checks:

- PRD/SPEC numeric pairing.
- Required SPEC sections and banned vague/placeholder terms.
- FR/NFR placement within the target capability's registered ID ranges.
- Every concrete PRD in-scope bullet appears in the SPEC coverage matrix and maps to a defined requirement with an acceptance criterion or verification method.
- The SPEC status matches the Feature Ledger lifecycle status.
- Every requirement in the SPEC appears in that row's reserved ID cell.

It accepts active SPEC statuses only: `Draft`, `Ready for Dev`, and `In Verification`. The validator does not check all repository configuration or PRD readiness fields, and it currently does not detect an ID reserved in two different Feature Ledger rows. Until a cross-row collision guard is added, inspect every reservation cell, including retired IDs, and avoid allocating from a stale index.

## Promotion: `promote_spec.py`

Usage:

```bash
python3 .harness/promote_spec.py \
  artifacts/specs/active/spec-018-example.md \
  artifacts/specs/spec-index.md
```

It requires exactly one matching Feature Ledger row and requires both SPEC and ledger to be `Draft`. It changes the SPEC to `Ready for Dev` and the ledger to `Active`; it does not review content or run the validator itself. The orchestrator runs validation before and after promotion.

The script writes the SPEC and index separately. If interrupted or if one write fails, inspect both files and restore a matching status pair before retrying. Do not assume the promotion was all-or-nothing.

## SPEC-to-Baseline Workflow

Run:

```bash
./.harness/run_spec_to_baseline.sh \
  artifacts/specs/active/spec-018-example.md \
  v1.1
```

The script derives `SPEC-018` from the filename, substitutes the SPEC path, filename, and release version into the merger prompt, and gives the merger up to three attempts. Each attempt:

1. Merges `[NEW]`, `[MODIFIED]`, and `[DEPRECATED]` requirements into only the target capability baselines.
2. Adds capability change log entries and updates `Last Updated By`, baseline version/date, and the Feature Ledger row.
3. Preserves every reserved ID and moves the SPEC to `artifacts/specs/archive/` with status `Merged`.
4. Runs `validate_merge.py`; errors are sent back to the merger for another attempt.

With `AGENT_CMD=print`, the script renders the merger prompt and exits; it does not run the merge validator.

### Merge Validator: `validate_merge.py`

Usage:

```bash
python3 .harness/validate_merge.py SPEC-018 spec-018-example.md v1.1
```

It verifies the SPEC no longer exists in `active/`, exists in `archive/`, its FR/NFR requirements are present in target baselines with provenance tags, each touched baseline references the SPEC in its change log, the ledger has `Merged (vX.Y)`, and the requirement IDs remain in the reserved ID cell.

## Git Pre-Commit Guardian

Install the hook from the repository root:

```bash
bash .harness/install_hooks.sh
```

The installer marks harness scripts executable and writes `.git/hooks/pre-commit` to call:

```bash
python3 .harness/ci_spec_guard.py
```

The guardian checks **staged** changes only. It:

- Requires the index to be staged when an active SPEC is staged.
- Finds the matching PRD and invokes `validate_spec.py` for staged active SPEC changes.
- Blocks direct edits to an existing capability baseline unless the diff matches its permitted bug-fix or NFR/edge-case patterns (baseline creation is allowed).
- Rejects code/test references to unknown SPEC IDs and references to a SPEC that is still `Draft`.

It does not inspect unstaged edits, validate repository configuration by itself, or detect duplicate IDs claimed across different ledger rows. Run `git status` and review the complete index before committing parallel feature work. The installer overwrites an existing `.git/hooks/pre-commit`; preserve or merge any existing hook before installing if the repository already has one.

## Troubleshooting

| Symptom | Likely cause | Action |
| :--- | :--- | :--- |
| `validate_spec.py` reports a missing ledger row or reservation | The writer did not update the Feature Ledger or omitted a claimed ID. | Add/update the exact PRD/SPEC row, status, and reservation list; rerun validation. |
| Validator reports an out-of-range requirement | The ID is outside the CAP range in the registry. | Use an available ID in that capability's range; never recycle claimed IDs. |
| Promotion reports a non-Draft status | SPEC or ledger was already promoted or the pair is inconsistent. | Inspect both files, reconcile statuses, then rerun the intended step. |
| Pre-commit blocks a baseline edit | The change did not match an allowed direct-patch case. | Use an active SPEC for feature deltas, or add the required permitted patch tag and change log entry. |
| Merge validator reports missing provenance or change log | Baseline consolidation is incomplete. | Correct the target baseline and preserve the ledger reservation list, then rerun the merge validator. |
