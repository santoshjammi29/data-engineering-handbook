# 4 · Write Bash that behaves predictably in CI

[Path](README.md) · Previous [Git incidents](03-incidents.md) · Next [Other languages](05-languages.md)

Use Bash for coordinating processes. Keep complicated JSON validation in a language with structured types. Run snippets from [lab](lab/) using Bash.

## Inputs and expansion

| Expression | Meaning | Example use |
|---|---|---|
| `$0`, `$1`, `$#` | Script name, first argument, argument count | Validate a command line |
| `"$@"` | Preserve each argument separately | Forward paths with spaces |
| `"$*"` | Join arguments into one string | Display a description |
| `${1:-events.log}` | Default when unset or empty | Optional file argument |
| `${TARGET:?Set TARGET}` | Stop a script if absent or empty | Require an explicit environment |
| `$(command)` | Capture stdout without trailing newlines | Read a commit ID |
| `$((count + 1))` | Integer arithmetic | Increment a retry count |
| `$?` and `$!` | Last status and most recent background PID | Capture immediately |
| `export NAME=value` | Include a variable in child environments | Pass non-sensitive settings |

```bash
files=("events.log" "inventory.json")
for path in "${files[@]}"; do
  if [[ -r "$path" ]]; then
    printf '%s has %s lines\n' "$path" "$(wc -l < "$path")"
  else
    printf 'Unreadable input %s\n' "$path" >&2
  fi
done
```

Arrays and double brackets require Bash or another compatible shell. In portable sh use positional parameters and single brackets with quoted variables. Never construct a shell command by concatenating untrusted values into eval.

## Follow the exit status

```bash
set -o pipefail
if grep 'TIMEOUT' events.log | sort -u; then
  printf 'Matching rows listed\n'
else
  statuses=("${PIPESTATUS[@]}")
  printf 'grep=%s sort=%s\n' "${statuses[0]}" "${statuses[1]}"
fi
```

Expect grep=1 and sort=0. Without pipefail the pipeline adopts sort's success. With pipefail it returns the rightmost nonzero status. PIPESTATUS changes on the next command, so copy it first.

- **set -e** exits on many unhandled failures. Conditions, some command lists and pipelines have exceptions. Check important outcomes explicitly.
- **set -u** reports unbound variables. Supply defaults only where absence is acceptable.
- **set -x** prints expanded commands and can leak secrets. Keep it off around credentials.
- **return** exits a function. **exit** ends the script. Use stdout for data and stderr for diagnostics.

## A reusable wrapper

Read [verify.sh](lab/verify.sh) and run the following commands. The second invocation should return 1 because worker-2 is stale.

```bash
bash -n verify.sh
bash verify.sh events.log inventory.json
echo "$?"
```

The script resolves its own directory, validates arguments, creates a unique temporary file, registers cleanup and preserves the Python result. Quoting lets the same code work in a directory with spaces. The EXIT trap handles ordinary failures but cannot handle a hard kill.

## Parallel jobs and retry policy

```bash
sh report.sh events.log &
report_pid=$!
if wait "$report_pid"; then
  printf 'Report finished\n'
else
  printf 'Report failed\n' >&2
fi
```

Starting a background job does not prove it completed. Wait for each PID and collect failures. For a transient read failure use bounded retries, delay and a deadline. For invalid configuration or permission errors, stop and report the cause. Before retrying deployment or database writes, determine whether the first attempt already changed state.

**Exercise:** Replace the log path with a nonexistent file. Predict whether the inventory check runs. Compare the result with a valid log containing zero errors.
