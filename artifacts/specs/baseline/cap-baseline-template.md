# CAP-XX: <Capability Domain Name>
- **Baseline File:** `artifacts/specs/baseline/cap-XX-<slug>.md`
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
  - *Superseded by `FR-018` in `artifacts/specs/archive/spec-005-<slug>.md`.*

## 3. Active Non-Functional Requirements
- **NFR-010** `[ACTIVE | origin: PRD-001/SPEC-001]`:
  - **Constraint:** <Measurable performance, resource, or compliance requirement>.

## 4. Capability Change Log
| Date | Release | Source (`PRD/SPEC` or `BUG`) | Changed IDs | Summary of Change |
| :--- | :--- | :--- | :--- | :--- |
| YYYY-MM-DD | v1.0 | `PRD-001 / SPEC-001` | `FR-001..003`, `NFR-010` | Initial capability baseline |
