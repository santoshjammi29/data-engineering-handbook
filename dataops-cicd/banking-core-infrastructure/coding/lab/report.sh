#!/bin/sh
# POSIX shell. Reject malformed rows rather than silently undercounting.
set -eu
file=${1:?Usage: sh report.sh events.log}
[ -r "$file" ] || { printf 'Cannot read %s\n' "$file" >&2; exit 2; }
awk '
  NF != 4 || ($3 != "OK" && $3 != "ERROR") { invalid++; next }
  $3 == "ERROR" { errors++; jobs[$4]=1 }
  END {
    if (invalid || !NR) { print "Invalid or empty log"; exit 2 }
    for (id in jobs) unique++
    printf "errors=%d affected_jobs=%d\n", errors, unique
  }
' < "$file"
