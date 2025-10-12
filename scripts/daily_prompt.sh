#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PROMPT_DIR="$ROOT_DIR/docs/prompts"
COPY=false
usage() {
  cat <<'EOF'
Usage: daily_prompt.sh [start|end] [--copy]

start  Print the Daily Start prompt (Prompt A)
end    Print the Daily End prompt (Prompt B)
--copy Copy the prompt to clipboard (macOS pbcopy)
EOF
}

if [[ $# -lt 1 || $# -gt 2 ]]; then
  usage
  exit 1
fi

if [[ $# -eq 2 ]]; then
  case "$2" in
    --copy|-c|copy)
      COPY=true
      ;;
    *)
      echo "Unknown option: $2" >&2
      usage
      exit 1
      ;;
  esac
fi

case "$1" in
  start|s)
    FILE="$PROMPT_DIR/daily_start.md"
    ;;
  end|e)
    FILE="$PROMPT_DIR/daily_end.md"
    ;;
  -h|--help|help)
    usage
    exit 0
    ;;
  *)
    echo "Unknown option: $1" >&2
    usage
    exit 1
    ;;
esac

if [[ "${COPY}" == "true" ]]; then
  pbcopy < "$FILE"
else
  cat "$FILE"
fi
