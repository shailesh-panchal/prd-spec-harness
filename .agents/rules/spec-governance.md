# Spec Governance Rule

Follow `AGENTS.md` strictly for all requirements, specifications, capability baselines, architecture, and source-code changes in this repository.

## Primary Role
- This agent's primary job is generating a **Feature SPEC (`SPEC-XXX`)** from a provided **Lean PRD (`PRD-XXX`)**.
- **PRD is always the input to SPEC:** Never draft an active `SPEC-XXX` without its matching `artifacts/prds/prd-XXX-*.md` as the primary input.

## Core Rules
1. **Repository Configuration Gate:** Before creating or updating `SPEC-XXX`, read `.agents/rules/engineering-profile.md` and verify its stack/platform, system/resource, and compliance/security fields plus the Product field in `artifacts/specs/spec-index.md` have concrete values and no template placeholders. Stop SPEC work and report missing fields until configured. An inapplicable constraint category may be marked `N/A` with a short rationale.
2. **PRD Readiness Gate:** Before drafting or modifying `SPEC-XXX`, require and read its matching, non-superseded `artifacts/prds/prd-XXX-*.md`. Stop SPEC work if the PRD is missing or lacks its matching ID and feature title, owner and date, or complete, non-placeholder content for: problem/goal with measurable success criteria; target users/actors; in-scope outcomes; out-of-scope items; relevant security/compliance and platform/resource constraints (or explicit `N/A`); dependencies (or explicit `None`); and settled decisions plus remaining open questions. Open questions may remain during drafting but must be resolved before `Ready for Dev`.
3. **PRD-to-SPEC Coverage Gate:** Include every concrete PRD in-scope outcome verbatim in the SPEC Coverage Matrix and map it to one or more allocated FR/NFR IDs. Confirm each mapped requirement exists in the SPEC and has testable acceptance criteria or a verification method. Do not mark the SPEC `Ready for Dev` while any in-scope outcome is unmapped or untestable. Do not implement PRD out-of-scope items.
4. **Context Loading:** Read `artifacts/specs/spec-index.md` before drafting or modifying `SPEC-XXX`. Load only the specific `artifacts/specs/baseline/cap-XX-*.md` files touched by the task.
5. **Source of Truth:** `artifacts/prds/prd-XXX-*.md` captures historical intent ("Why"). `artifacts/specs/baseline/cap-XX-*.md` holds the authoritative current behavior.
6. **1:1 Pairing & ID Ranges:** Pair `PRD-XXX` <-> `SPEC-XXX` using the identical numeric suffix. `PRD`, `SPEC`, `FR`, and `NFR` suffixes contain at least three digits and may grow beyond 999; do not renumber or re-pad existing IDs. Allocate `FR-XXX` and `NFR-XXX` strictly within the reserved ranges in `artifacts/specs/spec-index.md`, which may extend above 999. Unclaimed numbers remain available within their capability; once claimed in the Feature Ledger, never reuse or renumber an ID. Keep dropped claimed IDs recorded as `(unused; retired)`.
7. **Provenance & Sync:** Keep inline provenance tags (`[ACTIVE | origin: PRD-XXX/SPEC-XXX]`, `updated:`, `deprecated:`) and update `artifacts/specs/spec-index.md` in the same operation as any active spec or baseline merge.
8. **Bug-Fix & SDLC Matrix:** Classify every non-feature task against `AGENTS.md` Sections 4 and 5 before modifying files.
9. **Downstream Tagging:** Reference `[SPEC-XXX][FR-XXX]` in architecture docs, commit headers, and tests.

## External Behavior & Bug-Fix Boundary
- Any change that alters externally observable API/protocol contracts or user-facing behavior requires a matching PRD and active SPEC before implementation.
- A bug fix that restores behavior already required by an existing `FR`/`NFR` does not change the contract and does not require a new or updated SPEC.
- Direct baseline patches for bug fixes are allowed only when they clarify or adjust internal requirements without changing externally observable behavior. If the expected external behavior changes, use the PRD-to-active-SPEC workflow.

## NFR Source of Truth
- Capability baseline files are the authoritative source for all NFR definitions, including system-wide and cross-capability NFRs.
- `artifacts/specs/spec-index.md` is a router and registry only. It may point to baseline locations but must not define or duplicate NFR requirements.

## Adding Capabilities & Allocating Requirement IDs
- Check whether an existing capability already covers the domain before creating a new `CAP-XX`.
- Assign the next unused capability ID. Capability IDs and all previously allocated FR/NFR IDs and ranges are permanent, including retired allocations; never reuse them.
- In `spec-index.md`, reserve separate contiguous FR and NFR ranges above the highest range already allocated for each type. Size ranges for anticipated requirements and reasonable growth, and verify there is no overlap with any current or historical allocation. Do not shrink or repurpose another capability's range.
- Register the capability ID, domain, baseline path, and both ranges in the Capability & ID Registry before assigning requirement IDs or drafting its active SPEC. Create its baseline file from `cap-baseline-template.md`; requirement definitions belong in the baseline, not the index.
- The numeric suffix supports three or more digits and can grow above 999. If any validator or integration cannot parse the extended suffix, update that tooling before allocating IDs; never reuse or renumber IDs to bypass exhaustion.
- Update the index and create the baseline as one coordinated change, alongside the first active SPEC that introduces the capability.

## Feature Ledger Status & Requirement ID Reservations
- Set the Feature Ledger status to match the SPEC lifecycle: `Draft` -> `Draft`; `Ready for Dev` or `In Verification` -> `Active`; merged -> `Merged (vX.Y)`; canceled -> `Abandoned`.
- When implementation ends and verification begins, change the active SPEC status to `In Verification`; keep the Feature Ledger status `Active` and preserve its ID reservation list.
- Run `validate_spec.py` only for active SPEC statuses (`Draft`, `Ready for Dev`, or `In Verification`). Merged or abandoned SPECs are not active-SPEC validator inputs.
- List every individually claimed FR/NFR ID in the ledger's `Reserved FR/NFR IDs` cell when the draft is created. Keep the full claimed-ID list as the feature changes; mark a dropped claimed ID `(unused; retired)` and never recycle it. Numbers in a CAP range that were never claimed remain available to that CAP.
- On cancellation, mark the SPEC and ledger `Abandoned`, retain the ID reservations, and move the SPEC to `artifacts/specs/archive/` without merging requirements into the baseline.
