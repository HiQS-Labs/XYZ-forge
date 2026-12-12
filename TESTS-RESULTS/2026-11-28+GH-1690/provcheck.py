#!/usr/bin/env python3
"""GH-1690 check: every tag in the BASE body (git show <pinned commit>:path, outside TESTS-RESULTS paths) appears in the
## Provenance table row of its section. usage: provcheck.py <pinned-base-commit> <candidate> [path]"""
import re, subprocess, sys
TAG = re.compile(r"(?:#|GH-)(\d{3,4})")
PATH = re.compile(r"TESTS-RESULTS/[^\s|`]*")
PATHF = sys.argv[3] if len(sys.argv) > 3 else "skills/2-daily/merge-cleanup/SKILL.md"
r = subprocess.run(["git", "show", f"{sys.argv[1]}:{PATHF}"], capture_output=True, text=True)
if r.returncode != 0 or len(r.stdout.split("\n")) < 700:
    print("FAIL cannot extract base", sys.argv[1]); sys.exit(1)
a = r.stdout.split("\n")
b = open(sys.argv[2], encoding="utf-8").read().split("\n")
cut = b.index("## Provenance")
table = {}
for s in b[cut:]:
    m = re.match(r"^\| (.*) \| ([^|]*) \|$", s)
    if m and m.group(1) not in ("Section", "---"):
        k = re.sub(r"\s*\((?:GH-|#)\d[^)]*\)", "", m.group(1).replace("\\|", "|"))
        table[k] = {int(n) for n in TAG.findall(m.group(2))}
need, cur, cur2, fence = {}, "(preamble)", "(preamble)", False
for s in a:
    if s.startswith("```"):
        fence = not fence
    h = re.match(r"^(#{2,6}) (.*)$", s)
    if h and not fence:
        cur = re.sub(r"\s*\((?:GH-|#)\d[^)]*\)", "", h.group(2)); cur = re.sub(r"\s+", " ", cur).strip()
        if len(h.group(1)) == 2:
            cur2 = cur
    for n in TAG.findall(PATH.sub("", s)) + [t for p in PATH.findall(s) for t in re.findall(r"GH-(\d{3,4})", p)]:
        need.setdefault(cur2 if fence else cur, set()).add(int(n))
        if not h and s.strip() == "":
            pass
        # a tag in a heading line belongs to that heading's own section (cur already updated)
missing = [(k, sorted(v - table.get(k, set()))) for k, v in need.items() if v - table.get(k, set())]
total = sum(len(v) for v in need.values())
print(f"sections_with_tags={len(need)} tag_section_pairs={total} missing={missing}")
sys.exit(1 if missing else 0)
