#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 <artifacts/prds/prd-XXX-slug.md>" >&2
  exit 2
fi

PRD_PATH="$1" # e.g., artifacts/prds/prd-001-my-feature.md
BASE_DIR="artifacts"
INDEX_PATH="$BASE_DIR/specs/spec-index.md"
AGENT_CMD="${AGENT_CMD:-codex exec --full-auto}"

FILENAME=$(basename "$PRD_PATH")
if [[ ! "$FILENAME" =~ ^prd-[0-9]{3,}-[A-Za-z0-9][A-Za-z0-9-]*\.md$ ]]; then
  echo "Invalid PRD filename: expected prd-<3+ digit ID>-<slug>.md" >&2
  exit 2
fi
SPEC_NAME="${FILENAME/prd-/spec-}"
SPEC_PATH="$BASE_DIR/specs/active/$SPEC_NAME"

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
  echo "=== [Attempt $i/$MAX_RETRIES] Drafting $SPEC_PATH ==="

  WRITER_PROMPT=$(sed -e "s|{{PRD_PATH}}|$PRD_PATH|g" -e "s|{{SPEC_PATH}}|$SPEC_PATH|g" .harness/prompts/writer.md)
  if [[ -n "$FEEDBACK" ]]; then
    WRITER_PROMPT="$WRITER_PROMPT"$'\n\n'"FIX THESE ERRORS FROM PREVIOUS ATTEMPT:"$'\n'"$FEEDBACK"
  fi

  run_agent "$WRITER_PROMPT" "writer"
  if [[ "$AGENT_CMD" == "print" ]]; then
    echo "Interactive mode: run the rendered writer prompt above, then re-run Gate 1:"
    echo "  python3 .harness/validate_spec.py \"$SPEC_PATH\" \"$PRD_PATH\" \"$INDEX_PATH\""
    exit 0
  fi

  # Gate 1: Deterministic Linter
  echo "=== [Gate 1] Running validate_spec.py ==="
  if ! LINT_OUT=$(python3 .harness/validate_spec.py "$SPEC_PATH" "$PRD_PATH" "$INDEX_PATH" 2>&1); then
    echo "$LINT_OUT"
    FEEDBACK="$LINT_OUT"
    continue
  fi

  # Gate 2: Fresh Agent session for Adversarial Critic
  echo "=== [Gate 2] Running Adversarial Critic ==="
  CRITIC_PROMPT=$(sed -e "s|{{PRD_PATH}}|$PRD_PATH|g" -e "s|{{SPEC_PATH}}|$SPEC_PATH|g" .harness/prompts/critic.md)
  CRITIC_OUT=$(run_agent "$CRITIC_PROMPT" "critic")
  echo "$CRITIC_OUT"

  if echo "$CRITIC_OUT" | grep -q "STATUS: APPROVED"; then
    echo "=== [Promotion] Marking SPEC Ready for Dev and Feature Ledger Active ==="
    if ! python3 .harness/promote_spec.py "$SPEC_PATH" "$INDEX_PATH"; then
      exit 1
    fi
    if ! LINT_OUT=$(python3 .harness/validate_spec.py "$SPEC_PATH" "$PRD_PATH" "$INDEX_PATH" 2>&1); then
      echo "$LINT_OUT" >&2
      exit 1
    fi
    echo "SUCCESS: $SPEC_PATH passed deterministic validation and critic review."
    exit 0
  else
    FEEDBACK="$CRITIC_OUT"
  fi
done

echo "FAILED: Could not produce a valid SPEC after $MAX_RETRIES attempts." >&2
exit 1
