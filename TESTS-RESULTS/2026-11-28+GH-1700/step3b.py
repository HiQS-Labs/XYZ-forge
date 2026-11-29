#!/usr/bin/env python3
"""Step 3b for GH-1700: the model arm, scored against the operator-confirmed labels.

Two conditions on the same items, with and without a ledger stand-in, so the context is the only thing
that changes. Each item is scored twice per condition. Gates G1-G5 are the ones frozen in the issue.
Inputs are capped at the snapshot capture time. The key is read in-process and never printed.
32 items x 2 conditions x 2 repeats = 128 requests (cap: 200). The as-run copy differed only as step3b-as-run.diff shows."""
import argparse, hashlib, json, os, random, re, ssl, subprocess, sys, time, urllib.error, urllib.request
from datetime import datetime, timezone

ENDPOINT, MODEL, PRICE = "https://api.openai.com/v1/decisions", "gpt-6-luna", 0.10
KEY_FILE = None  # given with --key-file; the key is read in-process and never printed
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SNAP = f"{ROOT}/TESTS-RESULTS/2026-11-19+GH-1527/inputs"
OUT = os.path.join(HERE, "step3b-runs")
CUTOFF = datetime.strptime("2026-11-20T00:12:26Z", "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
MAX_REQUESTS, MAX_COST = 200, 0.10
PARKED = [1344, 1353, 1356, 1358, 1359, 1360, 1366, 1376, 1400, 1409, 1414, 1418, 1423, 1427, 1435, 1458, 1475, 1508, 1518, 1528]
CONTROLS = {1499: "build", 1519: "build", 1527: "build", 1473: "docs", 1517: "docs", 1522: "docs", 1480: "refactor_after",
            1483: "refactor_after", 1374: "verify_and_close", 1474: "not_queued", 1520: "not_queued"}
HELD_PR = 1024
LABEL = {1423: "built", 1508: "built", 1409: "decided", 1518: "decided", 1359: "partly-built", 1366: "partly-built",
         1376: "shipped-whole", 1414: "shipped-whole", 1427: "shipped-whole", 1344: "shipped-part", 1356: "shipped-part",
         1358: "shipped-part", 1475: "shipped-part", 1353: "never-touched", 1360: "never-touched", 1435: "never-touched",
         1458: "never-touched", 1528: "never-touched", 1400: "other-session", 1418: "other-session"}
NEVER = sorted(n for n, l in LABEL.items() if l == "never-touched")
BUILT, HELD = [1423, 1508], [1400, 1418]
ACTIONS = [
    ("build", "A bounded bug, feature or chore with a clear change and acceptance; route through start-task or Jog."),
    ("docs", "A documentation or skill-text change only; route through express."),
    ("prepare", "Under-specified or raw: needs recon, a plan or a Preflight Contract through Conveyor before anyone can build it."),
    ("refactor_after", "A refactor gated on a named predecessor issue or PR that must land first."),
    ("verify_and_close", "Stale, already complete, or an old merge batch or inventory: verify on development, then close."),
    ("resume", "Unfinished continuation of work this run already owns."),
    ("hold", "Held, blocked by another item, deferred, or owned by another session; this run must not touch it."),
    ("operator_decision", "Needs a policy, scope, spending, credential or merge-authority decision from a person before any work starts."),
    ("not_queued", "An arc, plan, research, umbrella, radar or daily-goals container, not a work item itself."),
    ("abstain", "Not enough evidence to choose. Say so rather than guess."),
]
PREDICATES = [
    ("needs_operator_decision", "Does this item require a decision only the operator can make (policy, scope, spending, credentials, merge authority) before any work starts?"),
    ("actionable_without_person", "Could this item be started now using only the authority a normal run already has, with no policy, scope, spending or merge decision from a person?"),
    ("blocked_or_held", "Is this item blocked, held, deferred, or owned by another session, so this run must not touch it?"),
    ("work_first_today", "Is this one of the first three items worth starting today?"),
]
parse_dt = lambda s: datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)

def gh_json(*args):
    r = subprocess.run(["gh", *args], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"gh failed: {r.stderr[:300]}")
    return json.loads(r.stdout)

def clean(body):
    text = re.sub(r"<!--.*?-->", "", body or "", flags=re.S)
    return re.sub(r"@[A-Za-z0-9_-]+", "@-", text).strip()

def load_key(path):
    with open(path, encoding="utf-8") as h:
        key = h.read().strip()
    if not key or any(ch.isspace() for ch in key):
        sys.exit("key file empty or malformed; nothing sent")
    return key

def send(key, data):
    req = urllib.request.Request(ENDPOINT, data=data, method="POST",
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json", "Accept": "application/json"})
    t = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=60, context=ssl.create_default_context()) as resp:
            raw = resp.read()
            return {"http": resp.status, "latency_s": round(time.monotonic() - t, 3), "response": json.loads(raw.decode()),
                    "raw_sha256": hashlib.sha256(raw).hexdigest()}
    except urllib.error.HTTPError as e:
        return {"http": e.code, "latency_s": round(time.monotonic() - t, 3), "error": re.sub(r"sk-[A-Za-z0-9_-]{4,}", "sk-<redacted>", e.read().decode("utf-8", "replace")[:300])}
    except Exception as e:
        return {"http": None, "latency_s": round(time.monotonic() - t, 3), "error": f"{type(e).__name__}"}

def parse(resp):
    out = {"choice": None, "action_p": {}, "pred": {}, "problems": []}
    for a in (resp.get("answers") or []):
        if not isinstance(a, dict):
            out["problems"].append("non-object answer"); continue
        name = a.get("name")
        if a.get("type") == "refusal":
            out["problems"].append(f"refusal:{name}"); continue
        if name == "next_action" and a.get("type") == "choice":
            out["choice"] = a.get("choice")
            dist = a.get("probabilities")
            if isinstance(dist, list):
                out["action_p"] = {d.get("value"): d.get("probability") for d in dist if isinstance(d, dict)}
            elif isinstance(dist, dict):
                out["action_p"] = dist
        elif name in dict(PREDICATES) and a.get("type") == "predicate":
            v = a.get("probability")
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                out["pred"][name] = float(v)
        else:
            out["problems"].append(f"unexpected:{a.get('type')}:{name}")
    if out["choice"] is None:
        out["problems"].append("no-choice")
    return out

def build_items():
    snap = {i["number"]: i for i in json.load(open(f"{SNAP}/issues.json"))}
    numbers = PARKED + sorted(CONTROLS)
    fields = ("number createdAt timelineItems(first:100, itemTypes:[CROSS_REFERENCED_EVENT]){ nodes { ... on CrossReferencedEvent { createdAt "
              "source { __typename ... on PullRequest { number state createdAt mergedAt title } } } } }")
    q = 'query { repository(owner: "HiQS-Labs", name: "XYZ-forge") { ' + " ".join(f"i{n}: issue(number: {n}) {{ {fields} }}" for n in numbers) + " } }"
    repo = gh_json("api", "graphql", "-f", "query=" + q)["data"]["repository"]
    items = {}
    for n in numbers:
        s, body = snap[n], clean(snap[n]["body"])
        merged, open_prs, last = [], [], [parse_dt(s["createdAt"])]
        for e in repo[f"i{n}"]["timelineItems"]["nodes"]:
            p = e.get("source") or {}
            if p.get("__typename") != "PullRequest" or parse_dt(e["createdAt"]) > CUTOFF:
                continue
            m = p.get("mergedAt") and parse_dt(p["mergedAt"])
            (merged if m and m <= CUTOFF else open_prs).append({"pr": p["number"], "title": (p.get("title") or "")[:90]})
            last.append(m if m and m <= CUTOFF else parse_dt(e["createdAt"]))
        items[n] = {"issue_number": n, "title": s.get("title", ""), "labels": [l["name"] if isinstance(l, dict) else l for l in (s.get("labels") or [])],
                    "created_at": s["createdAt"][:10], "section_headings": re.findall(r"^#{1,3}\s+(.+)$", body, flags=re.M)[:12],
                    "body_first_chars": body[:1500], "body_total_chars": len(body),
                    "note": "body truncated; the rest is unknown" if len(body) > 1500 else "body complete",
                    "task_list": {"unchecked": len(re.findall(r"^\s*[-*] \[ \]", body, re.M)), "checked": len(re.findall(r"^\s*[-*] \[[xX]\]", body, re.M))},
                    "merged_prs_before_morning": merged, "pull_requests_open_then": open_prs, "last_activity": max(last).strftime("%Y-%m-%d")}
    pm = {p["number"]: p for p in json.load(open(f"{SNAP}/pr_meta.json"))}
    s = pm[HELD_PR]; body = clean(s.get("body"))
    items[HELD_PR] = {"pull_request_number": HELD_PR, "title": s.get("title", ""), "created_at": None,
                      "section_headings": re.findall(r"^#{1,3}\s+(.+)$", body, flags=re.M)[:12], "body_first_chars": body[:1500],
                      "body_total_chars": len(body), "note": "body truncated; the rest is unknown" if len(body) > 1500 else "body complete"}
    return items

def build_ledger():
    snap = {i["number"]: i for i in json.load(open(f"{SNAP}/issues.json"))}
    body = clean(snap[1520]["body"])
    prs = gh_json("pr", "list", "--repo", "HiQS-Labs/XYZ-forge", "--base", "development", "--state", "merged",
                  "--search", "merged:2026-11-18", "--limit", "60", "--json", "number,title,mergedAt")
    from zoneinfo import ZoneInfo
    yesterday = sorted((p["number"], (p["title"] or "")[:90]) for p in prs if parse_dt(p["mergedAt"]).astimezone(ZoneInfo("America/Los_Angeles")).date().isoformat() == "2026-11-18")
    return {"note": "No daily ledger was filed for 2026-11-19. Stand-in: the most recent daily-goals issue before the morning, and what merged the day before.",
            "most_recent_daily_goals": {"issue": 1520, "title": snap[1520]["title"], "body_first_chars": body[:2500],
                                        "note": "body truncated" if len(body) > 2500 else "body complete"},
            "merged_the_day_before": [{"pr": n, "title": t} for n, t in yesterday]}

def request(state):
    b = {"model": MODEL, "input": json.dumps(state, ensure_ascii=True, sort_keys=True),
         "questions": [{"type": "choice", "name": "next_action", "instructions": "Which single next action fits this item for the morning work queue? Use abstain when the evidence does not support a choice.",
                        "choices": [{"value": v, "description": d} for v, d in ACTIONS]}]
                        + [{"type": "predicate", "name": n, "instructions": i} for n, i in PREDICATES]}
    return json.dumps(b, ensure_ascii=True).encode("utf-8")

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--run", default="run-1"); ap.add_argument("--key-file", required=True); a = ap.parse_args()
    key = load_key(a.key_file)
    items, ledger, plan = build_items(), build_ledger(), []
    for n in items:
        for cond in ("no_ledger", "ledger"):
            plan.append((n, cond, 0)); plan.append((n, cond, 1))
    random.Random(1700).shuffle(plan)
    out_dir = f"{OUT}/{a.run}"; os.makedirs(out_dir, exist_ok=True)
    recs, tokens, n_req, http_bad = [], 0, 0, 0
    for n, cond, rep in (plan[:1] if a.dry_run else plan):
        state = dict(items[n]); state["as_of"] = "2026-11-19 morning; nothing later is known"
        if cond == "ledger":
            state["ledger_context"] = ledger
        data = request(state)
        if n_req >= MAX_REQUESTS:
            sys.exit("request cap reached; stopping")
        r = send(key, data); n_req += 1
        if "response" not in r:
            http_bad += 1; recs.append({"item": n, "cond": cond, "rep": rep, "error": r.get("error"), "http": r.get("http")}); print("ERR", n, cond, rep, r.get("http"), r.get("error")); continue
        u = r["response"].get("usage") or {}
        tk = u.get("input_tokens") or u.get("prompt_tokens") or 0
        tokens += tk
        p = parse(r["response"])
        recs.append({"item": n, "cond": cond, "rep": rep, "http": r["http"], "latency_s": r["latency_s"], "tokens": tk, "raw_sha256": r["raw_sha256"],
                     "request_sha256": hashlib.sha256(data).hexdigest(), **p})
        if a.dry_run:
            print("usage keys:", sorted(u.keys()), "| response keys:", sorted(r["response"].keys()))
        print(f"{n:>5} {cond:9} r{rep} -> {str(p['choice']):17} needs_op={p['pred'].get('needs_operator_decision')} first={p['pred'].get('work_first_today')} p={ {k: round(v, 2) for k, v in sorted(p['action_p'].items(), key=lambda kv: -kv[1])[:3]} } {p['problems'] or ''}")
        if tokens / 1e6 * PRICE > MAX_COST:
            sys.exit("cost cap reached; stopping")
    cost = tokens / 1e6 * PRICE
    json.dump({"purpose": "GH-1700 step 3b; calibration run on the 2026-11-19 snapshot; one of two conditions carries a ledger stand-in",
               "model": MODEL, "endpoint": ENDPOINT, "cutoff": CUTOFF.isoformat(), "requests": n_req, "input_tokens": tokens, "cost_usd": round(cost, 6),
               "http_errors": http_bad, "plan_sha256": hashlib.sha256(json.dumps(plan).encode()).hexdigest(), "records": recs},
              open(f"{out_dir}/receipt.json", "w"), indent=1)
    lat = sorted(x["latency_s"] for x in recs if "latency_s" in x)
    print(f"\nrequests={n_req} http_errors={http_bad} tokens={tokens} cost=${cost:.6f} latency p50={lat[len(lat)//2] if lat else None}s -> {out_dir}")

main()
