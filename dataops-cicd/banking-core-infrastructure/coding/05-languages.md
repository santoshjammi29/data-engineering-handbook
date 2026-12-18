# 5 · One operations problem in three languages

[Path](README.md) · Previous [Bash](04-bash.md) · Next [Platform delivery](06-platform.md)

Work inside [lab](lab/). The input is a four-field log and a synthetic JSON inventory. First count errors and distinct jobs. Then decide whether a release can progress.

## Translate familiar constructs

| Task | Bash | Python | PowerShell | JavaScript |
|---|---|---|---|---|
| Bind a value | `n=3` | `n = 3` | `$n = 3` | `let n = 3` |
| Compare numbers | `[[ $n -gt 2 ]]` | `n > 2` | `$n -gt 2` | `n > 2` |
| Compare strings | `[[ $a == "$b" ]]` | `a == b` | `$a -ceq $b` | `a === b` |
| List | `a=(one two)` | `["one", "two"]` | `@("one","two")` | `["one","two"]` |
| First item | `${a[0]}` | `a[0]` | `$a[0]` | `a[0]` |
| Failure handling | `if cmd` | try / except | try / catch | try / catch |
| Exit with failure | `exit 1` | `sys.exit(1)` | `exit 1` | `process.exitCode = 1` |

## Python · Validate the deployment inventory

```python
from pathlib import Path
import json

data = json.loads(Path("inventory.json").read_text(encoding="utf-8"))
for row in data["observed"]:
    if row["release"] != data["release"]:
        print(row["name"], "needs review")
```

This prints worker-2. Now remove the worker-2 row in a scratch copy. The loop goes silent because it only examines present rows. **Missing evidence can look like success.** The full [check.py](lab/check.py) compares the union of expected and observed names. It rejects duplicate names before a dictionary can silently overwrite an earlier observation.

```bash
python3 check.py inventory.json
echo "$?"
python3 -m unittest -v test_lab.py
```

Status 0 means the version labels match. Status 1 means a mismatch or missing/extra worker. Status 2 means invalid input. This is a teaching contract. For production compare trusted digests, inventory freshness and component evidence using the [digest exercise](../05-lab.md).

## PowerShell · Work with objects

```powershell
$inventory = Get-Content -LiteralPath ./inventory.json -Raw | ConvertFrom-Json
$inventory.observed |
    Where-Object { $_.release -cne $inventory.release } |
    Select-Object name, release
```

The pipeline passes objects. The variable $_ is the current object. Use -Raw for a complete JSON document and -LiteralPath when a filename might contain wildcard characters. Filtering above is exploratory and shares the missing-row limitation.

Run [report.ps1](lab/report.ps1) with `pwsh -NoProfile -File ./report.ps1 -LogPath ./events.log`. It converts text to custom objects, filters ERROR rows and counts unique job IDs. The array wrapper @() makes zero, one and many results predictable.

```powershell
python3 ./check.py ./inventory.json
$code = $LASTEXITCODE
if ($code -ne 0) {
    throw "Inventory verification failed with status $code"
}
```

PowerShell cmdlet errors and native executable statuses have different handling. Check the native status immediately. The example deliberately throws for the stale fixture.

## JavaScript · Read a file asynchronously

```javascript
import { readFile } from "node:fs/promises";
const raw = await readFile("inventory.json", "utf8");
const inventory = JSON.parse(raw);
const names = inventory.observed.map(row => row.name);
console.log(new Set(names).size);
```

Save as an ES module with the .mjs extension. Await pauses this module until the read settles. A Set removes duplicates. Compare its size with the original length to detect repeated names. Run [summarize.mjs](lab/summarize.mjs) using `node summarize.mjs events.log`. It should agree with the shell and PowerShell summaries.

## jq · Inspect the same JSON at the terminal

```bash
jq -r '.release as $target | .observed[] | select(.release != $target) | .name' inventory.json
```

The filter saves the top-level release before iterating through workers. Single quotes prevent Bash from expanding the jq variable. Use this for inspection. An empty selection alone is insufficient evidence of a complete rollout.
