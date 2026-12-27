# BMad + OpenAI Codex Workflow: Long-Running PRD & Feature SPEC Guide

## 1. Executive Summary & Core Conclusions

1. **Setup in VS Code + Codex:** Install BMad into the repository (`npx bmad-method`) selecting **Codex** so skills are generated under `.agents/skills/` and configuration under `_bmad/`. Run workflows in scoped, fresh Codex chat sessions (`$bmad-help`, `$bmad-product-brief`, `$bmad-prd`, `$bmad-architecture`, `$bmad-build`).
2. **Separation of Concerns (Lean PRD vs. Feature SPEC):**
   - **Lean PRD (`prd-XXX-*.md`):** Captures the **"Why"**, target users, platform/stack constraints, MVP scope, and non-goals. Write-once per initiative; **never merged** into a giant document.
   - **Feature SPEC (`spec-XXX-*.md`):** Captures the detailed behavioral **"What"**—numbered Functional Requirements (`FR-XXX`), Non-Functional Requirements (`NFR-XXX`), state/edge-case matrices, and acceptance criteria.
3. **Long-Running Maintenance (Sharding by Product Capability):**
   - Do **not** keep a single monolithic `prd-master.md` or `spec-master.md` over multi-year timelines, and do **not** shard by technical components (which belong to the Architect).
   - Shard the living baseline by **Product Capability** (`specs/baseline/cap-XX-<domain>.md`), indexed by a lightweight `specs/spec-index.md`.
   - Draft each new feature as **one unified active delta SPEC** (`specs/active/spec-XXX-<feature>.md`), even if it spans multiple capabilities. After release, merge its `FR`/`NFR` changes into the respective `cap-XX-*.md` baseline files and archive `spec-XXX`.
4. **Greenfield, Brownfield & Bug-Fix Rules:**
   - **Greenfield:** Build v1.0 via `PRD-001` + `SPEC-001`, then split into capability baselines upon release.
   - **Brownfield:** Do not document legacy code upfront; populate `cap-XX-*.md` incrementally only for capabilities touched by active features.
   - **Bug Fixes:** Code bug violating existing spec -> fix code/test only. Bug requiring minor `FR`/`NFR` tweak -> patch `specs/baseline/cap-XX-*.md` directly in the bug-fix PR + log entry. Bug requiring new behavior/scope -> mini `Lean PRD` -> `Active Delta SPEC` -> merge.
5. **Deterministic Traceability:** Match numeric IDs across `PRD-XXX` and `SPEC-XXX`, allocate non-overlapping `FR`/`NFR` ranges per `CAP-XX` in `spec-index.md`, tag each baseline requirement with inline provenance (`[ACTIVE | origin: PRD-XXX/SPEC-XXX]`), and propagate `FR-XXX` IDs into architecture docs, commits, and tests.

---

## 2. Setting Up & Running BMad with Codex in VS Code

### Prerequisites & Installation
- **Requirements:** Node.js (v22+), Python `uv`, and OpenAI Codex (CLI and/or VS Code extension).
- **Initialize in Project Root:**
  ```bash
  npx bmad-method
  ```
  - Select **Codex** as the target tool and include **Core Tools** and **BMad Method** modules.
  - Initializes `.agents/skills/` (discovered by Codex) and `_bmad/` configuration.
- **Initialize Workspace Config:** Open the Codex panel in VS Code and run `$bmad` (`bmad setup`).

### Execution Best Practices in Codex
- **Fresh Sessions per Stage:** Start a new Codex thread when transitioning between Planning (`$bmad-prd`), Architecture (`$bmad-architecture`), and Implementation (`$bmad-build`) to prevent context dilution.
- **Selective Context Loading:** Always point Codex to `specs/spec-index.md` and only the 1–2 touched `specs/baseline/cap-XX-*.md` files rather than loading the entire planning folder.
- **Verify Output Artifacts:** Confirm markdown files in `_bmad-output/` are cleanly written and updated before moving to the next workflow phase.

---

## 3. Lean PRD vs. Product/Feature SPEC Responsibilities

| Dimension | Lean PRD (`prds/prd-XXX-*.md`) | Product/Feature SPEC (`specs/active/spec-XXX-*.md`) | Technical Architecture (`architecture/*.md`) |
| :--- | :--- | :--- | :--- |
| **Owner** | Product Manager (PM) | PM / Feature Lead | System Architect |
| **Core Focus** | **Why** & high-level **What** (business goals, scope, non-goals, key constraints) | Detailed behavioral **What** (`FR-XXX`, `NFR-XXX`, edge cases, acceptance criteria) | Engineering **How** (subsystems, IPC/APIs, data schemas, resource budgets) |
| **Lifespan** | Write-once historical charter (archived as-is, never merged) | Active feature delta; merged into `specs/baseline/cap-XX-*.md` after release | Living system design mapped to `FR`/`NFR` IDs |

### Minimum Viable Delta Size
- **Lean PRD:** ~0.5–1 page (Goal, Target Users, In-Scope Outcomes, Non-Goals, Key Constraints, Open Questions).
- **Minimal Delta Feature SPEC:** ~1–1.5 pages (300–600 words) containing only added (`[NEW]`), modified (`[MODIFIED]`), or deprecated (`[DEPRECATED]`) `FR`s and `NFR`s with testable acceptance criteria.

---

## 4. Long-Running Repository Structure & Lifecycle

```text
_bmad-output/planning-artifacts/
├── prds/                          # Immutable "Why & Scope" charters (never merged)
│   ├── prd-template.md
│   ├── prd-001-initial-release.md
│   └── prd-002-feature-name.md
├── specs/
│   ├── spec-index.md              # Master router: Global NFRs, ID ranges, Feature Ledger
│   ├── baseline/                  # Living source of truth (sharded by Product Capability)
│   │   ├── cap-baseline-template.md
│   │   ├── cap-01-access-security.md
│   │   ├── cap-02-media-protocols.md
│   │   ├── cap-03-web-ui.md
│   │   └── cap-04-maintenance-ota.md
│   ├── active/                    # In-flight Feature SPECs (1 file per active feature)
│   │   ├── feature-spec-template.md
│   │   └── spec-002-feature-name.md
│   └── archive/                   # Shipped Feature SPECs (moved here post-merge)
└── architecture/                  # Component & subsystem designs mapped to FR/NFR IDs
```

### 5-Step Feature Lifecycle
1. **Charter (`PRD-XXX`):** Draft a 1-page Lean PRD in `prds/prd-XXX-<slug>.md`.
2. **Specify (`SPEC-XXX`):** Create one cohesive delta SPEC in `specs/active/spec-XXX-<slug>.md`, grouping requirements by target `CAP-XX` and allocating free `FR`/`NFR` IDs from `spec-index.md`.
3. **Architect & Build:** Generate architecture/stories and implement code + tests referencing `SPEC-XXX` and `FR-XXX`/`NFR-XXX`.
4. **Consolidate (`CAP-XX`):** Upon release sign-off, merge `SPEC-XXX` requirements into the respective `specs/baseline/cap-XX-*.md` files as `[ACTIVE]`, update `spec-index.md`, and move `spec-XXX` to `specs/archive/`.
5. **Annual Pruning:** Replace `[DEPRECATED]` requirement bodies older than two major releases with 1-line tombstones pointing to `specs/archive/spec-XXX-<slug>.md`.

---

## 5. Handling Greenfield, Brownfield & Bug Fixes

### Onboarding Strategy
- **Greenfield:** Create `PRD-001` + `SPEC-001` for MVP; split into `specs/baseline/cap-XX-*.md` once v1.0 ships.
- **Brownfield:** Initialize `spec-index.md` with lightweight capability stubs. Populate `cap-XX-*.md` files gradually as features touch each domain—never stall delivery to reverse-engineer legacy specs upfront.

### Bug-Fix Decision Matrix

| Bug Classification | Impact on `FR` / `NFR` | Required Documentation Action |
| :--- | :--- | :--- |
| **Standard Implementation Bug** | Code violates existing `FR`/`NFR`; spec is already accurate. | **None.** Fix code and add regression test referencing `FR-XXX`. |
| **Spec-Patch Bug** | Fix requires tightening a threshold (`NFR`) or clarifying an edge case (`FR`) without changing feature scope. | **Direct Baseline Patch.** Update `specs/baseline/cap-XX-*.md` inline (`[MODIFIED | fix-BUG-XXX]`) + append Change Log entry in the same Git PR. |
| **Scope-Expanding Defect** | Fix requires a new user workflow, interface, or compliance capability. | **Mini-Feature Loop.** Create `PRD-XXX` -> `SPEC-XXX` -> implement -> merge into `baseline/cap-XX-*.md`. |

---

## 6. End-to-End Traceability Rules

1. **Paired Feature IDs:** `PRD-018` always maps 1:1 to `SPEC-018`.
2. **Non-Overlapping ID Ranges:** `spec-index.md` assigns reserved `FR` and `NFR` ranges per `CAP-XX` so IDs never collide or renumber.
3. **Inline Provenance Tags:** Every requirement in `specs/baseline/cap-XX-*.md` retains `[ACTIVE | origin: PRD-XXX/SPEC-XXX | updated: PRD-YYY/SPEC-YYY]`.
4. **Downstream Propagation:** Include `[SPEC-XXX][FR-XXX]` tags in architecture component mappings, Git commit messages, and automated test names.

---

## 7. Starter Template Kit

### Template 1: `prds/prd-template.md`
```markdown
# PRD-XXX: <Feature or Initiative Title>
- **Status:** Draft | Approved | Superseded
- **Child SPEC:** SPEC-XXX (`specs/active/spec-XXX-<slug>.md`)
- **Target Release:** vX.Y
- **Target Stack / Platform:** <e.g., Embedded Linux (ARM64), C/BusyBox, React Web UI>
- **Owner:** <Name / Role> | **Date:** YYYY-MM-DD

## 1. Problem & Goal (Why)
<2-4 sentences describing the user problem, business driver, or compliance requirement, and measurable success criteria.>

## 2. Target Users / Actors
- **<Actor 1>:** <Role and primary interaction>
- **<Actor 2>:** <External system/protocol client>

## 3. Scope & Non-Goals (What)
### In Scope (High-Level Capabilities)
- <Outcome 1>
- <Outcome 2>

### Out of Scope (Non-Goals)
- <Explicitly excluded item 1>
- <Explicitly excluded item 2>

## 4. Key Product & Compliance Constraints
- **Regulatory / Security:** <e.g., STQC compliance, zero plaintext secrets on flash>
- **Hardware / Resource Envelope:** <e.g., RAM/Flash budget, PEB wear limits>
- **Dependencies:** <e.g., Requires PRD-002 / CAP-01 baseline>

## 5. Key Decisions & Open Questions
- **Settled Decision:** <Decision and rationale>
- **Open Question:** <Unresolved product question to settle before SPEC freeze>
```

### Template 2: `specs/spec-index.md`
```markdown
# Specification Index & Traceability Registry
- **Product:** <Product Name>
- **Current Baseline Version:** v1.0
- **Last Updated:** YYYY-MM-DD

## 1. Global Non-Functional Requirements (System-Wide Baseline)
> Applies across all capabilities unless overridden in a specific `CAP-XX` file.
- **NFR-001** `[ACTIVE | origin: PRD-001/SPEC-001]`: <System-wide persistence/reliability constraint>
- **NFR-002** `[ACTIVE | origin: PRD-001/SPEC-001]`: <System-wide transport/security constraint>

## 2. Capability & ID Registry
| Cap ID | Capability Domain | Baseline File | Allocated FR Range | Allocated NFR Range | Last Updated By |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **CAP-01** | Access & Security | `baseline/cap-01-access-security.md` | `FR-001` - `FR-050` | `NFR-010` - `NFR-030` | `PRD-001 / SPEC-001` |
| **CAP-02** | Media & Protocols | `baseline/cap-02-media-protocols.md` | `FR-051` - `FR-120` | `NFR-031` - `NFR-050` | `PRD-001 / SPEC-001` |
| **CAP-03** | Web UI & Management | `baseline/cap-03-web-ui.md` | `FR-121` - `FR-180` | `NFR-051` - `NFR-070` | `PRD-001 / SPEC-001` |
| **CAP-04** | Maintenance & OTA | `baseline/cap-04-maintenance-ota.md` | `FR-181` - `FR-230` | `NFR-071` - `NFR-090` | `PRD-001 / SPEC-001` |

## 3. Feature Ledger (PRD <-> SPEC <-> Capabilities)
> Legend: `+` Added | `~` Modified | `-` Deprecated

| PRD / SPEC ID | Feature Name | Status | Touched Capabilities | Requirement Delta |
| :--- | :--- | :--- | :--- | :--- |
| **PRD-001 / SPEC-001** | Initial Baseline Release | Merged (`v1.0`) | `CAP-01`, `CAP-02`, `CAP-03`, `CAP-04` | Initial baseline |
| **PRD-002 / SPEC-002** | <Next Feature Name> | Active (`v1.1`) | `CAP-01`, `CAP-03` | `+FR-015`, `~FR-004`, `+NFR-014` |
```

### Template 3: `specs/active/feature-spec-template.md`
```markdown
# SPEC-XXX: <Feature Title>
- **Parent PRD:** PRD-XXX (`prds/prd-XXX-<slug>.md`)
- **Target Capabilities:** CAP-XX (`baseline/cap-XX-<slug>.md`), CAP-YY (`baseline/cap-YY-<slug>.md`)
- **Status:** Draft | Ready for Dev | In Verification | Merged
- **Target Release:** vX.Y

## 1. Feature Summary & Behavioral Flow
<Brief description of the end-to-end user/system workflow and how it extends existing baseline behavior.>

## 2. Delta Functional Requirements (Grouped by Target Capability)
> Tags: `[NEW]` | `[MODIFIED]` (cite prior behavior) | `[DEPRECATED]` (cite replacement)

### Target: CAP-XX (<Capability Name>)
- **FR-XXX** `[NEW]`:
  - **Requirement:** <Trigger/Condition> -> <System behavior> -> <Observable output>.
  - **Acceptance Criteria:**
    - *Given* <precondition>, *When* <action>, *Then* <expected result>.
    - *Edge/Error Case:* <Invalid input/timeout behavior>.

- **FR-YYY** `[MODIFIED | replaces v1.0 behavior]`:
  - **Requirement:** <Updated requirement statement>.
  - **Change Note:** <Exact delta from current `baseline/cap-XX` definition>.
  - **Acceptance Criteria:**
    - *Given* <precondition>, *When* <action>, *Then* <expected result>.

## 3. Delta Non-Functional Requirements
- **NFR-XXX** `[NEW | Target: CAP-XX]`:
  - **Constraint:** <Measurable latency, memory, flash, throughput, or security rule>.
  - **Verification Method:** <Benchmark / automated test / static check>.

## 4. Interface & State Edge Cases
| Scenario / Input | Expected System Behavior | Error Code / Response |
| :--- | :--- | :--- |
| <e.g., Network drop mid-operation> | <Rollback to previous state> | `<Error code>` |
| <e.g., Concurrent duplicate request> | <Reject second request> | `<409 Conflict>` |

## 5. Assumptions & Spec-Level Open Questions
- **Assumption:** <Explicitly stated assumption>
- **Open Question:** <Must be resolved before `Status: Ready for Dev`>
```

### Template 4: `specs/baseline/cap-baseline-template.md`
```markdown
# CAP-XX: <Capability Domain Name>
- **Baseline File:** `specs/baseline/cap-XX-<slug>.md`
- **Allocated ID Ranges:** `FR-XXX`-`FR-YYY` | `NFR-XXX`-`NFR-YYY`
- **Current Version:** vX.Y | **Last Synced:** YYYY-MM-DD

## 1. Capability Overview
<1 short paragraph defining what user/external domain this capability covers and what is explicitly outside its boundary.>

## 2. Active Functional Requirements
- **FR-001** `[ACTIVE | origin: PRD-001/SPEC-001]`:
  - **Requirement:** <Current authoritative behavior>.
  - **Acceptance Criteria:** <Testable verification condition>.

- **FR-002** `[ACTIVE | origin: PRD-001/SPEC-001 | updated: PRD-004/SPEC-004]`:
  - **Requirement:** <Current authoritative behavior after PRD-004 merge>.
  - **Acceptance Criteria:** <Testable verification condition>.

- **FR-003** `[DEPRECATED | origin: PRD-001/SPEC-001 | deprecated: PRD-005/SPEC-005]`:
  - *Superseded by `FR-018` in `specs/archive/spec-005-<slug>.md`.*

## 3. Active Non-Functional Requirements
- **NFR-010** `[ACTIVE | origin: PRD-001/SPEC-001]`:
  - **Constraint:** <Measurable performance, resource, or compliance requirement>.

## 4. Capability Change Log
| Date | Release | Source (`PRD/SPEC` or `BUG`) | Changed IDs | Summary of Change |
| :--- | :--- | :--- | :--- | :--- |
| YYYY-MM-DD | v1.0 | `PRD-001 / SPEC-001` | `FR-001..003`, `NFR-010` | Initial capability baseline |
```

---

## 8. Operational Codex Prompts

### Prompt A: Draft a New Feature SPEC from a Lean PRD
```text
Read prds/prd-XXX-<slug>.md, specs/spec-index.md, and only the touched files in specs/baseline/. Draft specs/active/spec-XXX-<slug>.md using specs/active/feature-spec-template.md, allocating the next free FR/NFR IDs from spec-index.md.
```

### Prompt B: Consolidate a Shipped Feature SPEC into Capability Baselines
```text
Merge specs/active/spec-XXX-<slug>.md into its target specs/baseline/cap-XX-*.md files as [ACTIVE] with origin/updated provenance tags, append entries to each capability Change Log, update the Feature Ledger in specs/spec-index.md, and move spec-XXX-<slug>.md to specs/archive/.
```
