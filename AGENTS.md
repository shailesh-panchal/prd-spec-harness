# AGENTS.md — Repository & Specification Governance Rules

> **Primary Purpose:** This agent's main job is to generate structured, testable **Feature SPECs (`SPEC-XXX`)** from a provided **Lean PRD (`PRD-XXX`)**. The **PRD is always the required input** to any new or updated Feature SPEC.
>
> **Scope:** This file governs how AI coding agents (Antigravity, OpenAI Codex, or other CLI agents) interact with product requirements (`PRD`), feature specifications (`SPEC`), capability baselines (`CAP`) and its traceability in this repository.

---

## 1. Core Engineering & System Constraints
- **Repository configuration source:** Read `.agents/rules/engineering-profile.md` for the target stack/platform, system/resource constraints, and compliance/security standards. Treat these as repository-wide engineering guardrails.
- **Resource & Compliance Guardrails:** Respect configured budgets and controls; never store plaintext secrets in persistent storage or source control.
- Never change externally observable API/protocol contracts or user-facing behavior without a corresponding active `SPEC` update. A bug fix that restores behavior already required by an existing `FR`/`NFR` does not change the contract and does not require a new or updated `SPEC`.

---

## 2. Specification Hierarchy & Source of Truth
All planning and behavioral artifacts live under `artifacts/`:

```text
artifacts/
├── prds/                  # Write-once Lean PRDs ("Why", scope, non-goals) — NEVER merge
├── specs/
│   ├── spec-index.md      # Master router, capability/ID registry, Feature Ledger
│   ├── baseline/          # Living source of truth sharded by Product Capability (cap-XX-*.md)
│   ├── active/            # In-flight Feature SPECs (1 file per active feature: spec-XXX-*.md)
│   └── archive/           # Closed Feature SPECs (merged or abandoned)
└── architecture/          # White-box subsystem designs mapped to FR/NFR IDs
```

### Context Loading Rule (Mandatory)
- **Repository configuration is a hard gate:** Before creating or updating an active `SPEC-XXX`, read `.agents/rules/engineering-profile.md` and verify its stack/platform, system/resource, and compliance/security fields plus the Product field in `artifacts/specs/spec-index.md` are populated with concrete values and contain no template placeholders. Stop SPEC work if configuration is missing or unresolved; report the exact fields that need configuration and resume only after they are completed. Use an explicit `N/A` with a short rationale only for a constraint category that does not apply.
- **PRD readiness is a hard gate:** Before drafting or updating any active `SPEC-XXX`, require and read its matching, non-superseded `artifacts/prds/prd-XXX-<slug>.md` as the primary input. Stop SPEC work if the matching PRD is missing or if any required PRD content below is absent, still a template placeholder, or too vague to guide testable requirements. Report the missing items and resume only after the PRD is completed.
- **Required PRD content for SPEC work:** The PRD must have its matching `PRD-XXX` ID and feature title, owner and date, and state the problem and goal with measurable success criteria; target users/actors; in-scope outcomes; out-of-scope items; relevant security/compliance and platform/resource constraints (or explicitly state `N/A`); dependencies (or explicitly state `None`); and settled decisions plus any remaining open questions. Open questions may remain documented during SPEC drafting, but must be resolved before the SPEC is marked `Ready for Dev`.
- **PRD-to-SPEC completeness:** Account for every concrete bullet under the PRD's `In Scope` section. Add each outcome verbatim to the SPEC's PRD-to-SPEC Coverage Matrix and map it to one or more allocated `FR-XXX`/`NFR-XXX` requirements. Each mapped requirement must be in the SPEC and have testable acceptance criteria or a verification method. Do not mark the SPEC `Ready for Dev` until all in-scope outcomes are mapped and verified; report any outcome that cannot be translated into a testable requirement for PRD clarification. Do not add requirements that implement PRD `Out of Scope` items.
- **Before drafting, modifying, or implementing any feature:** Read `artifacts/specs/spec-index.md` first.
- **Load selectively:** Only read the specific `artifacts/specs/baseline/cap-XX-*.md` files touched by the active task. Do **not** load unrelated capability baselines into context.
- **Never treat `artifacts/prds/prd-XXX-*.md` as the current system baseline:** `PRDs` capture historical intent; `artifacts/specs/baseline/cap-XX-*.md` holds the authoritative current behavior and all FR/NFR definitions, including system-wide NFRs. `spec-index.md` is a router and registry only; it must not define or duplicate requirements.

### Adding a Capability and Allocating ID Ranges
- Before adding a capability, check whether an existing `CAP-XX` already owns that domain. Do not create a duplicate capability for an existing domain.
- Assign the next unused `CAP-XX` identifier. Capability IDs and all previously allocated FR/NFR IDs and ranges are permanent, including IDs/ranges belonging to retired capabilities; never reuse them.
- In `spec-index.md`, allocate separate contiguous FR and NFR ranges starting above the highest range already reserved for each ID type. Size each range for the capability's anticipated requirements and reasonable growth, and verify it does not overlap any current or historical allocation. Do not shrink or repurpose another capability's range to make room.
- Register the new capability, baseline path, and both reserved ranges in the Capability & ID Registry before assigning requirement IDs or drafting its active SPEC. Create its baseline file from `cap-baseline-template.md`; keep requirement definitions in that baseline, not in the index.
- FR/NFR numeric suffixes support three or more digits and can grow above 999. If a validator or integration cannot parse an extended suffix, update that tooling before assigning the ID. Never work around exhaustion by reusing or renumbering IDs.
- Update the index and create the capability baseline as one coordinated change. Include the new registry row in the same operation that adds the capability's first active SPEC.

---

## 3. Deterministic ID & Traceability Rules
1. **1:1 Feature Pairing:** Every `PRD-XXX` maps to `SPEC-XXX` using the exact same numeric ID (`PRD-018` <-> `SPEC-018`).
2. **ID Width:** `PRD`, `SPEC`, `FR`, and `NFR` numeric suffixes contain at least three digits and may grow beyond three digits (`PRD-001`, `FR-999`, `FR-1000`). Keep existing IDs unchanged; do not add leading zeroes to IDs with four or more digits. `CAP-XX` formatting is unchanged.
3. **Non-Overlapping ID Ranges:** Allocate new `FR-XXX` and `NFR-XXX` IDs strictly within the reserved ranges defined in `artifacts/specs/spec-index.md` for each `CAP-XX`. Capability ranges may extend above 999; update the registry before claiming IDs in an extended range.
4. **Permanent IDs (No Renumbering):** Capability ranges are pools for their capability; IDs in a range that have never been claimed remain available to that capability. Once an individual `FR-XXX` or `NFR-XXX` is claimed in a Feature Ledger row, never reuse, recycle, or renumber it. If a claimed ID is no longer used, keep it in that row's **Reserved FR/NFR IDs** cell marked `(unused; retired)`.
5. **Provenance Tags:** Every requirement in `artifacts/specs/baseline/cap-XX-*.md` must preserve its inline provenance tag:
   - `[ACTIVE | origin: PRD-XXX/SPEC-XXX]`
   - `[ACTIVE | origin: PRD-XXX/SPEC-XXX | updated: PRD-YYY/SPEC-YYY]`
   - `[DEPRECATED | origin: PRD-XXX/SPEC-XXX | deprecated: PRD-ZZZ/SPEC-ZZZ]`
6. **Downstream Tagging:** Reference `[SPEC-XXX][FR-XXX]` in architecture mappings, Git commit headers, and automated test case names/descriptions.
7. **Requirement Syntax Rules:**
   - **Frontend / UI & External Interfaces:** Use **Gherkin** (`Given / When / Then`).
   - **Backend / Core Logic / Daemons:** Use **EARS** (`When <trigger>, the system shall <response>`; `If <condition>, then the system shall <response>`).
   - **System-Wide & Cross-Cutting:** Use **State-Driven / Ubiquitous** syntax (`While <context>, the system must <invariant>`).

---

## 4. Mandatory Workflow & `spec-index.md` Sync Rules

### A. Drafting a New Feature SPEC (`artifacts/specs/active/spec-XXX-<slug>.md`)
When asked to create or update an active Feature SPEC from a Lean PRD:
1. Confirm repository configuration passes the gate in Section 2. If it does not, stop SPEC drafting/updating and report the missing configuration fields.
2. Confirm the matching PRD exists and passes the PRD readiness gate in Section 2. If it does not, stop SPEC drafting/updating and report the missing PRD or fields.
3. Read the matching PRD, `artifacts/specs/spec-index.md`, and only the affected `artifacts/specs/baseline/cap-XX-*.md` files.
4. If the PRD introduces a capability missing from the registry, follow **Adding a Capability and Allocating ID Ranges** before assigning FR/NFR IDs. Register the capability and create its baseline file first.
5. Group delta requirements (`[NEW]`, `[MODIFIED]`, `[DEPRECATED]`) by their target `CAP-XX` inside a **single** `artifacts/specs/active/spec-XXX-<slug>.md` file.
6. Complete the SPEC's PRD-to-SPEC Coverage Matrix and verify every PRD in-scope outcome maps to one or more testable requirements; exclude PRD out-of-scope items. Resolve or report every coverage gap before marking the SPEC `Ready for Dev`.
7. **Automatically update `artifacts/specs/spec-index.md`** in the same operation: add/update the Feature Ledger row with the status matching the SPEC (`Draft` -> `Draft`; `Ready for Dev` or `In Verification` -> `Active`), register any new capability and its ranges, and list every individually claimed FR/NFR ID in **Reserved FR/NFR IDs** so parallel work cannot collide. Keep unused/retired claimed IDs in that cell.

When implementation is complete and verification begins, change the active SPEC status to `In Verification`; keep the Feature Ledger status `Active` and preserve its complete ID reservation list. Run `validate_spec.py` only for active SPEC statuses (`Draft`, `Ready for Dev`, or `In Verification`). Merged and abandoned SPECs use their respective closeout records and are not active-SPEC validator inputs.

### B. Consolidating a Shipped Feature SPEC into Baseline
When asked to merge or close out a verified/shipped `SPEC-XXX`:
1. Merge all `[NEW]`, `[MODIFIED]`, and `[DEPRECATED]` requirements from `artifacts/specs/active/spec-XXX-<slug>.md` into their target `artifacts/specs/baseline/cap-XX-*.md` files with updated provenance tags.
2. Append a summary row to the **Capability Change Log** at the bottom of each modified `cap-XX-*.md` file.
3. **Automatically update `artifacts/specs/spec-index.md`**: set the Feature Ledger row to `Status: Merged (vX.Y)`, record the final `+`/`~`/`-` delta summary, and update `Last Updated By` in the **Capability & ID Registry**.
4. Move `artifacts/specs/active/spec-XXX-<slug>.md` to `artifacts/specs/archive/spec-XXX-<slug>.md`.
5. Preserve the full **Reserved FR/NFR IDs** list in the ledger, including claimed IDs marked `(unused; retired)`.

When a feature is canceled, mark its SPEC `Abandoned`, set the Feature Ledger status to `Abandoned`, retain all claimed IDs in **Reserved FR/NFR IDs** (mark unused ones `(unused; retired)`), and move the SPEC to `artifacts/specs/archive/` without merging its requirements into baselines.

### C. Bug-Fix Classification & Spec Sync
When fixing defects, classify the change before modifying files:
- **Case 1 — Implementation Bug (Code violates existing `FR`/`NFR`):** Fix code to restore the behavior already required by the existing requirement and add a regression test referencing `FR-XXX`/`NFR-XXX`. Because the contract is unchanged, do **not** create a PRD or SPEC.
- **Case 2 — Spec-Patch Bug (Internal requirement clarification or threshold adjustment with no externally observable contract change):** Patch `artifacts/specs/baseline/cap-XX-*.md` directly in the **same Git commit/PR** as the code fix (`[MODIFIED | fix-BUG-XXX]`) and append an entry to that file's **Capability Change Log**. If resolving the issue changes externally observable API/protocol or user-facing behavior, use a PRD and active SPEC instead.
- **Case 3 — Scope-Expanding Defect (Requires new user workflow, interface, or compliance capability):** Follow the full `Lean PRD` -> `Active Delta SPEC` -> `Baseline Merge` lifecycle.

### D. Brownfield Incremental Documentation
- Never attempt to reverse-engineer or document untouched legacy modules upfront.
- When modifying a brownfield area lacking baseline specs, document only the `FR`s and `NFR`s relevant to the touched capability in `artifacts/specs/baseline/cap-XX-*.md` before applying the feature delta.

---

## 5. SDLC Event Decision Matrix (When to Create or Update PRD / SPEC)
Beyond standard feature additions and bug fixes, agents **must** evaluate any non-feature SDLC task against the 7 triggers below before modifying code:

| # | SDLC Event / Trigger | Lean PRD (`PRD-XXX`) | Feature SPEC (`SPEC-XXX` / `CAP-XX`) | Required Agent Action |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Regulatory, Compliance & Security Audits** *(e.g., configured compliance standards, security advisories)* | **Create New** *(if mandate adds new controls)* | **Create Delta SPEC** -> Merge into `CAP-XX` | Capture new security controls, key/token rotation rules, or audit logging in `FR`/`NFR`s before coding. |
| **2** | **Platform / Infrastructure / Runtime Revisions** *(e.g., runtime upgrade, dependency or hardware change)* | **Create New** *(if user-visible capabilities or limits change)* | **Update `NFR`s & `FR`s** in `CAP-XX` | Update configured budgets, operational limits, or platform-backed behaviors in `FR`/`NFR`s. |
| **3** | **External API / Protocol Breaking Changes or Deprecations** *(e.g., schema v2, dropping legacy TLS/auth)* | **Create New** | **Create Delta SPEC** (`[MODIFIED]` / `[DEPRECATED]`) | Define backward-compatibility rules, error responses, and sunset acceptance criteria before breaking schemas. |
| **4** | **Performance Optimization & Resource Tuning** *(e.g., reducing latency, memory, or startup time)* | **Skip** *(unless marketed as a new or changed external SLA)* | **Direct Patch** to `NFR`s in `baseline/cap-XX.md` only when the change does not alter an external contract; otherwise use a **Delta SPEC** | Tighten the measurable internal threshold (e.g., startup `< 8s` -> `< 5s`) directly in `CAP-XX` + Change Log. |
| **5** | **Customer / Production Escalations & Operational Edge Cases** *(e.g., unstable network recovery, failure rollback)* | **Skip** *(if intent unchanged and external behavior is unchanged)* or **Create Mini-PRD** *(if new recovery mode or changed external behavior)* | **Patch `CAP-XX` Edge-Case Table** only when external behavior is unchanged; otherwise use a **Delta SPEC** | Add missing real-world states (e.g., recovery during interrupted upgrade) to acceptance criteria and edge-case matrices. |
| **6** | **Architecture Refactoring & Tech-Debt Paydown** *(e.g., splitting a service, replacing internal messaging)* | **Skip** | **Audit / Validate Only** *(Update only if trade-offs alter `FR`/`NFR`)* | Do **not** alter PRD/SPEC for pure internal refactoring unless latency, resource limits, or observable behavior changes. |
| **7** | **Feature Sunset / End-of-Life (EOL) Removal** *(e.g., removing an unused API or legacy UI mode)* | **Create Sunset PRD** *(documents support/migration impact)* | **Create Delta SPEC** marking `FR`s `[DEPRECATED]` | Document deprecation notices, error codes, and clean up `baseline/cap-XX.md` upon removal. |

### Enforcement Rule
- **Changes *why* we build or *what* external users/systems observe:** Require a **Lean PRD** + **Active Delta SPEC** before implementation.
- **Tightens a measurable limit (`NFR`) or clarifies existing behavior (`FR`) without changing externally observable behavior:** Require a **direct patch to `artifacts/specs/baseline/cap-XX.md`** in the same PR. If externally observable behavior changes, require a PRD and active SPEC.
- **Purely internal code/architecture with zero observable or resource-contract impact:** Modify **Architecture & Code only**; leave PRD and SPEC untouched.

---

## 6. Pre-Completion Verification Checklist for Agents
Before concluding any task that touches requirements, specs, or behavior-changing code, verify:
- [ ] The task was evaluated against **Section 4C (Bug-Fix Classification)** and **Section 5 (SDLC Event Decision Matrix)**.
- [ ] All new/modified `FR` and `NFR` IDs fall within the allocated `CAP-XX` ranges in `artifacts/specs/spec-index.md`.
- [ ] `artifacts/specs/spec-index.md` Feature Ledger and Registry reflect the latest status and IDs.
- [ ] The Feature Ledger status matches the SPEC lifecycle status; all individually claimed IDs are recorded, and unused claimed IDs remain marked retired.
- [ ] Active feature changes live in `artifacts/specs/active/spec-XXX-*.md` (not directly in `baseline/`) unless performing a Case 2 bug-fix patch, an `NFR`/edge-case baseline patch per Section 5, or post-release consolidation.
- [ ] Every PRD in-scope outcome appears in the SPEC Coverage Matrix and maps to one or more testable FR/NFR requirements; no PRD out-of-scope item was added.
- [ ] Code changes and tests reference the corresponding `FR-XXX` / `NFR-XXX` IDs.
