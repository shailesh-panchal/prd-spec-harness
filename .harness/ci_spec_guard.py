#!/usr/bin/env python3
import re
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path("artifacts")
INDEX_PATH = BASE_DIR / "specs" / "spec-index.md"

def git_staged_files() -> list[str]:
    out = subprocess.check_output(["git", "diff", "--cached", "--name-status"], text=True)
    files = []
    for line in out.strip().splitlines():
        parts = line.split("\t")
        if len(parts) >= 2:
            files.append((parts[0], parts[-1]))
    return files

def git_staged_diff(filepath: str) -> str:
    return subprocess.check_output(["git", "diff", "--cached", "--", filepath], text=True)

def main() -> int:
    staged = git_staged_files()
    if not staged:
        return 0

    errors = []
    staged_paths = [p for _, p in staged]
    index_modified = INDEX_PATH.as_posix() in staged_paths
    index_text = INDEX_PATH.read_text(encoding="utf-8") if INDEX_PATH.exists() else ""

    # Check if an archive move is happening in this commit
    archiving_spec = any(
        status.startswith("R") and "artifacts/specs/archive/" in path
        for status, path in staged
    )

    for status, path in staged:
        p = Path(path)

        # Rule 1: Guard specs/active/spec-XXX-*.md (skip template)
        if path.startswith("artifacts/specs/active/spec-") and p.name != "spec-template.md" and status != "D":
            if not index_modified:
                errors.append(f"{path} was modified without updating specs/spec-index.md")
            spec_num = re.search(r"spec-(\d{3,})-", p.name)
            if not spec_num:
                errors.append(f"Malformed SPEC filename; expected spec-<3+ digit ID>-<slug>.md: {p.name}")
            else:
                prds = list((BASE_DIR / "prds").glob(f"prd-{spec_num.group(1)}-*.md"))
                if not prds:
                    errors.append(f"Missing matching parent PRD for {p.name}")
                else:
                    res = subprocess.run(
                        [sys.executable, ".harness/validate_spec.py", path, str(prds[0]), str(INDEX_PATH)],
                        capture_output=True,
                        text=True,
                    )
                    if res.returncode != 0:
                        errors.append(f"Active spec failed linter:\n{res.stderr.strip()}")

        # Rule 2: Guard direct edits to specs/baseline/cap-XX-*.md (allow initial template/stub creation)
        if path.startswith("artifacts/specs/baseline/cap-") and status not in ("D", "A"):
            if not archiving_spec:
                diff = git_staged_diff(path)
                is_bug_patch = bool(re.search(r"\[MODIFIED\s*\|\s*fix-BUG-\d+\]", diff))
                is_nfr_or_edge_patch = bool(re.search(r"^\+.*(\*\*NFR-\d{3,}\*\*|\|\s*<|Edge Case)", diff, re.M))
                if not (is_bug_patch or is_nfr_or_edge_patch):
                    errors.append(
                        f"Direct edit to {path} blocked by AGENTS.md Section 6: "
                        "Use specs/active/spec-XXX-*.md for new features, or tag with [MODIFIED | fix-BUG-XXX]."
                    )

        # Rule 3: Guard source/test code referencing unapproved or unknown SPEC-XXX
        if not path.startswith("artifacts/") and not path.startswith(".harness/") and status != "D":
            diff = git_staged_diff(path)
            referenced_specs = set(re.findall(r"\[(SPEC-\d{3,})\]", diff))
            for spec_id in referenced_specs:
                if spec_id not in index_text:
                    errors.append(f"{path} references {spec_id}, which is not registered in spec-index.md")
                else:
                    spec_files = list((BASE_DIR / "specs" / "active").glob(f"{spec_id.lower()}-*.md"))
                    if spec_files:
                        s_text = spec_files[0].read_text(encoding="utf-8")
                        if re.search(r"\*\*Status:\*\*\s*Draft", s_text):
                            errors.append(
                                f"{path} implements {spec_id}, but {spec_files[0].name} is still in 'Draft' status."
                            )

    if errors:
        print("❌ SPEC GOVERNANCE PRE-COMMIT CHECK FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print("✅ Spec governance check passed.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
