# 1 · Read a shell command

[Path](README.md) · Next [Git](02-git.md)

A **terminal** displays a session. The **shell** parses your command, expands variables and starts processes. Bash, zsh and sh can interpret the same text differently. A **script** saves commands for another run. A command such as `cd` must change the current shell's directory, so it is a shell builtin.

Start in [lab](lab/). The examples read synthetic files.

```sh
pwd
ls -la
command -v awk
head -n 3 events.log
wc -l < events.log
grep -n 'ERROR' events.log
```

In `grep -n 'ERROR' events.log`, grep is the program, -n requests line numbers, ERROR is the pattern and the last argument names the file. Expect matches on lines 2, 3 and 6. A grep status of 1 means no matches. A higher status signals an error.

## Paths, permissions and processes

| Shell expression | Meaning | Common mistake |
|---|---|---|
| `.`, `..`, `~` | Current directory, parent, home | Assuming the agent starts in the script directory |
| `ls -ld .` | Inspect directory permissions | Directory execute permission controls traversal |
| `chmod u+x tool.sh` | Allow the owner to execute a trusted script | Granting everyone write access |
| `./tool.sh` | Run using the shebang | Expecting the current directory on PATH |
| `sh tool.sh` | Force the sh interpreter | Passing Bash arrays to sh |
| `. ./settings.sh` | Execute a trusted file in this shell | Treating untrusted configuration as executable code |
| `ps -p "$$"` | Inspect the shell process | Assuming SHELL identifies the running interpreter |
| `df -h .` and `du -sh .` | Filesystem capacity and directory size | Confusing agent storage with remote Nexus capacity |
| `find . -type f -name '*.json'` | Search recursively | Leaving the wildcard unquoted so the shell expands it early |

## Streams and redirection

```mermaid
flowchart TD
    A[events.log] -->|stdin| B[awk]
    B -->|stdout| C[sort]
    C --> D[uniq -c]
    B -->|stderr| E[Diagnostic log]
    C -->|stderr| E
```

File descriptors 0, 1 and 2 are standard input, output and error. A pipe carries stdout. The operator `>` replaces a file, `>>` appends, and `2>` captures diagnostics. Redirections run left to right. In `cmd >run.log 2>&1`, both streams go to the file. Reversing the redirections leaves stderr pointing at the original stdout.

```sh
awk '$3 == "ERROR" {print $2}' events.log | sort | uniq -c
awk '$3 == "ERROR" {print $4}' events.log | sort -u
sed -n '2,4p' events.log
cut -d ' ' -f 2 events.log | sort | uniq -c
```

**Read the result.** The worker logged two errors for job-01, which later succeeded. The store logged one for job-02. This file cannot prove the final state of job-02. The first pipeline counts events per service. The second lists distinct affected jobs. Sorting matters because uniq only groups adjacent lines. The cut example assumes one space per separator. awk's default field splitting handles variable whitespace.

## Write your first portable loop

```sh
file=events.log
while read -r at service status job; do
  case "$status" in
    ERROR) printf '%s %s %s\n' "$at" "$service" "$job" ;;
    OK)    continue ;;
    *)     printf 'Unknown status at %s\n' "$at" >&2; exit 2 ;;
  esac
done < "$file"
```

Assignment has no spaces around the equals sign. Single quotes preserve literal text. Double quotes expand variables while keeping each value together. The loop receives input from a file so changes to variables survive the loop. A piped loop may run in a subshell.

**Exercise:** Open [report.sh](lab/report.sh). Explain why the associative array uses job IDs as keys and why an empty file returns 2. Try `sh report.sh /dev/null` and immediately inspect `echo "$?"`. An empty input must not become a green zero-error report.
