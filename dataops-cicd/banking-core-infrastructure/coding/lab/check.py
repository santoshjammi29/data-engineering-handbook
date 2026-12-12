"""Validate a synthetic single-release inventory with only the standard library."""
import json
import sys
from pathlib import Path


def check(data):
    if not isinstance(data, dict):
        raise ValueError("expected object")
    target, names, rows = data["release"], data["expected"], data["observed"]
    if not isinstance(target, str) or not target.strip():
        raise ValueError("invalid target")
    if not isinstance(names, list) or not names or not isinstance(rows, list):
        raise ValueError("invalid inventory")
    if any(not isinstance(n, str) or not n.strip() for n in names):
        raise ValueError("invalid name")
    if len(names) != len(set(names)):
        raise ValueError("duplicate expected name")
    observed = {}
    for row in rows:
        name, version = row["name"], row["release"]
        if any(not isinstance(x, str) or not x.strip() for x in (name, version)):
            raise ValueError("invalid row")
        if name in observed:
            raise ValueError("duplicate observation")
        observed[name] = version
    return sorted(n for n in set(names) | set(observed)
                  if n not in names or observed.get(n) != target)


def main(filename):
    try:
        issues = check(json.loads(Path(filename).read_text(encoding="utf-8")))
    except (ValueError, TypeError, KeyError, OSError) as exc:
        print(f"Invalid input: {exc}", file=sys.stderr)
        return 2
    if issues:
        print("HOLD", *issues)
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 check.py inventory.json")
    sys.exit(main(sys.argv[1]))
