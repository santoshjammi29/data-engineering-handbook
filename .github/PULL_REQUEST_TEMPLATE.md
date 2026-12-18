## Description

<!-- Provide a concise summary of the change, motivation, and affected track(s). -->

## Type of Change

- [ ] 🐛 Bug fix (content correction or script fix)
- [ ] ✨ New lab / notebook / architecture guide
- [ ] 📝 Documentation update
- [ ] ⚙️ Tooling / CI/CD enhancement

## Quality Checklist

- [ ] `ruff check --select E,F,W,B,UP --ignore E501 .` passes cleanly.
- [ ] `python3 scripts/check_invariants.py` passes.
- [ ] `python3 tools/audit.py` and `python3 tools/counts.py --check` pass.
- [ ] No secrets or sensitive credentials committed.
