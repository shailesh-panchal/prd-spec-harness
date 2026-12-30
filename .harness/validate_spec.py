#!/usr/bin/env python3
import re
import sys
from pathlib import Path

BANNED_WORDS = [r"\btbd\b", r"\btodo\b", r"\betc\b", r"\bfast\b", r"\buser-friendly\b", r"\bgracefully\b"]
REQUIRED_SECTIONS = [
    "## 1. Feature Summary & Behavioral Flow",
    "## 2. PRD-to-SPEC Coverage Matrix",
    "## 3. User Scenarios & Testing",
    "## 4. Interface Contracts, Data Schemas & State Lifecycle",
    "## 5. Delta Functional Requirements",
    "## 6. Delta Non-Functional Requirements",
    "## 8. Interface & State Edge Cases",
    "## 9. Assumptions & Spec-Level Open Questions",
]

def normalize_text(value: str) -> str:
    return " ".join(value.strip().strip("`").split())

def extract_prd_scope_outcomes(prd_text: str) -> list[str]:
    lines = prd_text.splitlines()
    in_scope = False
    outcomes = []
    for line in lines:
        if re.match(r"^###\s+In Scope\b", line):
            in_scope = True
            continue
        if in_scope and re.match(r"^###\s+Out of Scope\b", line):
            break
        if in_scope:
            match = re.match(r"^\s*[-*]\s+(.+?)\s*$", line)
            if match:
                outcome = match.group(1).strip()
                if outcome and not re.fullmatch(r"<Outcome\s+\d+>", outcome, re.IGNORECASE):
                    outcomes.append(outcome)
    return outcomes

def extract_coverage_rows(spec_text: str) -> list[tuple[str, str, str]]:
    lines = spec_text.splitlines()
    in_matrix = False
    rows = []
    for line in lines:
        if line.strip().startswith("## 2. PRD-to-SPEC Coverage Matrix"):
            in_matrix = True
            continue
        if in_matrix and line.startswith("## "):
            break
        if in_matrix and line.strip().startswith("|") and not re.match(r"^\s*\|\s*:?-+", line):
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if len(cells) >= 3 and cells[0].lower() != "prd in-scope outcome (verbatim)":
                rows.append((cells[0], cells[1], cells[2]))
    return rows

def parse_index_ranges(index_text: str) -> dict:
    ranges = {}
    pattern = re.compile(
        r"\|\s*\*\*(CAP-\d+)\*\*\s*\|[^|]+\|[^|]+\|\s*`FR-(\d{3,})`\s*-\s*`FR-(\d{3,})`\s*\|\s*`NFR-(\d{3,})`\s*-\s*`NFR-(\d{3,})`"
    )
    for m in pattern.finditer(index_text):
        cap, fr_s, fr_e, nfr_s, nfr_e = m.groups()
        ranges[cap] = {
            "fr": (int(fr_s), int(fr_e)),
            "nfr": (int(nfr_s), int(nfr_e)),
        }
    return ranges

def find_ledger_row(index_text: str, spec_id: str) -> list[str] | None:
    for line in index_text.splitlines():
        if not line.lstrip().startswith("|") or spec_id not in line:
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if cells and spec_id in cells[0]:
            return cells
    return None

def validate(spec_path: Path, prd_path: Path, index_path: Path) -> list[str]:
    errors = []
    if not spec_path.exists():
        return [f"Missing output spec: {spec_path}"]

    spec_text = spec_path.read_text(encoding="utf-8")
    prd_text = prd_path.read_text(encoding="utf-8")
    index_text = index_path.read_text(encoding="utf-8")

    # 1. Verify 1:1 PRD <-> SPEC ID Pairing
    prd_num = re.search(r"prd-(\d{3,})-", prd_path.name)
    spec_num = re.search(r"spec-(\d{3,})-", spec_path.name)
    if not prd_num or not spec_num or prd_num.group(1) != spec_num.group(1):
        errors.append(f"ID mismatch: {prd_path.name} must map 1:1 to spec-{prd_num.group(1) if prd_num else 'XXX'}-*.md")
    spec_id = f"SPEC-{spec_num.group(1)}" if spec_num else "SPEC-XXX"

    # 2. Verify Required Template Sections
    for sec in REQUIRED_SECTIONS:
        if sec not in spec_text:
            errors.append(f"Missing required template section: '{sec}'")

    # 3. Verify Ambiguity / Placeholder Ban
    for word in BANNED_WORDS:
        for match in re.finditer(word, spec_text, re.IGNORECASE):
            errors.append(f"Banned ambiguous/placeholder term found: '{match.group(0)}'")

    # 4. Verify FR/NFR IDs fall within allocated CAP-XX ranges in spec-index.md
    cap_ranges = parse_index_ranges(index_text)
    current_cap = None
    allocated_ids = []

    for line in spec_text.splitlines():
        cap_hdr = re.match(r"^###\s+Target:\s+(CAP-\d+)", line)
        if cap_hdr:
            current_cap = cap_hdr.group(1)
            if current_cap not in cap_ranges:
                errors.append(f"Unknown capability '{current_cap}' not found in spec-index.md")

        fr_match = re.match(r"^-\s+\*\*(FR-(\d{3,}))\*\*\s+`\[(NEW|MODIFIED|DEPRECATED)", line)
        if fr_match:
            full_id, num_str, tag = fr_match.groups()
            allocated_ids.append((full_id, tag))
            if not current_cap:
                errors.append(f"{full_id} is not grouped under a '### Target: CAP-XX' heading")
            elif current_cap in cap_ranges:
                low, high = cap_ranges[current_cap]["fr"]
                if not (low <= int(num_str) <= high):
                    errors.append(f"{full_id} is outside {current_cap} allocated range FR-{low:03d}..FR-{high:03d}")

        nfr_match = re.match(r"^-\s+\*\*(NFR-(\d{3,}))\*\*\s+`\[(NEW|MODIFIED|DEPRECATED)[^`]*Target:\s+(CAP-\d+)", line)
        if nfr_match:
            full_id, num_str, tag, target_cap = nfr_match.groups()
            allocated_ids.append((full_id, tag))
            if target_cap in cap_ranges:
                low, high = cap_ranges[target_cap]["nfr"]
                if not (low <= int(num_str) <= high):
                    errors.append(f"{full_id} is outside {target_cap} allocated range NFR-{low:03d}..NFR-{high:03d}")

    if not allocated_ids:
        errors.append("No delta FR-XXX or NFR-XXX requirements found.")

    # 5. Verify every concrete PRD in-scope outcome maps to defined, verifiable SPEC requirements.
    scope_outcomes = extract_prd_scope_outcomes(prd_text)
    coverage_rows = extract_coverage_rows(spec_text)
    if not scope_outcomes:
        errors.append("PRD has no concrete in-scope outcomes to trace; complete its In Scope section before SPEC readiness.")
    for outcome in scope_outcomes:
        matching_rows = [row for row in coverage_rows if normalize_text(outcome) in normalize_text(row[0])]
        if not matching_rows:
            errors.append(f"PRD in-scope outcome is missing from the SPEC Coverage Matrix: '{outcome}'")
            continue
        mapped_ids = set()
        for _, mapped_cell, _ in matching_rows:
            mapped_ids.update(re.findall(r"\b(?:FR|NFR)-\d{3,}\b", mapped_cell))
        if not mapped_ids:
            errors.append(f"PRD in-scope outcome has no mapped FR/NFR requirement ID: '{outcome}'")
            continue
        for req_id in sorted(mapped_ids):
            if req_id not in {req_id_value for req_id_value, _ in allocated_ids}:
                errors.append(f"Coverage row for '{outcome}' maps to undefined SPEC requirement {req_id}")
                continue
            req_heading = re.compile(rf"^\s*-\s+\*\*{re.escape(req_id)}\*\*", re.MULTILINE)
            match = req_heading.search(spec_text)
            next_req = re.compile(r"^\s*-\s+\*\*(?:FR|NFR)-\d{3,}\*\*", re.MULTILINE)
            next_match = next_req.search(spec_text, match.end()) if match else None
            requirement_block = spec_text[match.start():next_match.start() if next_match else len(spec_text)] if match else ""
            verification_field = "Verification Method" if req_id.startswith("NFR-") else "Acceptance Criteria"
            if verification_field.lower() not in requirement_block.lower():
                errors.append(f"Mapped requirement {req_id} lacks '{verification_field}' for PRD outcome '{outcome}'")

    # 6. Verify Feature Ledger status and individual ID reservations.
    ledger_cells = find_ledger_row(index_text, spec_id)
    if not ledger_cells:
        errors.append(f"{spec_id} is missing from the Feature Ledger in spec-index.md")
    else:
        status_match = re.search(r"^\s*-\s+\*\*Status:\*\*\s*(Draft|Ready for Dev|In Verification)\b", spec_text, re.M)
        if not status_match:
            errors.append("validate_spec.py accepts active SPEC statuses only: Draft, Ready for Dev, or In Verification.")
        else:
            spec_status = status_match.group(1)
            expected_ledger_status = "Draft" if spec_status == "Draft" else "Active"
            if len(ledger_cells) < 6:
                errors.append("Feature Ledger row is missing the Reserved FR/NFR IDs column.")
            elif ledger_cells[2] != expected_ledger_status:
                errors.append(f"Feature Ledger status must be '{expected_ledger_status}' when SPEC status is '{spec_status}'.")

        if len(ledger_cells) >= 6:
            reserved_ids = set(re.findall(r"\b(?:FR|NFR)-\d{3,}\b", ledger_cells[4]))
            for req_id, _ in allocated_ids:
                if req_id not in reserved_ids:
                    errors.append(f"Allocated ID {req_id} is missing from the Feature Ledger Reserved FR/NFR IDs cell.")

    return errors

if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: validate_spec.py <spec_path> <prd_path> <index_path>", file=sys.stderr)
        sys.exit(2)

    errs = validate(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
    if errs:
        print("SPEC VALIDATION FAILED:", file=sys.stderr)
        for e in errs:
            print(f"  - {e}", file=sys.stderr)
        sys.exit(1)

    print("SPEC VALIDATION PASSED.")
    sys.exit(0)
