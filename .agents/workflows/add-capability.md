---
description: Register a new Product Capability (CAP-XX), allocate non-overlapping FR/NFR ID ranges, and create its baseline file
---

# Workflow: `/add-capability`

1. Read `AGENTS.md` and `artifacts/specs/spec-index.md` (**Capability & ID Registry**).
2. **Duplicate Check:** Verify that no existing `CAP-XX` already owns this product domain. If one does, stop and use the existing capability instead of creating a duplicate.
3. **Determine IDs & Non-Overlapping Ranges:**
   - Assign the next unused `CAP-XX` identifier (never reuse retired IDs).
   - Pick separate, contiguous `FR` and `NFR` ranges starting **above** the highest reserved range for each ID type (size them for anticipated requirements and growth; numeric suffixes may exceed 999, e.g., `FR-1000`).
   - Do **not** shrink, overlap, or repurpose any existing or historical capability range.
4. **Update Registry & Create Baseline (One Coordinated Change):**
   - Add the new row to **Capability & ID Registry** in `artifacts/specs/spec-index.md` with the capability ID, domain name, baseline path (`artifacts/specs/baseline/cap-XX-<slug>.md`), and both reserved `FR`/`NFR` ranges.
   - Create `artifacts/specs/baseline/cap-XX-<slug>.md` from `artifacts/specs/baseline/cap-baseline-template.md`.
   - Keep all requirement definitions inside the baseline file — never define or duplicate requirements in `spec-index.md`.
5. Pause for human confirmation if the domain boundary or range size is ambiguous before claiming `FR`/`NFR` IDs for an active `SPEC-XXX`.
