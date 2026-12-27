#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <artifacts/specs/active/spec-XXX-slug.md> <vX.Y>" >&2
  exit 2
fi

SPEC_PATH="$1"     # e.g., artifacts/specs/active/spec-001-my-feature.md
RELEASE_VER="$2"   # e.g., v1.1
AGENT_CMD="${AGENT_CMD:-codex exec --full-auto}"

SPEC_FILENAME=$(basename "$SPEC_PATH")
if [[ ! "$SPEC_FILENAME" =~ ^spec-[0-9]{3,}-.+\.md$ ]]; then
  echo "Invalid SPEC filename: expected spec-<3+ digit ID>-<slug>.md" >&2
  exit 2
fi
SPEC_NUM=$(echo "$SPEC_FILENAME" | grep -oE 'spec-[0-9]{3,}' | grep -oE '[0-9]{3,}')
SPEC_ID="SPEC-$SPEC_NUM"

MAX_RETRIES=3
FEEDBACK=""

run_agent() {
  local prompt="$1"
  local label="$2"
  local prompt_file=".harness/${label}-prompt.log"
  printf "%s\n" "$prompt" > "$prompt_file"

  if [[ "$AGENT_CMD" == "print" ]]; then
    echo "Rendered prompt saved to: $prompt_file"
    return 0
  fi

  # shellcheck disable=SC2086
  $AGENT_CMD "$prompt"
}

for ((i=1; i<=MAX_RETRIES; i++)); do
  echo "=== [Attempt $i/$MAX_RETRIES] Merging $SPEC_ID into Capability Baselines ==="

  MERGER_PROMPT=$(sed \
    -e "s|{{SPEC_PATH}}|$SPEC_PATH|g" \
    -e "s|{{SPEC_FILENAME}}|$SPEC_FILENAME|g" \
    -e "s|{{RELEASE_VER}}|$RELEASE_VER|g" \
    .harness/prompts/merger.md)

  if [[ -n "$FEEDBACK" ]]; then
    MERGER_PROMPT="$MERGER_PROMPT"$'\n\n'"FIX THESE MERGE ERRORS:"$'\n'"$FEEDBACK"
  fi

  run_agent "$MERGER_PROMPT" "merger"
  if [[ "$AGENT_CMD" == "print" ]]; then
    echo "Interactive mode: run the rendered merger prompt above, then re-run Gate:"
    echo "  python3 .harness/validate_merge.py \"$SPEC_ID\" \"$SPEC_FILENAME\" \"$RELEASE_VER\""
    exit 0
  fi

  echo "=== [Gate] Running validate_merge.py ==="
  if LINT_OUT=$(python3 .harness/validate_merge.py "$SPEC_ID" "$SPEC_FILENAME" "$RELEASE_VER" 2>&1); then
    echo "$LINT_OUT"
    echo "SUCCESS: $SPEC_ID consolidated into baseline and archived."
    exit 0
  else
    echo "$LINT_OUT"
    FEEDBACK="$LINT_OUT"
  fi
done

echo "FAILED: Baseline merge failed after $MAX_RETRIES attempts." >&2
exit 1
