#!/usr/bin/env python3
import re
import sys
from pathlib import Path

def validate_merge(spec_id: str, spec_filename: str, release_ver: str, base_dir: Path) -> list[str]:
    errors = []
    active_path = base_dir / "specs" / "active" / spec_filename
    archive_path = base_dir / "specs" / "archive" / spec_filename
    index_path = base_dir / "specs" / "spec-index.md"
    baseline_dir = base_dir / "specs" / "baseline"

    # 1. Verify SPEC moved from active/ to archive/
    if active_path.exists():
        errors.append(f"Active spec was not removed from {active_path}")
    if not archive_path.exists():
        errors.append(f"Merged spec not found in archive: {archive_path}")
        return errors

    archive_text = archive_path.read_text(encoding="utf-8")
    index_text = index_path.read_text(encoding="utf-8")

    # 2. Extract all FR/NFR IDs and target CAPs from archived spec
    req_ids = re.findall(r"^-\s+\*\*((?:FR|NFR)-\d{3,})\*\*\s+`\[(NEW|MODIFIED|DEPRECATED)", archive_text, re.M)
    target_caps = re.findall(r"Target:\s+(CAP-\d+)", archive_text)

    if not req_ids:
        errors.append(f"No FR/NFR IDs parsed from {archive_path}")

    # 3. Verify every requirement was merged into baseline with proper provenance tag
    all_baseline_text = ""
    for cap in set(target_caps):
        cap_files = list(baseline_dir.glob(f"{cap.lower()}-*.md"))
        if not cap_files:
            errors.append(f"Target baseline file for {cap} not found in {baseline_dir}")
            continue
        cap_text = cap_files[0].read_text(encoding="utf-8")
        all_baseline_text += "\n" + cap_text

        # Check Capability Change Log entry
        if spec_id not in cap_text:
            errors.append(f"{cap_files[0].name} Change Log does not reference {spec_id}")

    for req_id, delta_type in req_ids:
        # Match line for req_id in baseline files
        pattern = re.compile(rf"^-\s+\*\*{req_id}\*\*\s+`\[(ACTIVE|DEPRECATED)[^\]]*{spec_id}[^\]]*\]`", re.M)
        if not pattern.search(all_baseline_text):
            errors.append(f"{req_id} ({delta_type}) missing or lacks '{spec_id}' provenance tag in baseline/cap-XX-*.md")

    # 4. Verify ledger status and retain every individually reserved ID.
    ledger_cells = None
    for line in index_text.splitlines():
        if line.lstrip().startswith("|") and spec_id in line:
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if cells and spec_id in cells[0]:
                ledger_cells = cells
                break
    expected_status = f"Merged ({release_ver})"
    if not ledger_cells:
        errors.append(f"spec-index.md Feature Ledger does not show 'Merged ({release_ver})' for {spec_id}")
    elif len(ledger_cells) < 6:
        errors.append("Feature Ledger row is missing the Reserved FR/NFR IDs column.")
    else:
        if ledger_cells[2] != expected_status:
            errors.append(f"spec-index.md Feature Ledger status for {spec_id} must be '{expected_status}'")
        reserved_ids = set(re.findall(r"\b(?:FR|NFR)-\d{3,}\b", ledger_cells[4]))
        for req_id, _ in req_ids:
            if req_id not in reserved_ids:
                errors.append(f"Merged requirement ID {req_id} is missing from the Feature Ledger Reserved FR/NFR IDs cell")

    return errors

if __name__ == "__main__":
    if len(sys.argv) != 4 or not re.fullmatch(r"SPEC-\d{3,}", sys.argv[1]) or not re.fullmatch(r"spec-\d{3,}-.+\.md", sys.argv[2], re.IGNORECASE):
        print("Usage: validate_merge.py <SPEC-XXX> <spec-XXX-slug.md> <vX.Y>", file=sys.stderr)
        sys.exit(2)

    errs = validate_merge(
        sys.argv[1],
        sys.argv[2],
        sys.argv[3],
        Path("artifacts"),
    )
    if errs:
        print("BASELINE MERGE VALIDATION FAILED:", file=sys.stderr)
        for e in errs:
            print(f"  - {e}", file=sys.stderr)
        sys.exit(1)

    print("BASELINE MERGE VALIDATION PASSED.")
    sys.exit(0)
