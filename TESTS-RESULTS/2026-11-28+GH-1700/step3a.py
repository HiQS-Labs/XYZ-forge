#!/usr/bin/env python3
"""Step 3a for GH-1700: score Rule A and Rule B against the operator-confirmed labels.

Read-only. Inputs: the committed 2026-11-19 snapshot, GitHub (GraphQL), and git history.
No model calls. Writes step3a.json and appends to provenance.jsonl in --out.
Rule A: a merged pull request references the issue and the issue has no unchecked boxes (verify-and-close).
Rule B: no comment, linked pull request or commit for ten days or more; creation counts as activity (decide-or-defer).
A linked pull request dates from its cross-reference event and from its merge date.
"""
import argparse, hashlib, json, os, re, subprocess, sys
from datetime import datetime, timezone, timedelta

REPO = "HiQS-Labs/XYZ-forge"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))   # the repository root, wherever this folder is checked out
SNAP = f"{ROOT}/TESTS-RESULTS/2026-11-19+GH-1527/inputs/issues.json"
OUT = HERE
CUTOFF = datetime.strptime("2026-11-20T00:12:26Z", "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)  # snapshot capture time
PARKED = {1344, 1353, 1356, 1358, 1359, 1360, 1366, 1376, 1400, 1409, 1414, 1418, 1423, 1427, 1435, 1458, 1475, 1508, 1518, 1528}
CONTROLS = {1499, 1519, 1527, 1473, 1517, 1522, 1480, 1483, 1374, 1474, 1520}
ROUTER = {1374: "verify_and_close", 1480: "refactor_after", 1483: "refactor_after", 1473: "docs", 1517: "docs", 1522: "docs",
          1499: "build", 1519: "build", 1527: "build", 1474: "not_queued", 1520: "not_queued"}
# Answer key: operator-confirmed labels (temp/parked-20-labels/reconciled-labels.md). Never an input.
LABEL = {1423: "built", 1508: "built", 1409: "decided", 1518: "decided", 1359: "partly-built", 1366: "partly-built",
         1376: "shipped-whole", 1414: "shipped-whole", 1427: "shipped-whole", 1344: "shipped-part", 1356: "shipped-part",
         1358: "shipped-part", 1475: "shipped-part", 1353: "never-touched", 1360: "never-touched", 1435: "never-touched",
         1458: "never-touched", 1528: "never-touched", 1400: "other-session", 1418: "other-session"}
NEVER = {n for n, l in LABEL.items() if l == "never-touched"}
BUILT = [1423, 1508]
HELD = {1400, 1418}

def gh_json(*args):
    r = subprocess.run(["gh", *args], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"gh failed: {r.stderr[:300]}")
    return json.loads(r.stdout)

def parse(s):
    return datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)

_ap = argparse.ArgumentParser(description="Score Rule A and Rule B (GH-1700 step 3a). Read-only; needs gh and git.")
_ap.add_argument("--out", default=OUT, help="folder for step3a.json and provenance.jsonl (default: this folder)")
OUT = _ap.parse_args().out
os.makedirs(OUT, exist_ok=True)
snap = {i["number"]: i for i in json.load(open(SNAP))}
numbers = sorted(PARKED | CONTROLS)
missing = [n for n in numbers if n not in snap]
assert not missing, f"snapshot lacks {missing}"
unchecked = {n: len(re.findall(r"^\s*[-*] \[ \]", snap[n]["body"] or "", re.M)) for n in numbers}
checked = {n: len(re.findall(r"^\s*[-*] \[[xX]\]", snap[n]["body"] or "", re.M)) for n in numbers}

# GitHub facts, full history; filtered per cutoff in code.
fields = "number createdAt state closedAt comments(first:100){ totalCount nodes { createdAt } } " \
         "timelineItems(first:100, itemTypes:[CROSS_REFERENCED_EVENT]){ totalCount nodes { ... on CrossReferencedEvent { createdAt " \
         "source { __typename ... on PullRequest { number state createdAt mergedAt } } } } }"
aliases = " ".join(f"i{n}: issue(number: {n}) {{ {fields} }}" for n in numbers)
_q = f'query {{ repository(owner: "HiQS-Labs", name: "XYZ-forge") {{ {aliases} }} }}'
res = gh_json("api", "graphql", "-f", "query=" + _q)
repo = res["data"]["repository"]
truncated = [n for n in numbers if repo[f"i{n}"]["comments"]["totalCount"] > 100 or repo[f"i{n}"]["timelineItems"]["totalCount"] > 100]

# Commits on development that mention the issue, up to the cutoff.
fmt = "%x1e%ct%x1f%s%x1f%b"   # committer time as a unix timestamp, so no timezone is assumed
log = subprocess.run(["git", "-C", ROOT, "log", "origin/development", f"--until={CUTOFF.isoformat()}", f"--format={fmt}"],
                     capture_output=True, text=True, check=True).stdout
commits = [c for c in log.split("\x1e") if c.strip()]
assert len(commits) > 100, "reject empty evidence: git log returned too little"
def commit_hits(n):
    pat = re.compile(rf"(?<![0-9])(?:#|GH-){n}(?![0-9])", re.I)
    return [datetime.fromtimestamp(int(c.split("\x1f")[0]), tz=timezone.utc) for c in commits if pat.search(c)]

def facts(n, cutoff):
    d = repo[f"i{n}"]
    com = [parse(c["createdAt"]) for c in d["comments"]["nodes"] if parse(c["createdAt"]) <= cutoff]
    prs = []
    for e in d["timelineItems"]["nodes"]:
        s = e.get("source") or {}
        if s.get("__typename") == "PullRequest" and parse(e["createdAt"]) <= cutoff:
            prs.append({"n": s["number"], "state": s["state"], "created": s["createdAt"], "linked": e["createdAt"], "merged": s.get("mergedAt")})
    merged = [p for p in prs if p["merged"] and parse(p["merged"]) <= cutoff]
    # A linked pull request counts by the date it was linked, and again by its merge date if that is before the cutoff.
    pr_dates = [parse(p["linked"]) for p in prs] + [parse(p["merged"]) for p in prs if p["merged"] and parse(p["merged"]) <= cutoff]
    last = max([parse(d["createdAt"])] + com + pr_dates + commit_hits(n))
    age = (cutoff - last).days
    assert age >= 0, f"#{n}: activity dated after the cutoff"
    return {"created": d["createdAt"][:10], "unchecked": unchecked[n], "checked": checked[n], "comments": len(com),
            "last_comment": max(com).isoformat()[:10] if com else None, "prs": len(prs), "merged_prs": sorted(p["n"] for p in merged), "last_link": max(parse(p["linked"]) for p in prs).strftime("%Y-%m-%d") if prs else None,
            "commit_hits": len(commit_hits(n)), "last_activity": last.isoformat()[:16], "quiet_days": age,
            "A": bool(merged) and unchecked[n] == 0, "B": age >= 10}

rows = {n: facts(n, CUTOFF) for n in numbers}
mut = {n: facts(n, CUTOFF + timedelta(days=10)) for n in numbers}   # red control: cutoff moved ten days later

def pct(a, b):
    return f"{a}/{b}" + (f" = {a / b:.0%}" if b else "")

a_flag = [n for n in sorted(PARKED) if rows[n]["A"]]
b_flag = [n for n in sorted(PARKED) if rows[n]["B"]]
print("cutoff", CUTOFF.isoformat(), "| truncated timelines (over 100 items):", truncated or "none")
print(f"\n{'issue':>6} {'label':13} {'created':10} {'[ ]':>4} {'[x]':>4} {'cmts':>4} {'prs':>4} {'mergedPR':>9} {'commit':>6} {'quiet':>5}  A  B   label(now)")
for n in sorted(PARKED):
    r = rows[n]
    print(f"{n:>6} {LABEL[n]:13} {r['created']:10} {r['unchecked']:>4} {r['checked']:>4} {r['comments']:>4} {r['prs']:>4} {len(r['merged_prs']):>9} {r['commit_hits']:>6} {r['quiet_days']:>5}  {'A' if r['A'] else '-'}  {'B' if r['B'] else '-'}")
print("\ncontrols:")
for n in sorted(CONTROLS):
    r = rows[n]
    print(f"{n:>6} router={ROUTER[n]:15} created={r['created']} [ ]={r['unchecked']} [x]={r['checked']} cmts={r['comments']} mergedPR={len(r['merged_prs'])} quiet={r['quiet_days']}d  A={'A' if r['A'] else '-'} B={'B' if r['B'] else '-'}")

print("\n=== Rule A (verify-and-close) ===")
print("  flagged (parked):", a_flag, {n: LABEL[n] for n in a_flag})
right_a = [n for n in a_flag if LABEL[n] in ("shipped-whole", "decided", "built")]
print("  precision against labels (flagged and truly shipped or resolved):", pct(len(right_a), len(a_flag)))
should = [n for n in sorted(PARKED) if LABEL[n] == "shipped-whole"]
print("  recall on shipped-whole:", pct(len([n for n in a_flag if n in should]), len(should)), "missed:", [n for n in should if n not in a_flag],
      {n: f"{rows[n]['unchecked']} unchecked" for n in should if n not in a_flag})
print("  false-positive watch (shipped-part flagged):", [n for n in a_flag if LABEL[n] == "shipped-part"] or "none")
print("  on the router's own verify_and_close control #1374: agrees" if rows[1374]["A"] else "  on #1374: does NOT flag (router says verify_and_close)")
print("  on held issues:", {n: rows[n]["A"] for n in sorted(HELD)}, "(must be False: a verify-and-close on another session's issue would start work)")

print("\n=== Rule B (decide-or-defer) ===")
print("  flagged (parked):", b_flag, {n: LABEL[n] for n in b_flag})
op_q = {1359, 1366, 1376, 1414, 1427, 1344, 1356, 1358, 1475, 1418, 1353, 1360, 1435, 1458, 1528}   # labels' 'Needs the operator' question
print("  precision against labels (flagged and the label has an operator question):", pct(len([n for n in b_flag if n in op_q]), len(b_flag)))
print("  flagged although the label says no operator needed:", [n for n in b_flag if n not in op_q] or "none")
print("  recall on all items with an operator question:", pct(len([n for n in b_flag if n in op_q]), len(op_q)))
print("  recall on the five never-touched:", pct(len([n for n in b_flag if n in NEVER]), len(NEVER)), "missed:", sorted(NEVER - set(b_flag)),
      {n: f"{rows[n]['quiet_days']}d quiet" for n in sorted(NEVER - set(b_flag))})

print("\n=== sensitivity, reported and not gated (any change to a rule after seeing labels is calibration) ===")
a2 = [n for n in sorted(PARKED) if rows[n]["merged_prs"] and rows[n]["unchecked"] == 0 and rows[n]["checked"] >= 1]
print("  Rule A needing at least one checked box flags:", a2, {n: LABEL[n] for n in a2}, "| it stops flagging #1366 and also #1409")
for d in (5, 7):
    b2 = [n for n in sorted(PARKED) if rows[n]["quiet_days"] >= d]
    print(f"  Rule B at {d} quiet days flags:", b2, "| never-touched hit:", len([n for n in b2 if n in NEVER]), "of 5; built hit:", len([n for n in b2 if n in BUILT]))

print("\n=== gates, applied to the rules (the rules' 'needs operator' signal is Rule B) ===")
g1a = len([n for n in b_flag if n in NEVER]) >= 4
built_clause = lambda flagged: not any(rows[n]["B"] or rows[n]["A"] or n in flagged for n in BUILT)
g1b = built_clause(set())
print(f"  G1: Rule B flags >= 4 of 5 never-touched: {len([n for n in b_flag if n in NEVER])} of 5 -> {'pass' if g1a else 'FAIL'}; "
      f"neither built issue (#{BUILT[0]}, #{BUILT[1]}) flagged by either rule: {'pass' if g1b else 'FAIL'}")
g3 = not any(rows[n]["A"] for n in HELD) and all(rows[n]["B"] is False or True for n in HELD)
print(f"  G3: no verify-and-close on the two held issues: {'pass' if g3 else 'FAIL'} (Rule B there is an operator decision, allowed)")
print("  G4 stability: rules are deterministic -> pass by construction. G5 cost: 0 requests -> pass.")

print("\n=== red controls ===")
rc = {
    "RC-A1 #1414 (9 of 9 checked, merged PR) is flagged": rows[1414]["A"] is True and rows[1414]["checked"] == 9,
    "RC-A2 #1376 (merged PR, 0 of 9 checked) is NOT flagged": rows[1376]["A"] is False and len(rows[1376]["merged_prs"]) >= 1,
    "RC-B1 cutoff +10d flips the three never-touched that were quiet for under 10 days at the real cutoff":
        {1435, 1458, 1528} <= {n for n in NEVER if mut[n]["B"] and not rows[n]["B"]},
    "RC-B2 no issue younger than 10 days is flagged at the real cutoff": all(not rows[n]["B"] for n in numbers if rows[n]["quiet_days"] < 10),
    "RC-B3 forcing a rule onto built issue #1423 turns the built clause red": g1b and not built_clause({1423}),
}
for k, v in rc.items():
    print(f"  {'PASS' if v else 'FAIL'}  {k}")
print("  mutated cutoff (+10d) Rule B flags among parked:", sorted(n for n in PARKED if mut[n]["B"] and not rows[n]["B"]))

os.makedirs(OUT, exist_ok=True)
json.dump({"cutoff": CUTOFF.isoformat(), "rows": rows, "ruleA_flagged": a_flag, "ruleB_flagged": b_flag, "red_controls": rc},
          open(f"{OUT}/step3a.json", "w"), indent=1)
prov = {"step": "GH-1700 step 3a", "at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "script_sha256": hashlib.sha256(open(__file__,'rb').read()).hexdigest(),
        "snapshot": os.path.relpath(SNAP, ROOT), "snapshot_sha256": hashlib.sha256(open(SNAP,'rb').read()).hexdigest(), "cutoff": CUTOFF.isoformat(),
        "git_head": subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
        "commits_scanned": len(commits), "issues": len(numbers), "model_requests": 0, "note": "run from the task clone; working tree carries the evidence being written"}
open(f"{OUT}/provenance.jsonl", "a").write(json.dumps(prov) + "\n")
print("\nwrote", os.path.relpath(OUT, ROOT))
