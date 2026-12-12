# Git and scripting for DevOps engineers

[Banking infrastructure](../README.md) · [Production scenarios](03-incidents.md) · [Lab files](lab/)

A statement worker stops processing jobs after a release. Can you identify the exact change, prepare a safe correction and prove that every replica updated? This path teaches the commands by following that incident from a laptop to a deployment pipeline.

| Order | Lesson | Skill check |
|---|---|---|
| 1 | [Terminal and POSIX shell](01-terminal.md) | Count retries without inflating the number of affected jobs |
| 2 | [Git from first commit to release](02-git.md) | Predict which changes will enter the next commit |
| 3 | [Git incident playbook](03-incidents.md) | Resolve a conflict, find a regression and preserve history |
| 4 | [Bash automation](04-bash.md) | Preserve arguments, handle failure and clean up temporary state |
| 5 | [Python, PowerShell and JavaScript](05-languages.md) | Parse structured input and report a failure to CI |
| 6 | [Azure pipeline and operations](06-platform.md) | Connect a change to Nexus, infrastructure and a running workload |
| 7 | [Interview exercises](07-practice.md) | Diagnose incidents before revealing the answers |

## Start with a working example

Run in a POSIX terminal from the handbook root. Use Git Bash or WSL on Windows. The labs use synthetic data. No cloud account or remote server is needed.

```bash
cd dataops-cicd/banking-core-infrastructure/coding/lab
sh report.sh events.log
bash git-drill.sh
python3 -m unittest -v test_lab.py
```

Use Git 2.30+, Bash 3.2+, awk and Python 3.9+. Node 18+ and PowerShell 7 are optional. The Git exercise prints an intentional conflict, then finishes with PASS. It leaves a temporary directory for inspection. The log summary should print **errors=3 affected_jobs=2**.

## Pick the right tool

| Need | First choice | Reason |
|---|---|---|
| Run a few portable host commands | POSIX sh | Works across many minimal Unix environments |
| Coordinate CLI tools on an agent | Bash | Arrays, conditional expressions and pipeline status |
| Validate nested API responses | Python | Explicit types, exceptions and tests |
| Automate Azure or Windows administration | PowerShell | Object pipelines and Az cmdlets |
| Integrate a Node build with release metadata | JavaScript | Reuse the project runtime and JSON handling |
| Query tabular telemetry | KQL or SQL | Aggregate near the data source |
| Declare resources or pipeline stages | Terraform, Bicep or YAML | Review desired state or workflow structure |

Read the first three lessons for a Git interview. For a hands-on session, run each example and explain its input, output, exit status and side effects.
