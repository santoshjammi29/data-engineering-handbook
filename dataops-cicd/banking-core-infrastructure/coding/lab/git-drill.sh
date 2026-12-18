#!/usr/bin/env bash
# All writes go to a new, disposable directory. No network or user Git config.
set -euo pipefail
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_COMMON_DIR GIT_OBJECT_DIRECTORY GIT_ALTERNATE_OBJECT_DIRECTORIES
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
export GIT_AUTHOR_NAME=Student GIT_AUTHOR_EMAIL=student@example.invalid
export GIT_COMMITTER_NAME=$GIT_AUTHOR_NAME GIT_COMMITTER_EMAIL=$GIT_AUTHOR_EMAIL
root=$(mktemp -d "${TMPDIR:-/tmp}/statements.XXXXXXXX")
printf 'Practice directory: %s\n' "$root"
cd "$root"
git init -q --bare -b main origin.git
git init -q -b main dev
cd dev
git remote add origin ../origin.git
printf 'workers=2\n' > worker.conf
git add worker.conf
git commit -qm 'Baseline capacity'
git push -q -u origin main
git tag v1.0
git clone -q ../origin.git ../peer

# Compare two edits to the same line, as if two engineers worked concurrently.
git switch -qc feature/batch
printf 'workers=4\n' > worker.conf
git add worker.conf
git diff --cached
git commit -qm 'Scale for month end'
git -C ../peer switch -qc change/limit
printf 'workers=3\n' > ../peer/worker.conf
git -C ../peer commit -qam 'Set tested capacity limit'
git -C ../peer switch -q main
git -C ../peer merge -q --ff-only change/limit
git -C ../peer push -q origin main
git fetch -q origin
git rev-list --left-right --count HEAD...origin/main
if git merge --no-edit origin/main; then
  echo 'Expected conflict was absent' >&2
  exit 1
fi
test "$(git diff --name-only --diff-filter=U)" = worker.conf
git ls-files -u
# Keep the tested limit and add a separate batch setting.
printf 'workers=3\nbatch=10\n' > worker.conf
git add worker.conf
git diff --cached --check
git commit -qm 'Keep tested capacity and enable batches'
git push -q -u origin feature/batch
git switch -q main
git merge -q --ff-only origin/main
git merge -q --no-ff feature/batch -m 'Simulate approved merge'
git tag v1.1

# Simulate a regression followed by an unrelated change.
printf 'workers=0\nbatch=10\n' > worker.conf
git commit -qam 'Change worker count'
bad=$(git rev-parse HEAD)
echo 'Release notes' > notes.txt
git add notes.txt
git commit -qm 'Document release'
git bisect start HEAD v1.1
git bisect run grep -Eq '^workers=[1-9][0-9]*$' worker.conf
found=$(git rev-parse refs/bisect/bad)
git bisect reset
test "$found" = "$bad"
git revert --no-edit "$found"
grep -qx workers=3 worker.conf
test -f notes.txt
test -z "$(git status --porcelain)"
git log --graph --oneline --decorate --all
printf 'PASS: conflict resolved, regression identified, notes preserved.\n'
