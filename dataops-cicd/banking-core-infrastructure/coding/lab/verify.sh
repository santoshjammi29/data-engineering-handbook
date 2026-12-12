#!/usr/bin/env bash
set -euo pipefail
if [[ $# -ne 2 ]]; then
  printf 'Usage: bash verify.sh LOG INVENTORY\n' >&2
  exit 2
fi
base=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
report=$(mktemp "${TMPDIR:-/tmp}/statement-report.XXXXXXXX")
trap 'rm -f -- "$report"' EXIT

summarize() {
  sh "$base/report.sh" "$1" > "$report"
  cat "$report"
}
summarize "$1"
if python3 "$base/check.py" "$2"; then
  printf 'Version inventory complete\n'
else
  status=$?
  printf 'Inventory check returned %s\n' "$status" >&2
  exit "$status"
fi
