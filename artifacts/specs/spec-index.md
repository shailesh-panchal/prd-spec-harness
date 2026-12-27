# Specification Index & Traceability Registry
- **Product:** Access Control and Time Attendance
- **Current Baseline Version:** v1.0
- **Last Updated:** 2026-12-27

## 1. Global Non-Functional Requirement Pointers
> This index does not define NFRs. Capability baseline files are the authoritative source for all NFR definitions, including system-wide and cross-capability requirements. Use the registry below to locate the relevant baseline, then consult that file for the requirement text and provenance.

## 2. Capability & ID Registry
> `PRD`, `SPEC`, `FR`, and `NFR` numeric suffixes use at least three digits and may grow beyond 999. Existing IDs remain unchanged; capability FR/NFR ranges may be extended above 999 after checking all current and historical allocations. `CAP-XX` IDs retain their existing format.

| Cap ID | Capability Domain | Baseline File | Allocated FR Range | Allocated NFR Range | Last Updated By |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **CAP-01** | Core Auth & Security | `baseline/cap-01-core-auth.md` | `FR-001` - `FR-050` | `NFR-010` - `NFR-030` | `Template Baseline` |
| **CAP-02** | Data & API Layer | `baseline/cap-02-data-api.md` | `FR-051` - `FR-120` | `NFR-031` - `NFR-050` | `Template Baseline` |
| **CAP-03** | Client UI & Interaction | `baseline/cap-03-ui-client.md` | `FR-121` - `FR-180` | `NFR-051` - `NFR-070` | `Template Baseline` |
| **CAP-04** | Operations & Maintenance | `baseline/cap-04-ops-maintenance.md` | `FR-181` - `FR-230` | `NFR-071` - `NFR-090` | `Template Baseline` |

## 3. Feature Ledger (PRD <-> SPEC <-> Capabilities)
> Legend: `+` Added | `~` Modified | `-` Deprecated
> `Reserved FR/NFR IDs` records every individually claimed requirement ID, including claimed IDs later marked unused/retired. Unclaimed numbers inside a capability's allocated ranges remain available to that capability. Never reuse a claimed ID.
> Status mapping: SPEC `Draft` -> ledger `Draft`; SPEC `Ready for Dev` or `In Verification` -> ledger `Active`; consolidated SPEC -> `Merged (vX.Y)`; canceled SPEC -> `Abandoned`.

| PRD / SPEC ID | Feature Name | Status | Touched Capabilities | Reserved FR/NFR IDs | Requirement Delta |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **PRD-000 / SPEC-000** | Golden Reference Template Baseline | Merged (`v1.0`) | `CAP-01`, `CAP-02`, `CAP-03`, `CAP-04` | `—` | Initial template baseline |