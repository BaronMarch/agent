#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PROMPT_DIR="$ROOT_DIR/docs/prompts"

usage() {
  cat <<'EOF'
Usage: daily_prompt.sh [start|end]

start  Print the Daily Start prompt (Prompt A)
end    Print the Daily End prompt (Prompt B)
EOF
}

if [[ $# -ne 1 ]]; then
  usage
  exit 1
fi

case "$1" in
  start|s)
    cat "$PROMPT_DIR/daily_start.md"
    ;;
  end|e)
    cat "$PROMPT_DIR/daily_end.md"
    ;;
  -h|--help|help)
    usage
    ;;
  *)
    echo "Unknown option: $1" >&2
    usage
    exit 1
    ;;
esac
