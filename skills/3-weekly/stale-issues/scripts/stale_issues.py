#!/usr/bin/env python3
"""stale-issues Tier 0 (GH-1738): bucket open issues by merged/open PR and commit evidence.

Read-only; stdlib plus `gh` and `git`. JSON on stdout, a counts line on stderr.
Exit: 0 ok | 1 a read failed or returned no evidence | 2 usage or checkout is not the repo | 3 open-PR list capped.
"""
import argparse, hashlib, json, os, re, subprocess, sys
from datetime import datetime, timezone
from urllib.parse import urlparse

MARK = "<!-- stale-issues sweep -->"
OPEN_PR_LIMIT = int(os.environ.get("STALE_ISSUES_OPEN_PR_LIMIT", "1000"))  # diagnostic knob
SHAPE = re.compile(r"umbrella|ledger|ballot|roadmap|\bdaily\b|radar|checklist|track(?:ing|er)|merge[- ](?:sequence|batch)|phase\s*\d", re.I)
# Same-repo reference: #N, GH-N, ghN, owner/repo#N or a github.com issue URL (qualified forms count only for this repo).
REF = r"(?:https?://github\.com/(?P<u>[\w.-]+/[\w.-]+)/issues/|(?P<q>[\w.-]+/[\w.-]+)#|(?<![\w/.-])#|(?<![A-Za-z0-9])(?:GH-|gh))(?P<n>\d+)(?!\w)"
REF_RE = re.compile(REF, re.I)
CLOSE_RE = re.compile(r"\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\b:?\s+" + REF, re.I)


def die(code, msg):
    print(f"stale-issues: {msg}", file=sys.stderr)
    sys.exit(code)


def run(cmd, cwd=None):
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)
    if p.returncode:
        die(1, f"{' '.join(cmd[:4])} failed: {(p.stderr or p.stdout).strip()[:300]}")
    return p.stdout


def gh(slug, *args, cwd=None):
    return json.loads(run(["gh", *args, "-R", slug], cwd=cwd) or "null")


def refs(rx, text, slug):
    return {int(m["n"]) for m in rx.finditer(text or "") if (m["u"] or m["q"] or slug).lower() == slug.lower()}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", help="OWNER/NAME (default: the checkout's repo)")
    ap.add_argument("--repo-root", default=".", help="git checkout used for commit subjects")
    ap.add_argument("--base", help="base branch (default: the repo's default branch)")
    ap.add_argument("--limit", type=int, default=75, help="newest open issues to scan")
    ap.add_argument("--only", help="comma-separated issue numbers: re-check exactly these; skips any not OPEN")
    a = ap.parse_args()
    root = a.repo_root
    want = a.repo if not a.repo or a.repo.count("/") > 1 else f"github.com/{a.repo}"  # bare OWNER/NAME never resolves on GH_HOST
    info = json.loads(run(["gh", "repo", "view", *([want] if want else []), "--json", "nameWithOwner,defaultBranchRef,url"], cwd=root))
    slug, base, host = info["nameWithOwner"], a.base or info["defaultBranchRef"]["name"], urlparse(info["url"]).hostname.lower()
    if host != "github.com":  # only github.com is supported; after this every gh call carries the host-qualified selector (sel)
        die(2, f"{slug} resolved on {host}: only github.com repos are supported")
    sel = f"{host}/{slug}"  # host-qualified selector: every later gh call and the JSON carry it
    m = re.match(r"^(?:[a-z+]+://)?(?:[^@/]+@)?([^/:]+)[:/]([^/]+/[^/]+?)(?:\.git)?/?$", run(["git", "-C", root, "remote", "get-url", "origin"]).strip())
    if not m or (m[1].lower(), m[2].lower()) != (host, slug.lower()):
        die(2, f"checkout {root} is not {host}/{slug} (origin: {m[1] + '/' + m[2] if m else 'unparsed'})")

    fields = "number,title,body,labels,comments"
    skipped = []
    if a.only:
        issues = []
        for n in [int(x) for x in a.only.split(",") if x.strip()]:
            i = gh(sel, "issue", "view", str(n), "--json", fields + ",state")
            if i["state"] == "OPEN":
                issues.append(i)
            else:
                skipped.append(n)
    else:
        issues = gh(sel, "issue", "list", "--state", "open", "--limit", str(a.limit), "--json", fields)
    merged = gh(sel, "pr", "list", "--state", "merged", "--base", base, "--limit", "300", "--json", "number,title,body,headRefName,mergeCommit")
    opened = gh(sel, "pr", "list", "--state", "open", "--limit", str(OPEN_PR_LIMIT), "--json", "number,title,body,headRefName")
    if len(opened) >= OPEN_PR_LIMIT:
        die(3, f"open-PR list hit its limit ({OPEN_PR_LIMIT}); an omitted PR could be the one holding an issue")
    base_sha = run(["git", "-C", root, "rev-parse", f"origin/{base}"]).strip()  # resolve once; log reads that exact SHA
    log = run(["git", "-C", root, "log", base_sha, "-n", "3000", "--format=%H %s"]).splitlines()
    if not merged and not log:
        die(1, "no merged PRs and no commits read: refusing to report 'no evidence'")
    truncated = (["issues"] if not a.only and len(issues) >= a.limit else []) + (["merged_prs"] if len(merged) >= 300 else [])

    ev, closes, holds = {}, {}, {}
    for p in merged:
        text = f"{p['title']}\n{p['body']}\n{p['headRefName']}"
        for n in refs(REF_RE, text, slug):
            ev.setdefault(n, []).append({"kind": "pr", "number": p["number"], "sha": (p["mergeCommit"] or {}).get("oid"),
                                         "body_sha": hashlib.sha256(f"{p['title']}\0{p['body']}".encode()).hexdigest()[:16]})
        for n in refs(CLOSE_RE, p["body"], slug):
            closes.setdefault(n, []).append(p["number"])
    for line in log:
        sha, _, subject = line.partition(" ")
        for n in refs(REF_RE, subject, slug):
            ev.setdefault(n, []).append({"kind": "commit", "sha": sha})
    for p in opened:
        for n in refs(REF_RE, f"{p['title']}\n{p['body']}\n{p['headRefName']}", slug):
            holds.setdefault(n, []).append(p["number"])

    rows = []
    for i in sorted(issues, key=lambda i: -i["number"]):
        n, body = i["number"], i["body"] or ""
        comments = [c["body"] for c in i["comments"]]
        labels = [l["name"] for l in i["labels"]]
        unchecked, ticked = len(re.findall(r"^\s*[-*]\s*\[ \]", body, re.M)), len(re.findall(r"^\s*[-*]\s*\[[xX]\]", body, re.M))
        if n in holds:
            b = "HOLD"
        elif any(MARK in c for c in comments):
            b = "SWEPT"
        elif SHAPE.search(" ".join([i["title"], *labels])):
            b = "UMBRELLA"
        elif n in closes and not unchecked:
            b = "T1"
        elif n in ev:
            b = "T2"
        else:
            b = "NONE"
        sha = hashlib.sha256("\0".join([i["title"], body, *[c for c in comments if MARK not in c]]).encode()).hexdigest()[:16]
        rows.append({"number": n, "title": i["title"], "bucket": b, "closes_kw": closes.get(n, []), "open_pr": holds.get(n, []),
                     "unchecked": unchecked, "checkboxes": unchecked + ticked, "content_sha": sha, "evidence": [e for e in ev.get(n, []) if e["kind"] == "pr"] + [e for e in ev.get(n, []) if e["kind"] == "commit"][:10]})
    counts = {b: sum(r["bucket"] == b for r in rows) for b in ("HOLD", "SWEPT", "UMBRELLA", "T1", "T2", "NONE")}
    print(json.dumps({"repo": sel, "base": base, "base_sha": base_sha, "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                      "counts": counts, "truncated": truncated, "skipped": skipped, "issues": rows}, indent=1))
    print(f"stale-issues: {slug}@{base} {base_sha[:8]} issues={len(rows)} {counts} truncated={truncated} skipped={skipped}", file=sys.stderr)


if __name__ == "__main__":
    main()
