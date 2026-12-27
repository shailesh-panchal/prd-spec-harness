#!/usr/bin/env python3
import re
import sys
from pathlib import Path


def promote(spec_path: Path, index_path: Path) -> list[str]:
    if not spec_path.exists():
        return [f"Missing SPEC: {spec_path}"]
    if not index_path.exists():
        return [f"Missing spec index: {index_path}"]

    spec_text = spec_path.read_text(encoding="utf-8")
    index_text = index_path.read_text(encoding="utf-8")
    spec_match = re.search(r"spec-(\d{3,})-", spec_path.name, re.IGNORECASE)
    if not spec_match:
        return [f"Cannot determine SPEC ID from filename: {spec_path.name}"]
    spec_id = f"SPEC-{spec_match.group(1)}"

    status_pattern = re.compile(r"^(\s*-\s+\*\*Status:\*\*\s*)Draft(\s*)$", re.MULTILINE)
    spec_text, status_count = status_pattern.subn(r"\1Ready for Dev\2", spec_text, count=1)
    if status_count != 1:
        return [f"{spec_id} must have exactly one current 'Draft' status before promotion."]

    ledger_lines = index_text.splitlines(keepends=True)
    matching_rows = []
    for i, line in enumerate(ledger_lines):
        if not line.lstrip().startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) >= 6 and spec_id in cells[0]:
            matching_rows.append((i, cells))
    if len(matching_rows) != 1:
        return [f"Expected exactly one Feature Ledger row for {spec_id}; found {len(matching_rows)}."]

    row_index, cells = matching_rows[0]
    if cells[2] != "Draft":
        return [f"Feature Ledger status for {spec_id} must be 'Draft' before promotion; found '{cells[2]}'."]

    split_line = ledger_lines[row_index].split("|")
    if len(split_line) < 8:
        return [f"Feature Ledger row for {spec_id} is malformed or lacks the Reserved FR/NFR IDs column."]
    split_line[3] = " Active "
    ledger_lines[row_index] = "|".join(split_line)

    spec_path.write_text(spec_text, encoding="utf-8")
    index_path.write_text("".join(ledger_lines), encoding="utf-8")
    return []


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: promote_spec.py <spec_path> <index_path>", file=sys.stderr)
        sys.exit(2)
    failures = promote(Path(sys.argv[1]), Path(sys.argv[2]))
    if failures:
        for failure in failures:
            print(f"SPEC PROMOTION FAILED: {failure}", file=sys.stderr)
        sys.exit(1)
    print("SPEC promoted to Ready for Dev; Feature Ledger promoted to Active.")
