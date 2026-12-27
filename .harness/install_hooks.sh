#!/usr/bin/env bash
set -euo pipefail

chmod +x .harness/*.py .harness/*.sh

cat << 'EOF' > .git/hooks/pre-commit
#!/usr/bin/env bash
python3 .harness/ci_spec_guard.py
EOF

chmod +x .git/hooks/pre-commit
echo "Installed .git/hooks/pre-commit -> .harness/ci-spec-guard.py"
