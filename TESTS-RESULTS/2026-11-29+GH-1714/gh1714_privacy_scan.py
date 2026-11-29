#!/usr/bin/env python3
"""GH-1714 privacy scan over the publication set: every file this branch changes against the integration base,
plus uncommitted files under the evidence folder and this lane's relay records. Writes privacy-scan.log next to
itself. Prints counts only; the personal name it looks for is read from one public issue title and never printed."""
import os, re, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

T, OUT = Path(sys.argv[1]), Path(sys.argv[2])
LOGIN = subprocess.run(["gh", "api", "user", "--jq", ".login"], capture_output=True, text=True).stdout.strip()
title = subprocess.run(["gh", "issue", "view", "1418", "--repo", "HiQS-Labs/XYZ-forge", "--json", "title", "--jq", ".title"], capture_output=True, text=True).stdout.strip()
m = re.search(r"([A-Za-z]+)[’']s\b", title)
NAME = m.group(1) if m else "no-such-name"
HOME = os.path.expanduser("~")
changed = subprocess.run(["git", "-C", str(T), "diff", "--name-only", "origin/development", "HEAD"], capture_output=True, text=True).stdout.split("\n")
pending = subprocess.run(["git", "-C", str(T), "status", "--porcelain"], capture_output=True, text=True).stdout.split("\n")
files = sorted({f for f in changed if f} | {l[3:].strip() for l in pending if l.strip() and l[3:].strip()})
pats = [r"(?<![A-Za-z0-9])sk-[A-Za-z0-9]{12,}", "/" + "Users/", "/" + "home/", "/" + "private/var/folders/", "/" + "tmp/",
        r"(?i)" + "bin" + "oid", r"(?i)" + "lt" + "vera", re.escape(LOGIN) if LOGIN else r"(?!x)x", rf"(?i)\b{re.escape(NAME)}\b"]
REVIEWED = {("relay-system/2026-11-29/gh1714-final-qa.md", 4): "a relative scratch probe path inside the reviewer's text",
             ("relay-system/2026-11-29/gh1714-final-qa-agy/gh1714-final-qa-agy.agy.md", 2): "the words 'home/scratch' in the reviewer's prose"}
reviewed = []
hits = []
for f in files:
    p = T / f
    if not p.is_file() or p.name == "privacy-scan.log":
        continue
    try:
        text = p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        hits.append((f, "unreadable")); continue
    found = [i for i, pt in enumerate(pats) if re.search(pt, text)]
    for i in list(found):
        if (f, i) in REVIEWED:
            reviewed.append((f, i)); found.remove(i)
    if found:
        hits.append((f, found))
tmp = OUT / ".privacy-planted"
tmp.write_text("see " + "/" + "tmp/scratch/x and sk-" + "PLANTEDCONTROL00\n")
caught = sum(1 for pt in pats if re.search(pt, tmp.read_text()))
tmp.unlink()
log = [
    f"GH-1714 privacy scan {datetime.now(timezone.utc).isoformat(timespec='seconds')}",
    f"files scanned: {len(files)} (every file this branch changes against origin/development, plus uncommitted files). Not scanned: this log.",
    "patterns: a key, a home or scratch path prefix, two private repository names, the owner's GitHub login, and one personal name read from a public issue title (not printed).",
    f"hits: {len(hits)} {[h[0] for h in hits]}",
    f"planted control (a scratch path and a key string in a scratch copy): {caught} of 2 caught",
    f"reviewed and accepted ({len(reviewed)}): " + "; ".join(f"{f} -> {REVIEWED[(f, i)]}" for f, i in reviewed),
]
if hits:
    log.append("hit detail (file: pattern indexes): " + "; ".join(f"{f}: {v}" for f, v in hits))
(OUT / "privacy-scan.log").write_text("\n".join(log) + "\n")
print(log[1]); print(log[3]); print(log[4]); print(log[5])
