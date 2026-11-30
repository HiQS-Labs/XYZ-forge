#!/usr/bin/env python3
"""GH-1714 build patch, part 4 (final review round 3): inherited macOS access-control entries are cleared on the
staging folder before the first capture file is written, and publication is refused when they cannot be cleared.
Then every router line citation in the skill is shifted."""
import difflib, re, sys
ROUTER, SKILL = sys.argv[1], sys.argv[2]
old_router = open(ROUTER).read()
s = old_router
def rep(text, a, b):
    assert text.count(a) == 1, f"anchor not found exactly once: {a[:70]!r} ({text.count(a)})"
    return text.replace(a, b)
s = rep(s, "def _gh_view_issue(num: int, root: Path):\n",
    'def _clear_inherited_acl(folder: Path) -> bool:\n'
    '    """macOS only: drop access-control entries a folder inherited, so the mode bits alone decide who can\n'
    '    read. Files created afterwards inherit none. True when nothing inherited remains."""\n'
    '    if sys.platform != "darwin":\n'
    '        return True\n'
    '    return subprocess.run(["/bin/chmod", "-N", str(folder)], capture_output=True).returncode == 0\n'
    "\n\n"
    "def _gh_view_issue(num: int, root: Path):\n")
s = rep(s,
    "            os.mkdir(partial, 0o700)   # exclusive, and owner-only: the capture holds issue and PR bodies\n"
    "        except OSError:\n"
    '            sys.exit(f"build_queue: {partial} is in the way; remove it and retry")\n',
    "            os.mkdir(partial, 0o700)   # exclusive, and owner-only: the capture holds issue and PR bodies\n"
    "        except OSError:\n"
    '            sys.exit(f"build_queue: {partial} is in the way; remove it and retry")\n'
    "        if not _clear_inherited_acl(partial):\n"
    '            shutil.rmtree(partial, ignore_errors=True)\n'
    '            sys.exit(f"build_queue: inherited access entries on {partial} could not be cleared; the capture is not written")\n')
s = rep(s,
    "lies inside it. The capture is owner-only and is published in one rename, so a folder that appears after the\n"
    "preflight is kept, not overwritten. Replay a scoped run with --lookups-json when lookups.json holds entries:\n",
    "lies inside it. The capture is owner-only (0700 and 0600, inherited access entries cleared on macOS) and is\n"
    "published in one rename, so a folder that appears after the preflight is kept, not overwritten. Replay a scoped\n"
    "run with --lookups-json when lookups.json holds entries:\n")
s = rep(s,
    "each logged row is handed back at the step that asked for it, and a log that is out of step or has unused\n"
    "entries is refused. The command is in replay.json.\n",
    "each logged row is handed back at the step that asked for it, and a log that is out of step or has unused\n"
    "entries is refused. The command is in replay.json. Publication is refused when the access entries cannot be\n"
    "cleared.\n")
open(ROUTER, "w").write(s)
a, b = old_router.splitlines(), s.splitlines()
line_of = {}
for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
    for k in range(i2 - i1):
        line_of[i1 + k + 1] = j1 + (k if k < j2 - j1 else 0) + 1
k = open(SKILL).read()
k = rep(k, "   written owner-only and is not committed unreviewed. `--out` overwrites\n",
           "   written owner-only, inherited access entries cleared, and is not committed unreviewed. `--out` overwrites\n")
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
