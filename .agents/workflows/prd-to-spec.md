---
description: Draft and validate an active Feature SPEC (SPEC-XXX) from a Lean PRD (PRD-XXX)
---

# Workflow: `/prd-to-spec`

> **PRD IMMUTABILITY — HARDLINE:** Never alter, edit, rewrite, reformat, rename, move, or delete a PRD under any circumstance, including when requested during this workflow. PRDs are write-once inputs. If a PRD change is needed, stop and ask the human to make that change separately; resume only after the human provides the updated PRD.

1. Read `AGENTS.md` and `.agents/rules/engineering-profile.md`. Verify the engineering profile and Product field in `artifacts/specs/spec-index.md` pass the repository configuration gate. If any required value is missing, unresolved, or a template placeholder, stop and report the exact fields that need configuration. Then read `artifacts/specs/spec-index.md` and the matching, non-superseded Lean PRD (`artifacts/prds/prd-XXX-<slug>.md`); confirm the PRD passes the readiness gate in `AGENTS.md` before drafting.
2. Identify **only** the touched `CAP-XX` files in `artifacts/specs/baseline/` and read them. Do not load unrelated capability baselines.
3. Before drafting the SPEC or claiming requirement IDs, prepare a human-review proposal grouped by target capability. For every proposed FR and NFR, show its behavior/constraint, testable acceptance criteria or verification method, and the PRD outcome or baseline it addresses. Also list every PRD open question and any additional decision needed to make a requirement testable; give the available options and their impact where known.
4. Pause for explicit human review. The human may approve, edit, add, or remove proposed FRs/NFRs, answer an open question, or confirm that it remains open for the Draft SPEC. Apply the human's input and present the revised proposal for confirmation when it changes the proposed requirements or decisions. Do not treat silence or an unreviewed proposal as approval. If interactive input is unavailable, stop before creating the SPEC or changing the Feature Ledger.
   - Accept human decisions only when consistent with the parent PRD, repository profile, and existing baselines. If input changes feature scope, conflicts with an Out of Scope item, or conflicts with a repository guardrail, explain the conflict and ask the human to make any required PRD change separately; do not edit the PRD or silently add the behavior to the SPEC.
   - Do not claim or reserve FR/NFR IDs until the human has confirmed the requirement content. After confirmation, allocate the next free IDs within each target `CAP-XX` range. PRD/SPEC/FR/NFR numeric suffixes must contain at least three digits and may grow beyond 999; update the registry before claiming an extended capability range.
5. Follow `.harness/prompts/writer.md` to draft `artifacts/specs/active/spec-XXX-<slug>.md` using `artifacts/specs/active/feature-spec-template.md`. Record confirmed human decisions in the SPEC and preserve unanswered questions as open questions in a `Draft`; do not resolve them by assumption.
6. Complete the SPEC PRD-to-SPEC Coverage Matrix: every concrete PRD `In Scope` bullet must map to one or more defined, testable FR/NFR requirements; no `Out of Scope` item may be implemented.
7. Update `artifacts/specs/spec-index.md` Section 3 (Feature Ledger) with a status matching the SPEC (`Draft` for a draft SPEC; `Active` for `Ready for Dev` or `In Verification`), list every claimed ID in `Reserved FR/NFR IDs`, and record the exact delta IDs.
8. Run the deterministic linter:
   ```bash
   python3 .harness/validate_spec.py artifacts/specs/active/spec-XXX-<slug>.md artifacts/prds/prd-XXX-<slug>.md artifacts/specs/spec-index.md
   ```
9. Review the generated SPEC against `.harness/prompts/critic.md`. Fix any issues and re-run `validate_spec.py` until it passes with exit code `0`.
10. After critic approval, change the SPEC status from `Draft` to `Ready for Dev` and the Feature Ledger status from `Draft` to `Active` only if all open questions have been resolved. Otherwise, keep both statuses at `Draft`, retain the complete Reserved FR/NFR IDs list, and report which human decisions remain. Run `validate_spec.py` after any status transition.
