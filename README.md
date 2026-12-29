# Reference: PRD-to-SPEC Harness & Governance

A domain-agnostic template repository for managing long-running Product Requirements (`PRD`), Feature Specifications (`SPEC`), sharded Capability Baselines (`CAP`), and automated Git governance checks across and CLI coding agents.

## Repository Layout

```text
├── AGENTS.md                        # Repository & specification governance rules
├── .agents/
│   ├── rules/spec-governance.md     # Workspace rule mirroring AGENTS.md
│   ├── rules/engineering-profile.md # Repository-wide stack, platform, resource, and compliance details
│   └── workflows/
│       ├── prd-to-spec.md           # /prd-to-spec workflow
│       └── spec-to-baseline.md      # /spec-to-baseline workflow
├── .harness/
│   ├── validate_spec.py             # Deterministic linter for active feature SPECs
│   ├── promote_spec.py              # Promotes approved SPEC and ledger statuses
│   ├── validate_merge.py            # Verifies baseline consolidation & archiving
│   ├── ci_spec_guard.py             # Pre-commit guard enforcing governance rules
│   ├── run_prd_to_spec.sh           # Writer -> Lint -> Critic orchestrator
│   ├── run_spec_to_baseline.sh      # Merger -> Validate orchestrator
│   ├── install_hooks.sh             # Installs .git/hooks/pre-commit
│   └── prompts/                     # Domain-agnostic writer, critic, and merger prompts
├── artifacts/
│   ├── prds/                        # Write-once Lean PRDs ("Why", scope, non-goals)
│   ├── specs/
│   │   ├── spec-index.md            # Master router, capability/ID registry, Feature Ledger
│   │   ├── baseline/                # Living source of truth (cap-XX-*.md)
│   │   ├── active/                  # In-flight feature delta SPECs (spec-XXX-*.md)
│   │   └── archive/                 # Closed feature SPECs (merged or abandoned)
│   └── architecture/                # Subsystem designs mapped to FR/NFR IDs
└── reference/                       # Original source guides (optional; keep or remove)
```

## Quick Start: Customizing for Your Project

1. **Clone or fork** this template repository for your target project.
2. **Customize `.agents/rules/engineering-profile.md`**:
   - Replace the target stack/platform, system/resource constraint, and compliance/security placeholders with repository-specific values. Use `N/A` with a short rationale only when a category does not apply.
3. **Customize `artifacts/specs/spec-index.md`**:
   - Replace `<Product Name>` and the `CAP-01`–`CAP-04` domains/ranges as needed. Define NFR requirements in the capability baseline files.
   - Rename or expand the starter stubs in `artifacts/specs/baseline/` to match your product capabilities.
4. **Install the Git pre-commit hook**:
   ```bash
   bash .harness/install_hooks.sh
   ```

## Running the Harness Workflows

For the full workflow, script-by-script reference, validator behavior, and pre-commit guardian details, see [reference/harness-guide.md](reference/harness-guide.md).

For a slide-style overview of all three agent workflows, see [reference/workflows-presentation.md](reference/workflows-presentation.md).

### Option A: Inside Antigravity (Slash Commands) or Copilot, Codex (@ command)
- **`/prd-to-spec`**: Draft a delta `SPEC-XXX` from a Lean `PRD-XXX`, run `validate_spec.py`, and review against the critic checklist. After approval, set the SPEC to `Ready for Dev` and its ledger row to `Active`.
- **`/spec-to-baseline`**: Consolidate an approved/shipped `SPEC-XXX` into `artifacts/specs/baseline/cap-XX-*.md`, update `spec-index.md`, archive the spec, and run `validate_merge.py`.

### Option B: Headless CLI Orchestrators
Both shell orchestrators support a configurable `AGENT_CMD` environment variable (default: `codex exec --full-auto`). Set `AGENT_CMD` to `gemini`, `antigravity`, or `print` (to output the rendered prompt path for interactive use).

```bash
# Draft and validate a Feature SPEC from a Lean PRD
./.harness/run_prd_to_spec.sh artifacts/prds/prd-001-my-feature.md

# Consolidate a shipped Feature SPEC into Capability Baselines
./.harness/run_spec_to_baseline.sh artifacts/specs/active/spec-001-my-feature.md v1.1

# Print rendered prompt path instead of invoking a CLI agent
AGENT_CMD=print ./.harness/run_prd_to_spec.sh artifacts/prds/prd-001-my-feature.md
```

## Readiness, Status, and ID Reservations

SPEC work is gated on repository configuration and PRD completeness. Before drafting, replace the repository configuration placeholders and Product name, then confirm the matching PRD exists and includes measurable goals, actors, scope and non-goals, relevant constraints, dependencies, and decisions/open questions. Do not draft the SPEC while either gate is incomplete.

The Feature Ledger uses these statuses:

| SPEC status | Ledger status | Meaning |
| :--- | :--- | :--- |
| `Draft` | `Draft` | SPEC is being authored and reviewed. |
| `Ready for Dev` | `Active` | Critic approved; implementation may begin. |
| `In Verification` | `Active` | Implementation is complete and verification is underway. |
| `Merged` | `Merged (vX.Y)` | Shipped requirements were consolidated into capability baselines. |
| `Abandoned` | `Abandoned` | Feature was canceled; its SPEC is archived without a baseline merge. |

Each Feature Ledger row records every individually claimed FR/NFR ID in `Reserved FR/NFR IDs`. Numbers inside a CAP range that have never been claimed remain available to that CAP. Once claimed, an ID is never reused; if its requirement is dropped or the feature is abandoned, retain the ID and mark it `(unused; retired)`. Merges must preserve the full reservation list.

Before assigning an ID, inspect all Feature Ledger reservation cells, including retired IDs, to avoid an existing claim. `validate_spec.py` checks that each requirement ID is within its CAP range and listed in its own ledger row, but it does not currently detect the same ID claimed in two different rows. Avoid parallel SPEC allocation against a stale index until a cross-row collision check is added.

The CLI orchestrator promotes an approved SPEC and ledger row automatically with `promote_spec.py`, then reruns `validate_spec.py`. If promotion reports an error or is interrupted, inspect both files and make their statuses consistent before retrying.

## Validation Tools (Python 3.10+, Standard Library Only)

```bash
python3 .harness/validate_spec.py <spec_path> <prd_path> artifacts/specs/spec-index.md
python3 .harness/promote_spec.py <spec_path> artifacts/specs/spec-index.md
python3 .harness/validate_merge.py <SPEC-XXX> <spec-XXX-slug.md> <vX.Y>
python3 .harness/ci_spec_guard.py
```

## End-to-End Workflow & Loopback Diagram

```mermaid
flowchart TD
    %% Phase 1: Charter
    A["PM drafts Lean PRD<br/>artifacts/prds/prd-XXX-slug.md"] --> B["Load Context (AGENTS.md)<br/>1. prd-XXX-slug.md (Primary Input)<br/>2. artifacts/specs/spec-index.md<br/>3. Touched baseline/cap-XX-*.md only"]

    %% Phase 2: PRD to SPEC with Loopbacks
    B --> C["Writer Agent (.harness/prompts/writer.md)<br/>Drafts artifacts/specs/active/spec-XXX-slug.md<br/>• Gherkin: Frontend/UI & External Interfaces<br/>• EARS: Backend/Core Logic/Daemons<br/>• While..., must...: System-Wide & Cross-Cutting<br/>Updates spec-index.md Feature Ledger"]
    C --> D{"Gate 1: validate_spec.py<br/>1:1 ID, sections, banned words,<br/>CAP range, spec-index sync"}
    D -- "FAIL (feedback)" --> C
    D -- "PASS" --> E{"Gate 2: Critic Agent<br/>(.harness/prompts/critic.md)<br/>PRD coverage, collisions,<br/>constraints, syntax, testability"}
    E -- "REJECTED (feedback)" --> C
    E -- "STATUS: APPROVED" --> F["Promote SPEC to Ready for Dev<br/>and ledger to Active<br/>(run_prd_to_spec.sh)"]

    %% Phase 3: Implementation & Git Governance Loopback
    F --> G["Architecture, Code & Tests<br/>Tag commits & tests with:<br/>[SPEC-XXX][FR-XXX] / [NFR-XXX]"]
    G --> H{"Git Pre-Commit Hook<br/>ci_spec_guard.py<br/>• Active spec + spec-index staged?<br/>• No unauthorized baseline edits?<br/>• Referenced SPEC not Draft?"}
    H -- "BLOCKED (exit 1)" --> G
    H -- "PASS (exit 0)" --> I["Set SPEC to In Verification<br/>ledger remains Active<br/>then verify & ship (Release vX.Y)"]

    %% Phase 4: Consolidation & Traceability Merge with Loopback
    I --> J["Merger Agent (.harness/prompts/merger.md)<br/>• Merge FR/NFR into baseline/cap-XX-*.md<br/>• Keep provenance tags [ACTIVE/DEPRECATED | origin/updated]<br/>• Append Capability Change Log<br/>• Update spec-index.md to Merged (vX.Y)<br/>• Move spec-XXX to archive/"]
    J --> K{"Merge Gate: validate_merge.py<br/>Active removed, archived exists,<br/>provenance tags & Change Log present,<br/>spec-index shows Merged (vX.Y)"}
    K -- "FAIL (feedback)" --> J
    K -- "PASS" --> L["Closed Traceability Loop<br/>PRD-XXX ↔ SPEC-XXX (archive/) ↔<br/>CAP-XX (baseline/) ↔ Code/Tests"]

    %% Feedback / Bug-Fix Loopback from Production
    L -. "Defect / SDLC Event<br/>(AGENTS.md Sec 4C & 5)" .-> M{"Classify Change"}
    M -. "Case 1: Code Bug" .-> G
    M -. "Case 2: Spec-Patch / NFR" .-> N["Direct patch baseline/cap-XX-*.md<br/>[MODIFIED | fix-BUG-XXX] + Change Log"]
    N -. "Same PR" .-> H
    M -. "Case 3: Scope-Expanding" .-> A
```

### Loopback Summary
| Loopback | Trigger | Target |
| :--- | :--- | :--- |
| **Gate 1 (Lint)** | `validate_spec.py` fails (ID mismatch, missing section, banned word, out-of-range ID, missing `spec-index.md` update) | Feeds errors back to **Writer Agent** (up to 3 retries) |
| **Gate 2 (Critic)** | `critic.md` outputs `STATUS: REJECTED` (coverage gap, collision, missing constraint, wrong syntax, untestable AC) | Feeds review fixes back to **Writer Agent** (up to 3 retries) |
| **Pre-Commit Guard** | `ci_spec_guard.py` exits `1` (unstaged `spec-index.md`, unauthorized `baseline/` edit, code referencing `Draft`/unknown `SPEC-XXX`) | Blocks commit until fixed in **Implementation / Staging** |
| **Merge Gate** | `validate_merge.py` fails (missing archive move, missing provenance tag, missing Change Log, ledger not `Merged (vX.Y)`) | Feeds merge errors back to **Merger Agent** (up to 3 retries) |
| **Post-Release / Bug Loop** | Production bug or SDLC event (per `AGENTS.md` Sections 4C & 5) | Routes to **Code only** (Case 1), **Direct `baseline/` patch** (Case 2), or **New Lean PRD** (Case 3) |
