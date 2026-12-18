#!/usr/bin/env python3
"""Read-only repo audit: broken relative links, duplicate files, committed junk."""
from __future__ import annotations
import hashlib
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)|!\[[^\]]*\]\(([^)\s]+)\)")
JUNK = re.compile(r"(^|/)(\.venv|__pycache__|\.pytest_cache|\.ruff_cache|\.DS_Store)(/|$)")

def tracked() -> list[Path]:
    out = subprocess.check_output(["git", "ls-files"], cwd=ROOT, text=True)
    return [ROOT / p for p in out.splitlines() if (ROOT / p).is_file()]

def broken_links(files):
    bad = []
    for f in files:
        if f.suffix != ".md":
            continue
        text = re.sub(r"`[^`\n]*`", "", re.sub(r"```.*?```", "", f.read_text("utf-8", "ignore"), flags=re.S))
        for m in LINK.finditer(text):
            t = (m.group(1) or m.group(2)).split("#")[0]
            if not t or re.match(r"^[a-z]+:", t) or t.startswith("//"):
                continue
            dest = (ROOT / t.lstrip("/")) if t.startswith("/") else (f.parent / unquote(t))
            if not dest.exists():
                bad.append(f"{f.relative_to(ROOT)} -> {t}")
    return bad

def duplicates(files):
    h = defaultdict(list)
    for f in files:
        if f.stat().st_size > 200:
            h[hashlib.sha256(f.read_bytes()).hexdigest()].append(f.relative_to(ROOT).as_posix())
    return [v for v in h.values() if len(v) > 1]

if __name__ == "__main__":
    fs = tracked()
    bl, dup = broken_links(fs), duplicates(fs)
    junk = [f for f in fs if JUNK.search(f.relative_to(ROOT).as_posix())]
    print(f"files={len(fs)} broken_links={len(bl)} duplicate_groups={len(dup)} junk={len(junk)}")
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    for b in bl[:limit]:
        print("BROKEN", b)
    for d in dup:
        print("DUP", len(d), d[0], "...")
    sys.exit(1 if bl or junk else 0)
