#!/usr/bin/env python3
"""GH-1714 build patch, part 3 (final review round 2): the capture is written owner-only. The staging folder is
created with mode 0700 and each file with 0600, before anything is written, and the one-rename publish is kept.
Then every router line citation in the skill is shifted."""
import difflib, re, sys
ROUTER, SKILL = sys.argv[1], sys.argv[2]
old_router = open(ROUTER).read()
s = old_router
def rep(text, a, b):
    assert text.count(a) == 1, f"anchor not found exactly once: {a[:70]!r} ({text.count(a)})"
    return text.replace(a, b)
s = rep(s,
    "lies inside it. The capture is published in one rename, so a folder that appears after the preflight is kept,\n"
    "not overwritten. Replay a scoped run with --lookups-json when lookups.json holds entries: each logged row is\n",
    "lies inside it. The capture is owner-only and is published in one rename, so a folder that appears after the\n"
    "preflight is kept, not overwritten. Replay a scoped run with --lookups-json when lookups.json holds entries:\n")
s = rep(s,
    "handed back at the step that asked for it, and a log that is out of step or has unused entries is refused.\n"
    "The command is in replay.json.\n",
    "each logged row is handed back at the step that asked for it, and a log that is out of step or has unused\n"
    "entries is refused. The command is in replay.json.\n")
s = rep(s,
    '        partial.mkdir(parents=True)   # exclusive: fails if a stale partial folder is there\n'
    "        for name, obj in save.items():\n"
    '            with open(partial / name, "x") as handle:\n',
    "        capture.parent.mkdir(parents=True, exist_ok=True)\n"
    "        try:\n"
    "            os.mkdir(partial, 0o700)   # exclusive, and owner-only: the capture holds issue and PR bodies\n"
    "        except OSError:\n"
    '            sys.exit(f"build_queue: {partial} is in the way; remove it and retry")\n'
    "        for name, obj in save.items():\n"
    "            fd = os.open(partial / name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)\n"
    "            with os.fdopen(fd, \"w\") as handle:\n")
open(ROUTER, "w").write(s)
a, b = old_router.splitlines(), s.splitlines()
line_of = {}
for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
    for k in range(i2 - i1):
        line_of[i1 + k + 1] = j1 + (k if k < j2 - j1 else 0) + 1
k = open(SKILL).read()
k = rep(k,
    "   carries the command); it is local evidence, cited by hash, and holds issue and PR bodies and comments, so it\n"
    "   is not committed unreviewed. `--out` overwrites\n",
    "   carries the command); it is local evidence, cited by hash, and holds issue and PR bodies and comments, so it is\n"
    "   written owner-only and is not committed unreviewed. `--out` overwrites\n")
cites = re.compile(r"(BQ:\s*|build_queue\.py:)(\d+(?:-\d+)?(?:,\s*\d+(?:-\d+)?)*)")
def shift(m):
    parts = re.split(r"(,\s*)", m.group(2))
    out = []
    for p in parts:
        if re.fullmatch(r"\s*\d+(-\d+)?\s*", p):
            x, _, y = p.strip().partition("-")
            nx = line_of.get(int(x), int(x)); ny = line_of.get(int(y), int(y)) if y else ""
            out.append(f"{nx}-{ny}" if y else f"{nx}")
        else:
            out.append(p)
    return m.group(1) + "".join(out)
n = len(cites.findall(k))
open(SKILL, "w").write(cites.sub(shift, k))
print(f"router: {len(a)} -> {len(b)} lines; skill citations shifted: {n}")
