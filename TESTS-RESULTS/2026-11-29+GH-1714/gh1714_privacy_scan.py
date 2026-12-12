#!/usr/bin/env python3
"""GH-1714 privacy scan over the publication set: every file this branch changes against the integration base,
plus uncommitted files. An accepted occurrence is removed only where it is exact, so anything else in the same
file still counts. A failed lookup or an unreadable file is reported as incomplete and exits non-zero.
Writes privacy-scan.log beside itself. Prints counts only; the personal name it looks for is read from one
public issue title and never printed."""
import os, re, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

T, OUT = Path(sys.argv[1]), Path(sys.argv[2])
problems, skipped, accepted, hits, scanned = [], [], [], [], 0
def sh(*cmd):
    return subprocess.run(list(cmd), capture_output=True, text=True)
def git(*a):
    r = sh("git", "-C", str(T), *a)
    if r.returncode != 0:          # an empty answer from a successful command is a clean tree, not a failure
        problems.append(f"git {' '.join(a)} failed or returned nothing (rc={r.returncode})")
    return r.stdout
r = sh("gh", "api", "user", "--jq", ".login")
LOGIN = r.stdout.strip()
if r.returncode != 0 or not LOGIN:
    problems.append("the owner login lookup failed; that pattern was not applied")
r = sh("gh", "issue", "view", "1418", "--repo", "HiQS-Labs/XYZ-forge", "--json", "title", "--jq", ".title")
m = re.search(r"([A-Za-z]+)[’']s\b", r.stdout.strip())
if r.returncode != 0 or not m:
    problems.append("the personal-name lookup failed; that pattern was not applied")
NAME = m.group(1) if m else "no-such-name"
status = [l for l in git("diff", "--name-status", "origin/development", "HEAD").splitlines() if l.strip()]
published = sorted({l.split("\t", 1)[1].strip() for l in status if not l.startswith("D")})
deleted = sorted({l.split("\t", 1)[1].strip() for l in status if l.startswith("D")})
pending = [l[3:].strip() for l in git("status", "--porcelain").splitlines() if l.strip() and not l[1:2] == "D"]   # " D" is deleted, so not published
expanded = []
for f in pending:   # an untracked folder is listed by name only; scan its files
    expanded += ([str(q.relative_to(T)) for q in sorted((T / f).rglob("*")) if q.is_file()] if (T / f).is_dir() else [f])
pending = expanded
deleted_pending = [l[3:].strip() for l in git("status", "--porcelain").splitlines() if l.strip() and l[1:2] == "D"]
deleted = sorted(set(deleted) | set(deleted_pending))
files = sorted(set(published) | set(pending))
ACCEPTED = {   # exact occurrences in the reviewers' own text, each removed before scanning that file
    "relay-system/2026-11-29/gh1714-final-qa.md": [".relay-scratch" + "/tmp" + "/"],
    "relay-system/2026-11-29/gh1714-final-qa-agy/gh1714-final-qa-agy.agy.md": ["home" + "/scratch"],
    "relay-system/2026-11-29/gh1714-final-qa-agy-r3/gh1714-final-qa-agy-r3.agy.md": [".relay-scratch" + "/tmp" + "/", "/" + "tmp" + "/secret-path"],   # the reviewer's own made-up example
}
pats = [r"(?<![A-Za-z0-9])sk-[A-Za-z0-9]{12,}", "/" + "Users/", "/" + "home/", "/" + "private/var/folders/", "/" + "tmp/",
        r"(?i)" + "bin" + "oid", r"(?i)" + "lt" + "vera", re.escape(LOGIN) if LOGIN else r"(?!x)x", rf"(?i)\b{re.escape(NAME)}\b"]
for f in files:
    p = T / f
    if f == "TESTS-RESULTS/2026-11-29+GH-1714/privacy-scan.log":   # this log itself, by its exact path
        continue
    if not p.is_file():
        skipped.append(f"{f} (not a readable file)"); continue
    try:
        text = p.read_text(encoding="utf-8", errors="strict")
    except (OSError, UnicodeDecodeError) as e:
        skipped.append(f"{f} ({type(e).__name__})"); continue
    scanned += 1
    for exact in ACCEPTED.get(f, []):
        n = text.count(exact)
        if n:
            text = text.replace(exact, "<accepted>"); accepted.append(f"{f}: {n} exact occurrence(s) of one accepted string")
    found = [i for i, pt in enumerate(pats) if re.search(pt, text)]
    if found:
        hits.append((f, found))
# planted controls, outside the publication set
tmp = OUT / ".privacy-planted"
tmp.write_text("see " + "/" + "tmp/scratch/x and sk-" + "PLANTEDCONTROL00\n")
caught = sum(1 for pt in pats if re.search(pt, tmp.read_text()))
tmp.unlink()
complete = not problems and not skipped
log = [
    f"GH-1714 privacy scan {datetime.now(timezone.utc).isoformat(timespec='seconds')}",
    f"result: {'COMPLETE' if complete else 'INCOMPLETE'}",
    f"files read: {scanned} of {len(files)} listed (every file this branch changes against origin/development, plus uncommitted files; this log is excluded by its exact path). Deleted by the branch, so not published: {len(deleted)}.",
    "patterns: a key, a home or scratch path prefix, two private repository names, the owner's GitHub login, and one personal name read from a public issue title (not printed).",
    f"hits: {len(hits)} {[h[0] for h in hits]}",
    f"accepted, exact occurrences removed before scanning ({len(accepted)}): " + ("; ".join(accepted) or "none"),
    f"planted control (a scratch path and a key string in a scratch copy): {caught} of 2 caught",
    f"lookups or reads that failed ({len(problems)}): " + ("; ".join(problems) or "none"),
    f"files that could not be scanned ({len(skipped)}): " + ("; ".join(skipped) or "none"),
]
if hits:
    log.append("hit detail (file: pattern indexes): " + "; ".join(f"{f}: {v}" for f, v in hits))
(OUT / "privacy-scan.log").write_text("\n".join(log) + "\n")
print("\n".join(log[1:5])); print("\n".join(log[6:9]))
sys.exit(0 if complete and not hits else 1)
