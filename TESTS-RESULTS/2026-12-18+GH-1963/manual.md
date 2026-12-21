# GH-1963 manual checks (Radar Signal 10)

Base `afe985fab` (unedited skill). Candidate `e0d3ca072`. Instruction-only change: no runtime, no new suite (GH-831).
Nothing here is a live Radar or GitHub run, and agent adherence to the text was not exercised. Two kinds of evidence are kept apart:

1. **Decision tables** (next section): synthetic inputs with the candidate decision and its quoted clause, applied by hand
   (a manual interpretation of the skill). They are the behavioural evidence and reject an inverted decision.
2. **Clause/invariant text check** (after it): confirms the quoted instruction exists in the candidate and not in the base,
   and that Step 2c, the score formula and the frontmatter are byte-identical. It proves text presence and non-leakage,
   **not** that an agent follows the text; an inverted 10A gate still passes it (QA r1 F2 probe).

## Concrete synthetic walkthrough (decisions applied by hand to the edited skill)

These are synthetic inputs, not a live GitHub run and not an executable check. Each row applies the quoted clause of
the **candidate** skill; the base column states what the unedited skill does with the same input. The author applied the
clauses; the independent reviewer re-checks them. Window `[2026-12-01 00:00, 2026-12-22 00:00)` PT. Governance rule
identity used below: `AGENTS.md "Testing rule T3: approval line names the approver"` (rule T3) and an unrelated rule T7.

### 10A — review friction (events are `(PR, surface, author, UTC time, cited rule)`)

| # | Input | Candidate decision (decisive clause) | Base |
|---|---|---|---|
| A1 | Discovery (`updated:>=2026-12-01`) returns PRs 101 and 108. PR 101: four non-bot inline comments on `pulls/101/comments` (alice 12-03T10:00 objects under rule T3; alice 12-03T10:20, carol 12-03T10:40, alice 12-04T09:00 are replies citing no rule); conversation and review surfaces empty. PR 108: one `CHANGES_REQUESTED` review (bob, 12-05T16:00, T3). Default selection applies, no operator override | **Selected and fires.** Selection: 108 has a `CHANGES_REQUESTED` review; 101 has four comments (≥4, bots excluded), so both are inspected. Only the T3 objections cluster: events 101/12-03 and 108/12-05 → two PRs, two event days, same rule ("≥2 distinct PRs and ≥2 distinct event calendar days"). PR 101's evidence exists only on the inline surface, which is read. Actionable. | No signal; zero targets and zero umbrellas → writes nothing |
| A1b | A1 but PR 101 has only the single T3 inline comment (one comment, no review) | **PR 101 is not selected** (fewer than four comments, no `CHANGES_REQUESTED`), so only PR 108 is inspected: one PR → no fire; coverage reads `1 of 2 inspected`, never "no friction". | n/a |
| A2 | `(101, conv, alice, 12-05T09:00, T3)` and `(108, conv, bob, 12-05T17:00, T3)` | **No fire**: one calendar day. Same clause. | n/a |
| A3 | `(101, conv, alice, 12-03, "see AGENTS.md")` and `(108, conv, bob, 12-05, "per AGENTS.md")`, no rule named | **No fire**: boilerplate does not cluster (clause: "a boilerplate `AGENTS.md` mention or a background `#N` link does not cluster"). | n/a |
| A4 | `(101, conv, alice, 12-03, T3)` and `(108, conv, bob, 12-05, T7)` | **No fire**: different rules, each on one PR. | n/a |
| A5 | `(110, inline, coderabbitai[bot], 12-03, T3)` and `(111, conv, coderabbitai[bot], 12-05, T3)` | **No fire**: bot logins are dropped (clause: "drop `[bot]` logins and known review bots"). | n/a |
| A6 | Discovery returns 200 PRs (the `--limit`), 25 inspected, no rule recurs in them | **Partial, not "no friction"**: report `25 of 200 inspected, 175 uninspected, cap hit`; clause "never call an uninspected PR friction-free" and "hitting `--limit` … is partial coverage". | n/a |
| A7 | A1 where PR 108 is `merged` before the window but received a T3 review comment on 12-05 | **Included**: discovery is by `updated:>=<start>`, filtered by event time, so an older PR with in-window review activity counts. | n/a |
| A8 | A1, but PR 108's T3 review is `CHANGES_REQUESTED` (blocker) while PR 101's four inline comments call T3 a "nit" | Report **inconsistent enforcement**, because both dispositions were read. Had only 108 been inspected, nothing is reported (clause: "only when both dispositions were read"). | n/a |

An inverted decision (for example the text "never fire even when the same rule recurs") returns **no fire** on A1, which
contradicts the expected **fires** above, so this table rejects it. A text-presence check alone does not (reviewer probe,
QA r1 F2), which is why the table is retained and the clause check below is labelled as a text check only.

### 10B — governance-doc growth (endpoint sizes from `cat-file -s`, lines from `diff --numstat`)

| # | Input | Candidate decision (decisive clause) |
|---|---|---|
| B1 | `AGENTS.md` 20,000 → 26,500 B (+32.5%, +6,500 B), +90 lines | **Fires**: "≥30% and ≥2,048 bytes". |
| B2 | `SOP.md` 10,000 → 12,500 B (+25%, +2,500 B), +40 lines, nothing else changed | **No fire**: under 30%, and combined lines < 200. |
| B3 | New file `docs/agents/new.md`, 100 lines, plus B2's growth (+140 lines total) | **No fire**: "a new file uses only the line floor", 140 < 200; no percentage spike from the 0-byte baseline. |
| B4 | `AGENTS.md` 40,000 → 44,000 B (+10%, +4,000 B, +100 lines) and `SOP.md` 30,000 → 33,000 B (+10%, +3,000 B, +100 lines); each fails the percentage conjunction | **Fires on the alternative only**: combined +200 net lines ("or the paths together gain **≥200 net lines**"); neither file fires by bytes. |
| B4b | B4 with `SOP.md` +99 lines (combined +199) | **No fire**: 199 < 200 and neither file passes the byte conjunction. |
| B5 | Open PR adds +300 lines to `AGENTS.md`, not merged | Listed as `in-flight / unlanded`, not counted as landed growth; B1–B4 are computed from trunk only. |
| B6 | B1 fires; 10A adequate (A1–A5 style coverage, 25 of 25 inspected, T3 friction found) | **Evidence-backed expansion**: reported neutrally; not actionable by itself. |
| B7 | B1 fires; 10A adequate and finds none | **Candidate for proportionality review**: actionable; recommend `sanity-check`, naming `AGENTS.md`, +6,500 B, and the four decisions; Radar does not run it. |
| B8 | B1 fires; 10A capped (A6) | **Justification unknown**; not actionable, no `sanity-check` claim (clause: "10A coverage or baseline history is incomplete; say so, never infer disproportion"). |

### QA r1 F1 — degradation rows are independent (two-case table)

| Case | Candidate decision |
|---|---|
| Readable blobs, +40% / +3,000 B, **10A capped** | 10B's measured growth is **retained**; it reads `justification unknown`; 10A reads partial. Row "review reads capped or unreadable (signal 10A)". |
| **Complete 10A**, no window-start trunk snapshot | 10A's measured yield is **retained**; only 10B reads `structurally unavailable`. Row "No window-start trunk snapshot (signal 10B)". |

The base skill has neither row, so both cases are undefined there.

### Board previews across two runs

Run 1 (zero targets, zero umbrellas, one actionable 10A observation; Step 5 does not skip) writes:

```md
## TL;DR
- Reviewers keep disputing the same approval rule across pull requests, which slows merging.
Report: RADAR-REPORT-2026-12-22.md · window 2026-12-01 to 2026-12-22
## Process friction — Signal 10
- [ ] AGENTS.md rule T3 — 10A: 2 PRs over 2 days (2026-12-01 to 2026-12-22) · inconsistent enforcement read · read 25/25 PRs · decision it informs: simplify
## Quick wins — codebase
None this run.
## Top 3 — highest-impact improvements
- [ ] Clarify rule T3 in one sentence so reviewers apply it the same way; evidence: signal 10A; done when two consecutive runs show no recurrence.
```

Run 2 searches `gh issue list --label radar`: the issue above has no `RADAR-` heading and no umbrella section, but has
`## Process friction — Signal 10`, which the candidate lists as an accepted marker, so it is the board and is updated in
place. An unrelated radar-labelled issue (`## Notes` only) has none of the three markers and is reported and skipped.
The base rule accepts only the first two markers and would skip the Run 1 issue. The marker predicate below is a
substring test over the markers extracted from each revision's own rule text; it shows recognition, not a live update.

### Smoke (main path and adjacent path)

Main: zero defect targets, zero umbrellas, one actionable observation (A1) → Step 5 reads "Skip entirely when there are
no targets, no umbrella observations (signal 8) **and** no actionable signal 10 observations", so it does not skip and
writes both sinks (Run 1 above). Adjacent: the same run with only B6 (neutral, not actionable) → "neutral growth is
reported in-session only"; nothing actionable, so the all-clear applies and nothing is written.

## Clause and invariant text check

Run from the task clone root: `python3 -I -B walk.py afe985fab e0d3ca072` (script below). Input sizes are asserted nonempty first.
Output, exit 0:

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
PASS cand=1 | base REJECTS=0 | degradation row, 10A capped
PASS cand=1 | base REJECTS=0 | degradation row, 10B no snapshot
PASS cand=1 | base REJECTS=0 | Sibling sentence uses four decisions
PASS cand=1 | base REJECTS=0 | signal 10 stays out of defect scoring
candidate pass 19/19; base rejects 19/19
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

The unchanged skill fails this delivery check: 19 required clauses are absent from the base. That rejects missing
implementation text; it is not a claim about what an agent would do. The invariants show Signal 10 did not change Step 2c,
the defect score formula or the frontmatter `description` (953 characters, under 1024).

## Existing suite

`bash test/gh779-radar-ci-health.sh` in a disposable full clone at `e0d3ca072`: `20 pass, 0 fail`, including
`recital counts 10 signals`. HEAD, origin, `core.bare` and local `user.email` were identical before and after. An earlier
run at `c39b5c485` also gave 20/0.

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
 ("degradation row, 10A capped", "`gh` review reads capped or unreadable (signal 10A) | 10A for the uninspected PRs; the 10B justification",1),
 ("degradation row, 10B no snapshot", "No window-start trunk snapshot (signal 10B) | 10B | Everything else, including 10A's measured yield",1),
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
