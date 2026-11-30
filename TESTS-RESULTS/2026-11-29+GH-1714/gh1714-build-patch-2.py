#!/usr/bin/env python3
"""GH-1714 build patch, part 2 (final review round 1): the replay matches the recorded step as well as the number and
refuses unused log entries; the capture is published in one rename so a folder that appears after preflight is not
overwritten; the docstring synopsis is corrected. Then every router line citation in the skill is shifted."""
import difflib, re, sys

ROUTER, SKILL = sys.argv[1], sys.argv[2]
old_router = open(ROUTER).read()
s = old_router

def rep(text, a, b):
    assert text.count(a) == 1, f"anchor not found exactly once: {a[:70]!r} ({text.count(a)})"
    return text.replace(a, b)

s = rep(s, "import json\nimport re\nimport shlex\nimport subprocess\n", "import json\nimport os\nimport re\nimport shlex\nimport shutil\nimport subprocess\n")
s = rep(s, "          3 its closing keywords name a parked issue (issue rules 1-2) -> Needs-operator\n",
           "          3 its closing keywords name a parked issue (issue rules 1-4) -> Needs-operator\n")
s = rep(s,
    "A --daily-goals replay also needs --daily-goals-json. --save-inputs DIR writes a live run's inputs after the\n"
    "last fetch: pr_minder.json, pr_meta.json and issues.json as fetched, replay.json, and, when a daily-goals\n"
    "issue scoped the run, daily_goals.json and lookups.json, an ordered log of every extra issue lookup. It is\n"
    "refused with a replay flag, on a non-empty DIR, and when --out is DIR or lies inside it. Replay a scoped\n"
    "run with --lookups-json, which hands each logged row back at the step that asked for it. The command is in\n"
    "replay.json.\n",
    "A --daily-goals replay needs --daily-goals-json unless the goals issue is in issues.json. --save-inputs DIR\n"
    "writes a live run's inputs after the last fetch: pr_minder.json, pr_meta.json and issues.json as fetched,\n"
    "replay.json, and, when a daily-goals issue scoped the run, daily_goals.json and lookups.json, an ordered log\n"
    "of every extra issue lookup. It is refused with a replay flag, on a non-empty DIR, and when --out is DIR or\n"
    "lies inside it. The capture is published in one rename, so a folder that appears after the preflight is kept,\n"
    "not overwritten. Replay a scoped run with --lookups-json when lookups.json holds entries: each logged row is\n"
    "handed back at the step that asked for it, and a log that is out of step or has unused entries is refused.\n"
    "The command is in replay.json.\n")
s = rep(s,
    "        if capture.exists() and (not capture.is_dir() or any(capture.iterdir())):\n"
    '            sys.exit(f"build_queue: --save-inputs {capture} is not a new or empty folder")\n',
    "        if capture.exists() and (not capture.is_dir() or any(capture.iterdir())):\n"
    '            sys.exit(f"build_queue: --save-inputs {capture} is not a new or empty folder")\n'
    "        partial = capture.with_name(capture.name + \".partial\")\n"
    "        if partial.exists():\n"
    '            sys.exit(f"build_queue: {partial} is in the way; remove it and retry")\n')
s = rep(s,
    '            if not lookups or lookups[0].get("number") != num:\n',
    '            head = lookups[0] if lookups else None\n'
    '            if not head or head.get("step") != step or head.get("number") != num:\n')
s = rep(s,
    "        capture.mkdir(parents=True, exist_ok=True)\n"
    "        for name, obj in save.items():\n"
    '            (capture / name).write_text(json.dumps(obj, indent=1, sort_keys=True) + "\\n")\n',
    "        partial.mkdir(parents=True)   # exclusive: fails if a stale partial folder is there\n"
    "        for name, obj in save.items():\n"
    '            with open(partial / name, "x") as handle:\n'
    '                handle.write(json.dumps(obj, indent=1, sort_keys=True) + "\\n")\n'
    "        try:\n"
    "            os.rename(partial, capture)   # one publish; a folder that appeared since the preflight is not overwritten\n"
    "        except OSError:\n"
    "            shutil.rmtree(partial, ignore_errors=True)\n"
    '            sys.exit(f"build_queue: --save-inputs {capture} was taken after the preflight; the first capture is kept")\n')
s = rep(s,
    "    text = render(args, prb, issb, pr_needs + issue_needs, skipped, folded_map)\n",
    "    if lookups:\n"
    '        sys.exit(f"build_queue: the lookup log has {len(lookups)} unused entries (--lookups-json)")\n'
    "    text = render(args, prb, issb, pr_needs + issue_needs, skipped, folded_map)\n")
open(ROUTER, "w").write(s)

a, b = old_router.splitlines(), s.splitlines()
line_of = {}
for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
    for k in range(i2 - i1):
        line_of[i1 + k + 1] = j1 + (k if k < j2 - j1 else 0) + 1
k = open(SKILL).read()
# the two citation boundaries the review named, in the skill's own punctuation (en dash or hyphen)
k2 = re.sub(r"(BQ:398[–-]411)", lambda m: m.group(1) + ", 419-428", k, count=1)
assert k2 != k, "daily-goals citation BQ:398-411 not found"
k = re.sub(r"(BQ:98[–-]100)(?!\d)", lambda m: m.group(1)[:-3] + "104", k2, count=1)
cites = re.compile(r"(BQ:\s*|build_queue\.py:)(\d+(?:-\d+)?(?:,\s*\d+(?:-\d+)?)*)")
def shift(m):
    parts = re.split(r"(,\s*)", m.group(2))
    out = []
    for p in parts:
        if re.fullmatch(r"\s*\d+(-\d+)?\s*", p):
            x, _, y = p.strip().partition("-")
            nx = line_of.get(int(x), int(x))
            ny = line_of.get(int(y), int(y)) if y else ""
            out.append(f"{nx}-{ny}" if y else f"{nx}")
        else:
            out.append(p)
    return m.group(1) + "".join(out)
n = len(cites.findall(k))
open(SKILL, "w").write(cites.sub(shift, k))
print(f"router: {len(a)} -> {len(b)} lines; skill citations shifted: {n}")
