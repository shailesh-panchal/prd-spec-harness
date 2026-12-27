# AGENTS.md — Repository & Specification Governance Rules

> **Scope:** This file governs how AI coding agents (OpenAI Codex, BMad agents) interact with product requirements (`PRD`), feature specifications (`SPEC`), capability baselines (`CAP`), architecture, and source code in this repository.

---

## 1. Core Engineering & System Constraints
- **Target Architecture & Stack:** Embedded Linux (ARM64) with C backend services, BusyBox/`init.d` runtime, ONVIF/HTTPS protocols, and Web UI frontend.
- **Resource & Compliance Guardrails:**
  - Respect strict RAM and SPI NAND flash (128 KB PEB) budgets; avoid unnecessary heap churn or excessive flash write amplification.
  - Enforce security and regulatory compliance (e.g., STQC requirements, zero plaintext secrets on persistent storage).
  - Never alter external protocol contracts (ONVIF, custom XML/JSON over HTTPS) or UI behavior without a corresponding `SPEC` update.

---

## 2. Specification Hierarchy & Source of Truth
All planning and behavioral artifacts live under `_bmad-output/planning-artifacts/`:

```text
_bmad-output/planning-artifacts/
├── prds/                  # Write-once Lean PRDs ("Why", scope, non-goals) — NEVER merge
├── specs/
│   ├── spec-index.md      # Master router, Global NFRs, ID ranges, Feature Ledger
│   ├── baseline/          # Living source of truth sharded by Product Capability (cap-XX-*.md)
│   ├── active/            # In-flight Feature SPECs (1 file per active feature: spec-XXX-*.md)
│   └── archive/           # Shipped Feature SPECs (moved here after baseline merge)
└── architecture/          # White-box subsystem designs mapped to FR/NFR IDs
```

### Context Loading Rule (Mandatory)
- **Before drafting, modifying, or implementing any feature:** Read `specs/spec-index.md` first.
- **Load selectively:** Only read the specific `specs/baseline/cap-XX-*.md` files touched by the active task. Do **not** load unrelated capability baselines into context.
- **Never treat `prds/prd-XXX-*.md` as the current system baseline:** `PRDs` capture historical intent; `specs/baseline/cap-XX-*.md` holds the authoritative current behavior.

---

## 3. Deterministic ID & Traceability Rules
1. **1:1 Feature Pairing:** Every `PRD-XXX` maps to `SPEC-XXX` using the exact same numeric ID (`PRD-018` <-> `SPEC-018`).
2. **Non-Overlapping ID Ranges:** Allocate new `FR-XXX` and `NFR-XXX` IDs strictly within the reserved ranges defined in `specs/spec-index.md` for each `CAP-XX`.
3. **Permanent IDs (No Renumbering):** Never reuse, recycle, or renumber any `FR-XXX` or `NFR-XXX` ID. Mark obsolete requirements as `[DEPRECATED]` with a pointer to the superseding ID or archived spec.
4. **Provenance Tags:** Every requirement in `specs/baseline/cap-XX-*.md` must preserve its inline provenance tag:
   - `[ACTIVE | origin: PRD-XXX/SPEC-XXX]`
   - `[ACTIVE | origin: PRD-XXX/SPEC-XXX | updated: PRD-YYY/SPEC-YYY]`
   - `[DEPRECATED | origin: PRD-XXX/SPEC-XXX | deprecated: PRD-ZZZ/SPEC-ZZZ]`
5. **Downstream Tagging:** Reference `[SPEC-XXX][FR-XXX]` in architecture mappings, Git commit headers, and automated test case names/descriptions.

---

## 4. Mandatory Workflow & `spec-index.md` Sync Rules

### A. Drafting a New Feature SPEC (`specs/active/spec-XXX-<slug>.md`)
When asked to create or update an active Feature SPEC from a Lean PRD:
1. Read `prds/prd-XXX-<slug>.md`, `specs/spec-index.md`, and only the affected `specs/baseline/cap-XX-*.md` files.
2. Group delta requirements (`[NEW]`, `[MODIFIED]`, `[DEPRECATED]`) by their target `CAP-XX` inside a **single** `specs/active/spec-XXX-<slug>.md` file.
3. **Automatically update `specs/spec-index.md`** in the same operation: add/update the row in the **Feature Ledger** with `Status: Active` and reserve the newly allocated `FR`/`NFR` IDs so parallel work cannot collide.

### B. Consolidating a Shipped Feature SPEC into Baseline
When asked to merge or close out a verified/shipped `SPEC-XXX`:
1. Merge all `[NEW]`, `[MODIFIED]`, and `[DEPRECATED]` requirements from `specs/active/spec-XXX-<slug>.md` into their target `specs/baseline/cap-XX-*.md` files with updated provenance tags.
2. Append a summary row to the **Capability Change Log** at the bottom of each modified `cap-XX-*.md` file.
3. **Automatically update `specs/spec-index.md`**: set the Feature Ledger row to `Status: Merged (vX.Y)`, record the final `+`/`~`/`-` delta summary, and update `Last Updated By` in the **Capability & ID Registry**.
4. Move `specs/active/spec-XXX-<slug>.md` to `specs/archive/spec-XXX-<slug>.md`.

### C. Bug-Fix Classification & Spec Sync
When fixing defects, classify the change before modifying files:
- **Case 1 — Implementation Bug (Code violates existing `FR`/`NFR`):** Fix code and add a regression test referencing `FR-XXX`. Do **not** create a PRD or SPEC.
- **Case 2 — Spec-Patch Bug (Tightening an `NFR` threshold or clarifying an `FR` edge case without changing feature scope):** Patch `specs/baseline/cap-XX-*.md` directly in the **same Git commit/PR** as the code fix (`[MODIFIED | fix-BUG-XXX]`) and append an entry to that file's **Capability Change Log**.
- **Case 3 — Scope-Expanding Defect (Requires new user workflow, interface, or compliance capability):** Follow the full `Lean PRD` -> `Active Delta SPEC` -> `Baseline Merge` lifecycle.

### D. Brownfield Incremental Documentation
- Never attempt to reverse-engineer or document untouched legacy modules upfront.
- When modifying a brownfield area lacking baseline specs, document only the `FR`s and `NFR`s relevant to the touched capability in `specs/baseline/cap-XX-*.md` before applying the feature delta.

---

## 5. SDLC Event Decision Matrix (When to Create or Update PRD / SPEC)
Beyond standard feature additions and bug fixes, agents **must** evaluate any non-feature SDLC task against the 7 triggers below before modifying code:

| # | SDLC Event / Trigger | Lean PRD (`PRD-XXX`) | Feature SPEC (`SPEC-XXX` / `CAP-XX`) | Required Agent Action |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Regulatory, Compliance & Security Audits** *(e.g., STQC, ONVIF profile updates, CVE advisories)* | **Create New** *(if mandate adds new controls)* | **Create Delta SPEC** -> Merge into `CAP-XX` | Capture new cipher mandates, key/token rotation rules, or audit logging in `FR`/`NFR`s before coding. |
| **2** | **Hardware / SoC / BOM Revisions** *(e.g., sensor/flash change, TPM addition)* | **Create New** *(if user-visible capabilities or limits change)* | **Update `NFR`s & `FR`s** in `CAP-XX` | Update RAM/flash budgets, thermal limits, or hardware-backed crypto behaviors in `NFR`/`FR`s. |
| **3** | **External Protocol / API Breaking Changes or Deprecations** *(e.g., ONVIF/HTTPS schema v2, dropping legacy TLS)* | **Create New** | **Create Delta SPEC** (`[MODIFIED]` / `[DEPRECATED]`) | Define backward-compatibility rules, error responses, and sunset acceptance criteria before breaking schemas. |
| **4** | **Performance Optimization & Resource Tuning** *(e.g., reducing stream latency or boot time)* | **Skip** *(unless marketed as a new SLA)* | **Direct Patch** to `NFR`s in `baseline/cap-XX.md` | Tighten the measurable threshold (e.g., cold boot `< 8s` -> `< 5s`) directly in `CAP-XX` + Change Log. |
| **5** | **Customer / Field Escalations & Operational Edge Cases** *(e.g., unstable network recovery, power-loss behavior)* | **Skip** *(if intent unchanged)* or **Create Mini-PRD** *(if new recovery mode)* | **Patch `CAP-XX` Edge-Case Table** or **Delta SPEC** | Add missing real-world states (e.g., brownout recovery during OTA) to acceptance criteria and edge-case matrices. |
| **6** | **Architecture Refactoring & Tech-Debt Paydown** *(e.g., splitting a C daemon, replacing IPC)* | **Skip** | **Audit / Validate Only** *(Update only if trade-offs alter `FR`/`NFR`)* | Do **not** alter PRD/SPEC for pure internal refactoring unless latency, memory limits, or observable behavior changes. |
| **7** | **Feature Sunset / End-of-Life (EOL) Removal** *(e.g., removing an unused protocol or legacy UI mode)* | **Create Sunset PRD** *(documents support/migration impact)* | **Create Delta SPEC** marking `FR`s `[DEPRECATED]` | Document deprecation notices, error codes, and clean up `baseline/cap-XX.md` upon removal. |

### Enforcement Rule
- **Changes *why* we build or *what* external users/systems observe:** Require a **Lean PRD** + **Active Delta SPEC** before implementation.
- **Tightens a measurable limit (`NFR`) or clarifies existing behavior (`FR`):** Require a **direct patch to `specs/baseline/cap-XX.md`** in the same PR.
- **Purely internal code/architecture with zero observable or resource-contract impact:** Modify **Architecture & Code only**; leave PRD and SPEC untouched.

---

## 6. Pre-Completion Verification Checklist for Agents
Before concluding any task that touches requirements, specs, or behavior-changing code, verify:
- [ ] The task was evaluated against **Section 4C (Bug-Fix Classification)** and **Section 5 (SDLC Event Decision Matrix)**.
- [ ] All new/modified `FR` and `NFR` IDs fall within the allocated `CAP-XX` ranges in `specs/spec-index.md`.
- [ ] `specs/spec-index.md` Feature Ledger and Registry reflect the latest status and IDs.
- [ ] Active feature changes live in `specs/active/spec-XXX-*.md` (not directly in `baseline/`) unless performing a Case 2 bug-fix patch, an `NFR`/edge-case baseline patch per Section 5, or post-release consolidation.
- [ ] Code changes and tests reference the corresponding `FR-XXX` / `NFR-XXX` IDs.
