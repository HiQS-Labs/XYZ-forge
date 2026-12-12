#!/usr/bin/env python3
"""GH-1714 build patch (plan revision 4): --save-inputs with an ordered lookup log, the replay-only --lookups-json
flag, three Not-queued title shapes, and the Kickstart skill step. Applies exact-anchor replacements to the two
files given on the command line, then shifts every router line citation in the skill text by the inserted lines.
Refuses on any anchor that is not found exactly once."""
import difflib, re, sys

ROUTER, SKILL = sys.argv[1], sys.argv[2]
old_router = open(ROUTER).read()
s = old_router

def rep(text, a, b):
    assert text.count(a) == 1, f"anchor not found exactly once: {a[:70]!r} ({text.count(a)})"
    return text.replace(a, b)

EM = "\u2014"   # the em dash the record titles use
s = rep(s, "import re\nimport subprocess\n", "import re\nimport shlex\nimport subprocess\n")
s = rep(s,
    "          into unclassified)   12 Arc/Plan/Research/Spike/Umbrella/Radar/Daily goals title ->\n",
    "          into unclassified)   12 Arc/Plan/Research/Spike/Umbrella/Radar/Daily goals title, a Flywheel-arc\n"
    "          ledger, run or batch record, a Merge-sequence record or the fix-candidates list ->\n")
s = rep(s,
    "Replay: --prs-json/--pr-meta-json/--issues-json read saved inputs; with the same files, --as-of,\n"
    "--owner, --other-session, --needs-operator and --since-days, the output is byte-identical.\n"
    "Read-only: writes nothing but --out.\n",
    "Replay: --prs-json/--pr-meta-json/--issues-json read saved inputs; with the same files, --as-of,\n"
    "--owner, --repo-slug, --other-session, --needs-operator and --since-days, the output is byte-identical.\n"
    "A --daily-goals replay also needs --daily-goals-json. --save-inputs DIR writes a live run's inputs after the\n"
    "last fetch: pr_minder.json, pr_meta.json and issues.json as fetched, replay.json, and, when a daily-goals\n"
    "issue scoped the run, daily_goals.json and lookups.json, an ordered log of every extra issue lookup. It is\n"
    "refused with a replay flag, on a non-empty DIR, and when --out is DIR or lies inside it. Replay a scoped\n"
    "run with --lookups-json, which hands each logged row back at the step that asked for it. The command is in\n"
    "replay.json.\n"
    "Read-only on the repository and GitHub: writes nothing except --out and --save-inputs.\n")
s = rep(s,
    'OUT_OF_SCOPE = re.compile(r"^(?:arc:|plan:|architectural plan|research:|spike:|umbrella:|radar|daily goals)", re.I)\n',
    'OUT_OF_SCOPE = re.compile(\n'
    '    r"^(?:arc:|plan:|architectural plan|research:|spike:|umbrella:|radar|daily goals"\n'
    f'    r"|flywheel arc (?:daily ledger {EM} \\d{{4}}-\\d{{2}}-\\d{{2}} {EM} |{EM} (?:engineering batch {EM} |run [a-z] {EM} |day \\d+ {EM} run [a-z]: ))"\n'
    '    r"|merge sequence \\d{4}-\\d{2}-\\d{2}:\\s+#\\d+(?:,\\s+#\\d+)*$"\n'
    '    r"|high-value automation fix candidates$)", re.I)\n')
s = rep(s,
    '    ap.add_argument("--daily-goals-json", help="saved gh issue view <N> --json number,title,body,labels,state,comments output (offline replay)")\n',
    '    ap.add_argument("--daily-goals-json", help="saved gh issue view <N> --json number,title,body,labels,state,comments output (offline replay)")\n'
    '    ap.add_argument("--save-inputs", help="after a live run, write its inputs here: pr_minder.json, pr_meta.json, issues.json, replay.json, and daily_goals.json plus lookups.json when scoped")\n'
    '    ap.add_argument("--lookups-json", help="offline replay only: the lookups.json a --save-inputs run wrote, handed back at the step that asked for each")\n')
s = rep(s,
    "    offline_replay = bool(args.prs_json or args.pr_meta_json or args.issues_json or args.daily_goals_json)\n",
    "    offline_replay = bool(args.prs_json or args.pr_meta_json or args.issues_json or args.daily_goals_json)\n"
    "    if args.save_inputs:\n"
    "        if offline_replay:\n"
    '            sys.exit("build_queue: --save-inputs is for a live run; an offline replay already has saved inputs")\n'
    "        capture = Path(args.save_inputs).resolve()\n"
    "        if capture.exists() and (not capture.is_dir() or any(capture.iterdir())):\n"
    '            sys.exit(f"build_queue: --save-inputs {capture} is not a new or empty folder")\n'
    "        if args.out:\n"
    "            out_path = Path(args.out).resolve()\n"
    "            if out_path == capture or capture in out_path.parents:\n"
    '                sys.exit("build_queue: --out must not be the --save-inputs folder or lie inside it")\n'
    "    lookups: list[dict] = []\n"
    "    if args.lookups_json:\n"
    "        if not offline_replay:\n"
    '            sys.exit("build_queue: --lookups-json applies to an offline replay only")\n'
    "        lookups = json.loads(Path(args.lookups_json).read_text())\n"
    "    log: list[dict] = []  # --save-inputs: every extra issue lookup, in call order\n"
    "\n"
    "    def _view(num: int, step: str):\n"
    '        if args.lookups_json:\n'
    "            if not lookups or lookups[0].get(\"number\") != num:\n"
    '                sys.exit(f"build_queue: the lookup log is out of step at {step} #{num} (--lookups-json)")\n'
    '            return lookups.pop(0).get("row")\n'
    "        row = _gh_view_issue(num, root)\n"
    "        if args.save_inputs:\n"
    '            log.append({"step": step, "number": num, "row": row})\n'
    "        return row\n"
    "\n")
s = rep(s, "    if args.daily_goals is not None:\n        dg_num = args.daily_goals\n",
        "    dg_obj = None\n    if args.daily_goals is not None:\n        dg_num = args.daily_goals\n")
s = rep(s,
    "            elif offline_replay:\n"
    '                sys.exit(f"build_queue: referenced #{num} in daily-goals #{dg_num} is missing from offline replay inputs")\n',
    "            elif offline_replay and not args.lookups_json:\n"
    '                sys.exit(f"build_queue: referenced #{num} in daily-goals #{dg_num} is missing from offline replay inputs")\n')
s = rep(s, "                fetched = _gh_view_issue(num, root)\n", '                fetched = _view(num, "selection")\n')
s = rep(s,
    "                if offline_replay:\n"
    "                    uninspectable_targets.add(target)\n"
    "                else:\n"
    "                    fetched = _gh_view_issue(target, root)\n",
    "                if offline_replay and not args.lookups_json:\n"
    "                    uninspectable_targets.add(target)\n"
    "                else:\n"
    '                    fetched = _view(target, "safety")\n')
s = rep(s,
    "    text = render(args, prb, issb, pr_needs + issue_needs, skipped, folded_map)\n",
    "    if args.save_inputs:\n"
    '        cmd = ["python3", "skills/1-hourly/kickstart/scripts/build_queue.py", "--as-of", args.as_of,\n'
    '               "--since-days", str(args.since_days), "--owner", args.owner, "--repo-slug", slug,\n'
    '               "--other-session", args.other_session, "--needs-operator", args.needs_operator,\n'
    '               "--prs-json", str(capture / "pr_minder.json"), "--pr-meta-json", str(capture / "pr_meta.json"),\n'
    '               "--issues-json", str(capture / "issues.json")]\n'
    "        if dg_obj is not None:\n"
    '            cmd += ["--daily-goals", str(args.daily_goals), "--daily-goals-json", str(capture / "daily_goals.json")]\n'
    "        if log:\n"
    '            cmd += ["--lookups-json", str(capture / "lookups.json")]\n'
    '        save = {"pr_minder.json": rows, "pr_meta.json": meta_rows, "issues.json": issues,\n'
    '                "replay.json": {"as_of": args.as_of, "since_days": args.since_days, "owner": args.owner,\n'
    '                                "repo_slug": slug, "other_session": args.other_session,\n'
    '                                "needs_operator": args.needs_operator, "daily_goals": args.daily_goals,\n'
    '                                "replay_command": " ".join(shlex.quote(c) for c in cmd)}}\n'
    "        if dg_obj is not None:\n"
    '            save["daily_goals.json"] = dg_obj\n'
    '            save["lookups.json"] = log\n'
    "        capture.mkdir(parents=True, exist_ok=True)\n"
    "        for name, obj in save.items():\n"
    '            (capture / name).write_text(json.dumps(obj, indent=1, sort_keys=True) + "\\n")\n'
    "    text = render(args, prb, issb, pr_needs + issue_needs, skipped, folded_map)\n")
open(ROUTER, "w").write(s)

# Map every old router line to its new line, then shift the skill's citations.
a, b = old_router.splitlines(), s.splitlines()
line_of = {}
for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
    for k in range(i2 - i1):
        line_of[i1 + k + 1] = j1 + (k if k < j2 - j1 else 0) + 1
k = open(SKILL).read()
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
n_cites = len(cites.findall(k))
k = cites.sub(shift, k)
k = rep(k,
    "   `python3 skills/1-hourly/kickstart/scripts/build_queue.py --repo-root . --out <queue file>`\n"
    "   (pass `--other-session` and `--needs-operator` for the holds resolved in step 1). `--out` overwrites\n",
    "   `python3 skills/1-hourly/kickstart/scripts/build_queue.py --repo-root . --out <queue file> --save-inputs <capture folder>`\n"
    "   (pass `--other-session` and `--needs-operator` for the holds resolved in step 1). The capture folder is new or\n"
    "   empty, under `temp/` or outside the checkout, and holds the run's inputs for an offline replay (`replay.json`\n"
    "   carries the command); it is local evidence, cited by hash, and holds issue and PR bodies and comments, so it\n"
    "   is not committed unreviewed. `--out` overwrites\n")
k = rep(k,
    "   `python3 skills/1-hourly/kickstart/scripts/build_queue.py --repo-root . --daily-goals <N> --out <queue file> [--other-session ..] [--needs-operator ..]`\n",
    "   `python3 skills/1-hourly/kickstart/scripts/build_queue.py --repo-root . --daily-goals <N> --out <queue file> --save-inputs <capture folder> [--other-session ..] [--needs-operator ..]`\n"
    "   Pass `--save-inputs` when the queue is built for a new run; a resume reuses the record and builds nothing. The queue\n"
    "   file is a sibling of the capture folder, never inside it.\n")
k = rep(k,
    "   `Arc/Plan/Research/Spike/Umbrella/Radar/Daily goals` titles are `Not queued` (so `Plan: revise deploy.py` queues as a\n",
    "   `Arc/Plan/Research/Spike/Umbrella/Radar/Daily goals` titles, a `Flywheel arc` ledger, run or batch record, a\n"
    "   `Merge sequence <date>: #N, #N` record and the `High-value automation fix candidates` list are `Not queued`\n"
    "   (so `Plan: revise deploy.py` queues as a\n")
open(SKILL, "w").write(k)
print(f"router: {len(a)} -> {len(b)} lines; skill citations shifted: {n_cites}")
