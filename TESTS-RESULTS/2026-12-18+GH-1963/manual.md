# GH-1963 manual checks (Radar Signal 10)

Base `afe985fab` (unedited skill). Candidate `c39b5c485`. Instruction-only change: no runtime, no new suite (GH-831).
Checks read `skills/3-weekly/radar/SKILL.md` from both revisions with `git show` and mutate nothing.
The clause checks confirm the quoted instruction exists (presence of the clause, not an agent run); a clause the base
lacks is an unchanged skill that cannot produce the behaviour, which is the rejection each case needs.

## Walkthrough, red control and invariants

Run from the task clone root with `python3 -I -B walk.py afe985fab c39b5c485` (script below; input sizes asserted
nonempty first, so an empty read cannot pass). Output, exit 0:

```text
PASS cand=1 | base REJECTS=0 | 10A fires: >=2 PRs and >=2 days
PASS cand=1 | base REJECTS=0 | boilerplate AGENTS.md mention does not cluster
PASS cand=1 | base REJECTS=0 | inline review comments inspected
PASS cand=1 | base REJECTS=0 | bot-only comments excluded
PASS cand=1 | base REJECTS=0 | cap/partial disclosure, uninspected never friction-free
PASS cand=1 | base REJECTS=0 | window-scoped discovery, partial on cap
PASS cand=1 | base REJECTS=0 | 10B fires on +30% and +2,048 B
PASS cand=1 | base REJECTS=0 | new file has no percent spike
PASS cand=1 | base REJECTS=0 | unlanded governance PR noted in-flight
PASS cand=1 | base REJECTS=0 | incomplete 10A -> justification unknown
PASS cand=1 | base REJECTS=0 | proportionality candidate -> sanity-check
PASS cand=1 | base REJECTS=0 | neutral growth does not persist
PASS cand=4 | base REJECTS=0 | 4 write-nothing gates updated
PASS cand=1 | base REJECTS=0 | board marker accepted
PASS cand=1 | base REJECTS=0 | recital counts 10
PASS cand=1 | base REJECTS=0 | degradation row
PASS cand=1 | base REJECTS=0 | Sibling sentence uses four decisions
PASS cand=1 | base REJECTS=0 | signal 10 stays out of defect scoring
candidate pass 18/18; base rejects 18/18
PASS invariant: Step 2c unchanged (5978 chars)
PASS invariant: defect score formula unchanged (340 chars)
PASS invariant: frontmatter/description unchanged
PASS cand: Signal 10-only preview recognised
PASS cand: unrelated radar issue rejected
PASS base: Signal 10-only preview rejected (red control)
cand markers: ['RADAR-', '## Umbrellas — re-scored', '## Process friction — Signal 10']
base markers: ['RADAR-', '## Umbrellas — re-scored']
VERDICT: PASS
```

Reading of the result: the candidate carries all 18 clauses and the base rejects all 18, so an unchanged skill is not
reported as delivered. Step 2c, the defect score formula and the frontmatter `description` are byte-identical, so
Signal 10 did not leak into scoring, CI churn or the loader limit (953 characters, under 1024). The two-run board
check shows a Signal 10-only preview is recognised by the candidate and rejected by the base, and an unrelated
radar-labelled issue is still rejected by the candidate.

## Smoke (main path and adjacent path), read from the edited skill

Main: zero defect targets, zero umbrellas, one fired 10A observation (same rule, 2 PRs, 2 days). Step 5 reads
"Skip entirely when there are no targets, no umbrella observations (signal 8) **and** no actionable signal 10
observations", so it does not skip; it writes Sink A and the `## Process friction — Signal 10` section, and the next
run recognises that board by the third marker.
Adjacent: zero targets, zero umbrellas, only neutral 10B growth (evidence-backed, not actionable). Signal 10 says
"neutral growth is reported in-session only", so nothing is actionable, the principle's all-clear applies and
nothing is written. Both answers quote the text above; neither is a live Radar run.

## Existing suite

`bash test/gh779-radar-ci-health.sh` in a disposable full clone of `c39b5c485`: `20 pass, 0 fail`, including
`recital counts 10 signals`. HEAD, origin, `core.bare` and local `user.email` were identical before and after.

## walk.py

```python
import re, subprocess, sys
BASE, CAND = sys.argv[1], sys.argv[2]
F = "skills/3-weekly/radar/SKILL.md"
def show(rev):
    return subprocess.check_output(["git","show",f"{rev}:{F}"],text=True)
def norm(s): return re.sub(r"\s+"," ",s)
base, cand = show(BASE), show(CAND)
assert len(base) > 10000 and len(cand) > 10000, "empty input"
nb, nc = norm(base), norm(cand)
# (case, quoted clause, min occurrences)
cases = [
 ("10A fires: >=2 PRs and >=2 days", "**≥2 distinct PRs and ≥2 distinct event calendar days**",1),
 ("boilerplate AGENTS.md mention does not cluster", "a boilerplate `AGENTS.md` mention or a background `#N` link does not cluster",1),
 ("inline review comments inspected", ".../pulls/<N>/comments` (inline)",1),
 ("bot-only comments excluded", "drop `[bot]` logins and known review bots",1),
 ("cap/partial disclosure, uninspected never friction-free", "call an uninspected PR friction-free",1),
 ("window-scoped discovery, partial on cap", "hitting `--limit` or `hasNextPage` is partial coverage, never an exhaustive negative",1),
 ("10B fires on +30% and +2,048 B", "**≥30% and ≥2,048 bytes**",1),
 ("new file has no percent spike", "a new file uses only the line floor",1),
 ("unlanded governance PR noted in-flight", "`in-flight / unlanded`",1),
 ("incomplete 10A -> justification unknown", "*justification unknown* (10A coverage or baseline history is incomplete; say so, never infer disproportion)",1),
 ("proportionality candidate -> sanity-check", "*candidate for proportionality review* (10A coverage is adequate and finds none; recommend `sanity-check` per the Sibling section)",1),
 ("neutral growth does not persist", "neutral growth is reported in-session only",1),
 ("4 write-nothing gates updated", "no actionable signal 10 observations",4),
 ("board marker accepted", "`## Umbrellas — re-scored` section or a `## Process friction — Signal 10` section is not the board",1),
 ("recital counts 10", "Mine 10 evidence signals",1),
 ("degradation row", "`gh` review reads capped or unreadable (signal 10A)",1),
 ("Sibling sentence uses four decisions", "A signal 10B candidate for proportionality review is such a case: name the document, its net growth and the same four decisions",1),
 ("signal 10 stays out of defect scoring", "keep both out of the target score below, `RADAR-<id>` IDs, target carry-forward",1),
]
fails_c, rej_b = [], []
for name, clause, n in cases:
    c = nc.count(norm(clause)); b = nb.count(norm(clause))
    okc = c >= n; rejb = b < n
    fails_c += [] if okc else [name]; rej_b += [name] if rejb else []
    print(f"{'PASS' if okc else 'FAIL'} cand={c} | base {'REJECTS' if rejb else 'ACCEPTS(BAD)'}={b} | {name}")
print(f"candidate pass {len(cases)-len(fails_c)}/{len(cases)}; base rejects {len(rej_b)}/{len(cases)}")
# Invariants that must be IDENTICAL in base and candidate
def sect(t, start, end):
    i=t.index(start); j=t.index(end,i+len(start)); return t[i:j]
inv = {
 "Step 2c unchanged": ("## Step 2c","## Step 3"),
 "defect score formula unchanged": ("target score ≈","```\n\nFor each target report"),
}
ok_inv=True
for name,(s,e) in inv.items():
    same = sect(base,s,e)==sect(cand,s,e); ok_inv &= same
    print(f"{'PASS' if same else 'FAIL'} invariant: {name} ({len(sect(cand,s,e))} chars)")
fm = lambda t: t.split("\n---\n")[0]
same_fm = fm(base)==fm(cand); ok_inv &= same_fm
print(f"{'PASS' if same_fm else 'FAIL'} invariant: frontmatter/description unchanged")
# Two-run board check: extract markers from the board-recognition rule of each revision
def markers(t):
    seg = norm(sect(t,"- an open `radar`-labelled issue with","report it and"))
    return re.findall(r"`(RADAR-|## [^`]+)`", seg)
preview = "## TL;DR\n...\n## Quick wins — codebase\nNone this run.\n## Process friction — Signal 10\n- [ ] x\n## Top 3 — highest-impact improvements\n"
unrelated = "## Notes\nsome other radar-labelled issue\n"
def is_board(t, body): return any(m in body for m in markers(t))
res = {
 "cand: Signal 10-only preview recognised": is_board(cand,preview),
 "cand: unrelated radar issue rejected": not is_board(cand,unrelated),
 "base: Signal 10-only preview rejected (red control)": not is_board(base,preview),
}
for k,v in res.items(): print(f"{'PASS' if v else 'FAIL'} {k}")
print("cand markers:", markers(cand)); print("base markers:", markers(base))
allok = not fails_c and len(rej_b)==len(cases) and ok_inv and all(res.values())
print("VERDICT:", "PASS" if allok else "FAIL")
sys.exit(0 if allok else 1)
```
