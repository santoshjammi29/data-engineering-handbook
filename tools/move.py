#!/usr/bin/env python3
"""git-mv directories and rewrite every relative markdown link (incoming and outgoing).
Usage: tools/move.py OLD=NEW [OLD=NEW ...]   (paths relative to repo root)
"""
from __future__ import annotations
import os
import re
import subprocess
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"(\]\()([^)\s#]*)(#[^)\s]*)?(\))")
GH = re.compile(r"(github\.com/santoshjammi29/data-engineering-handbook/(?:tree|blob)/main/)([^)\s\"'#]+)")

def _rewrite(m, f, newf, mp):
    tgt = m.group(2)
    if not tgt or re.match(r"^[a-z]+:|^//", tgt):
        return m.group(0)
    d = os.path.normpath(os.path.join(os.path.dirname(f), tgt)) if not tgt.startswith("/") else tgt.lstrip("/")
    if d.startswith(".."):
        return m.group(0)
    nd = mp(d)
    if nd == d and newf == f:
        return m.group(0)
    rel = os.path.relpath(nd, os.path.dirname(newf) or ".")
    if tgt.endswith("/") and not rel.endswith("/"):
        rel += "/"
    return m.group(1) + rel + (m.group(3) or "") + m.group(4)


def main(pairs):
    moves = [(o.rstrip("/"), n.rstrip("/")) for o, n in (p.split("=") for p in pairs)]
    def mp(rel: str) -> str:
        for o, n in moves:
            if rel == o or rel.startswith(o + "/"):
                return n + rel[len(o):]
        return rel
    files = subprocess.check_output(["git", "ls-files"], cwd=ROOT, text=True).splitlines()
    edits = {}
    for f in files:
        if not f.endswith(".md"):
            continue
        p = ROOT / f
        t = p.read_text("utf-8")
        newf = mp(f)
        t2 = LINK.sub(lambda m, f=f, newf=newf: _rewrite(m, f, newf, mp), t)
        t2 = GH.sub(lambda m: m.group(1) + mp(m.group(2).rstrip("/")), t2)
        if t2 != t:
            edits[f] = t2
    for f, t in edits.items():
        (ROOT / f).write_text(t, "utf-8")
    for o, n in moves:
        (ROOT / n).parent.mkdir(parents=True, exist_ok=True)
        subprocess.check_call(["git", "mv", o, n], cwd=ROOT)
    print(f"moved {len(moves)} dirs, rewrote {len(edits)} files")

if __name__ == "__main__":
    main(sys.argv[1:])
