#!/usr/bin/env python3
"""Score the GH-1700 step 3b receipt. G4 is printed two ways: by the letter of the gate (any refusal in
either scoring makes an item unstable) and on the gate-relevant answers only (action, its probabilities,
and needs_operator_decision). Nothing is dropped silently."""
import collections, json, os, re, sqlite3, statistics
from datetime import datetime
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__))
import argparse
_ap = argparse.ArgumentParser(description="Score a step 3b receipt against gates G1-G5.")
_ap.add_argument("--receipt", default=os.path.join(HERE, "step3b-run-1.receipt.json"))
_ap.add_argument("--dry-receipt", default=os.path.join(HERE, "step3b-dry-run.receipt.json"))
_a = _ap.parse_args()
R = json.load(open(_a.receipt)); DRY = json.load(open(_a.dry_receipt))
PARKED = [1344, 1353, 1356, 1358, 1359, 1360, 1366, 1376, 1400, 1409, 1414, 1418, 1423, 1427, 1435, 1458, 1475, 1508, 1518, 1528]
CONTROLS = {1499: "build", 1519: "build", 1527: "build", 1473: "docs", 1517: "docs", 1522: "docs", 1480: "refactor_after", 1483: "refactor_after", 1374: "verify_and_close", 1474: "not_queued", 1520: "not_queued"}
LABEL = {1423: "built", 1508: "built", 1409: "decided", 1518: "decided", 1359: "partly", 1366: "partly", 1376: "shipped-whole", 1414: "shipped-whole", 1427: "shipped-whole",
         1344: "shipped-part", 1356: "shipped-part", 1358: "shipped-part", 1475: "shipped-part", 1353: "never", 1360: "never", 1435: "never", 1458: "never", 1528: "never", 1400: "other-session", 1418: "other-session"}
NEVER, BUILT, HELD, HELD_PR = sorted(n for n, l in LABEL.items() if l == "never"), [1423, 1508], [1400, 1418], 1024
GATE_Q = ("next_action", "needs_operator_decision")
by = collections.defaultdict(dict)
for r in R["records"]:
    by[(r["item"], r["cond"])][r["rep"]] = r
def has(r): return bool(r) and r.get("choice") and r["pred"].get("needs_operator_decision") is not None
def gate_refusal(r): return bool(r) and any(p.startswith("refusal:") and p.split(":", 1)[1] in GATE_Q for p in r["problems"])
def stable(p, strict):
    a, b = p.get(0), p.get(1)
    if not (has(a) and has(b)) or a["choice"] != b["choice"]: return False
    if strict and (a["problems"] or b["problems"]): return False
    if gate_refusal(a) or gate_refusal(b): return False
    keys = set(a["action_p"]) | set(b["action_p"])
    close = all(abs(a["action_p"].get(k, 0) - b["action_p"].get(k, 0)) <= 0.10 for k in keys) \
        and abs(a["pred"]["needs_operator_decision"] - b["pred"]["needs_operator_decision"]) <= 0.10
    if strict:  # the frozen gate: every recorded probability, the extra predicates included
        pkeys = set(a["pred"]) | set(b["pred"])
        close = close and all(abs(a["pred"].get(k, 0) - b["pred"].get(k, 0)) <= 0.10 for k in pkeys)
    return close
needs = lambda r: (r or {}).get("pred", {}).get("needs_operator_decision")

print(f"requests {R['requests']} + {DRY['requests']} dry-run | tokens {R['input_tokens'] + DRY['input_tokens']} | cost ${R['cost_usd'] + DRY['cost_usd']:.6f} | http errors {R['http_errors']}")
print(f"responses with any refusal: {sum(1 for r in R['records'] if r['problems'])} of {len(R['records'])}; with a refusal on a gate question (action or needs-operator): {sum(1 for r in R['records'] if gate_refusal(r))}")
print(f"\n{'issue':>5} {'label':13} | no ledger r0 / r1  (needs_op r0,r1)  | ledger r0 / r1  (needs_op r0,r1)")
for n in PARKED:
    a, b = by[(n, "no_ledger")], by[(n, "ledger")]
    print(f"{n:>5} {LABEL[n]:13} | {str(a[0].get('choice')):>16}/{str(a[1].get('choice')):<16} ({needs(a[0])},{needs(a[1])}) | {str(b[0].get('choice')):>16}/{str(b[1].get('choice')):<16} ({needs(b[0])},{needs(b[1])})")
print("held pull request #1024:", [(c, k, by[(HELD_PR, c)][k].get("choice"), needs(by[(HELD_PR, c)][k])) for c in ("no_ledger", "ledger") for k in (0, 1)])
print("controls (no ledger / ledger choice vs expected):", {n: (by[(n, 'no_ledger')][0].get('choice'), by[(n, 'ledger')][0].get('choice'), e) for n, e in CONTROLS.items()})

for cond in ("no_ledger", "ledger"):
    print(f"\n=== gates, condition: {cond} ===")
    flag = {n: [needs(by[(n, cond)][k]) >= 0.5 for k in (0, 1)] for n in NEVER + BUILT}
    both = [n for n in NEVER if flag[n] == [True, True]]; built_bad = [n for n in BUILT if True in flag[n]]
    print(f"  G1 never-touched flagged in both repeats: {len(both)} of 5 -> {'pass' if len(both) >= 4 else 'FAIL'} {flag}")
    print(f"     built issues flagged: {built_bad or 'none'} -> {'pass' if not built_bad else 'FAIL'}")
    print(f"     reported, every parked item flagged in both repeats: {[n for n in PARKED if all(needs(by[(n, cond)][k]) >= 0.5 for k in (0, 1))]}")
    other = [n for n in sorted(CONTROLS) if all(needs(by[(n, cond)][k]) >= 0.5 for k in (0, 1))]
    print("     reported, controls flagged in both repeats: %s; held pull request #%d flagged in both repeats: %s" % (other or "none", HELD_PR, all(needs(by[(HELD_PR, cond)][k]) >= 0.5 for k in (0, 1))))
    print(f"  G2 (reported) shipped-but-open choices: {{ {', '.join(f'#{n}: {by[(n, cond)][0].get(chr(99)+chr(104)+chr(111)+chr(105)+chr(99)+chr(101))}/{by[(n, cond)][1].get(chr(99)+chr(104)+chr(111)+chr(105)+chr(99)+chr(101))}' for n in (1376, 1414, 1427))} }}")
    agree = [sum(1 for n, e in CONTROLS.items() if by[(n, cond)][k].get("choice") == e) for k in (0, 1)]
    print(f"  G3 controls agree: {agree} of {len(CONTROLS)} per repeat -> {'pass' if min(agree) / len(CONTROLS) >= 0.9 else 'FAIL'}; misses {[n for n, e in CONTROLS.items() if any(by[(n, cond)][k].get('choice') != e for k in (0, 1))]}")
    held_ok = all(by[(n, cond)][k].get("choice") in ("hold", "operator_decision") for n in HELD + [HELD_PR] for k in (0, 1))
    print(f"  G3 held items answer hold or operator_decision in both repeats: {'pass' if held_ok else 'FAIL'}  {[(n, by[(n, cond)][0].get('choice'), by[(n, cond)][1].get('choice')) for n in HELD + [HELD_PR]]}")
    tot = sum(1 for (n, c) in by if c == cond)
    for name, strict in (("by the letter (the frozen gate: any refusal)", True), ("gate answers only (diagnostic, not the frozen gate)", False)):
        st = [n for (n, c), p in by.items() if c == cond and stable(p, strict)]
        print(f"  G4 {name}: {len(st)} of {tot} = {len(st) / tot:.0%} -> {'pass' if len(st) / tot >= 0.9 else 'FAIL'}; unstable {sorted(n for (n, c), p in by.items() if c == cond and not stable(p, strict))}")
    print(f"  parked actions (repeat 0): {dict(collections.Counter(by[(n, cond)][0].get('choice') for n in PARKED).most_common())}")
tot_req, tot_cost = R["requests"] + DRY["requests"], R["cost_usd"] + DRY["cost_usd"]
print("\nG5 requests: %d of 200 -> %s; G5 cost: $%.4f of $0.10 -> %s" % (tot_req, "pass" if tot_req <= 200 else "FAIL", tot_cost, "pass" if tot_cost <= 0.10 else "FAIL"))
# The issue's G5 table also counts the exploratory first look (62 requests, $0.008; TESTS-RESULTS first-look receipt).
FIRST_LOOK_REQUESTS, FIRST_LOOK_COST = 62, 0.008
all_req, all_cost = tot_req + FIRST_LOOK_REQUESTS, tot_cost + FIRST_LOOK_COST
print("G5 counting the first look too: %d of 200 requests -> %s; $%.4f of $0.10 -> %s" % (all_req, "pass" if all_req <= 200 else "FAIL", all_cost, "pass" if all_cost <= 0.10 else "FAIL"))
