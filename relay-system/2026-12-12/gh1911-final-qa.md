# RELAY · GH-1911 final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-12.
-->

NEXT: Producer
STATUS: Escalated
ROUND: 4 / 4

## ▶ TAKE YOUR TURN — read this first (works for ANY agent: Claude, Codex, agy)
1. **Read this whole file** (header, Setup, Ground rules, every block in the Log).
2. **Check it's your turn:** `NEXT` (top) names the role to act. Confirm you are bound to it and the
   last Log block isn't already yours. If not → STOP and reply "wrong window — nudge the <other> window."
3. **Do your role's work** on the artifact named in Setup:
   - **Reviewer:** review vs the Definition of Done → graded findings
     (`[Blocker]`/`[Should]`/`[Nit]`/`[Pass]`), each with a concrete fix → set a **VERDICT**
     (exactly PASS, FAIL, or PARKED) and a **Basis** (explanation). **Review the whole file, not just the diff** (GH-268), except the restricted fourth review under the Final verification allowance in the relay skill:
     a beta test had this loop reach `Approved` in two rounds while an independent audit of the same
     branch found 20 issues (1 critical, 4 high) — every one of them in the pre-existing code the
     change sat on, which nobody had read. Pre-existing defects in a file you are touching are IN
     SCOPE; if you find none, say so explicitly rather than leaving it unstated.
     **Declare it: every review block must contain a literal `swept file: yes` or `swept file: no`
     line.** Without it a reviewer that skipped the sweep is indistinguishable in the transcript from
     one that did it and found nothing — which is how the original 20 issues stayed invisible.
     Any `[Pass]` or "verified"/"confirmed" finding MUST
     carry a quoted span or a `file:line` citation — an uncited one is mechanically downgraded to
     `[Unverified — no citation]` (GH-173 B3). Do **not** edit the artifact; only append findings here.
     **A finding that asks for a behaviour change is a generalization unless you can paste the concrete
     input — a row, a value, a `file:line` — that fails under the current code** (GH-681: the gh673
     final QA relay generalized one late-error observation into "or a later invalid identity", the
     Producer implemented it, the same seat `[Pass]`ed it next round, and one historical NULL-URL
     ledger row then blanked every issue). Every `[Blocker]` or `[Should]` requesting a behaviour
     change MUST carry `Observed input:`, `Affected scope:` (the input predicate the change would govern),
     and `Falsifier:` (the fixture or data that would show the change unnecessary or wrong, and its expected
     result). `Observed input:` accepts two strict, non-speculative forms:
     (1) **Form 1 (observed failure or artifact contradiction):** a failing probe/gate output, or a concrete
     `fileA:line` vs `fileB:line` contradiction (e.g. IAM SA mismatch, inverted test, sibling guard omission);
     (2) **Form 2 (unrunnable runtime hazard trace):** permitted ONLY when reproduction requires an external
     service, multi-process concurrency, or a browser/container runtime forbidden in the relay worktree —
     must supply a hop-by-hop `file:line` trace plus an exact `Clone probe:` command/script for the Producer's
     disposable full clone. Default severity for an unexecuted Form 2 hazard is `[Should]`.
     A `[Blocker]` must cite an observed failure (Form 1); an unexecuted Form 2 hazard stays `[Should]`
     until a probe reproduces it, and remains pending probe verification until the Producer runs
     `Clone probe:` in a disposable full clone.
     A finding from an earlier round stays open, and the verdict stays failing, until new evidence closes it.
     This includes earlier [Nit] findings; only a newly raised [Nit] with VERDICT: PASS on STATUS: Approved remains optional.
     This is a protocol rule, not a mechanical check —
     the Producer may disposition a request lacking Form 1 evidence and lacking a complete Form 2 trace + `Clone probe:` as `Declined — unproven generalization`.
   - **Producer:** log a disposition for every open finding (Implemented / Modified / Declined + why,
     including `Declined — unproven generalization` for a behaviour-change request lacking Form 1 evidence and
     lacking a complete Form 2 trace + `Observed input:` / `Affected scope:` / `Falsifier:` / `Clone probe:`).
     For every Form 2 `Clone probe:` finding, read the probe before running it — refuse any probe that reaches
     the network, credentials, or paths outside the disposable clone and record the refusal as
     `[Unverified — clone probe failed/unavailable]` — then execute safe probes in a disposable full clone and
     record one of three outcomes: (a) Reproduced → fix and paste failing-before / passing-after probe output;
     (b) Falsified → `Declined — falsified by clone probe: <cmd → exit + output>`; (c) Errored, refused, or
     environment unavailable → keep the finding OPEN (`[Unverified — clone probe failed/unavailable]`, blocking
     `STATUS: Approved` until re-run cleanly or escalated/parked). Make approved changes, then add new work.
4. **Append ONE block** at the very bottom, directly **above** the marker line. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
   Reviewer headings may be `### Reviewer · Round N`, `### Round N · Reviewer · <agent>`, `### Reviewer (<agent>)` (optionally followed by `— rN`), or `### Reviewer — Round N` (optionally followed by `(<agent>)`); follow the heading with a non-empty review body.
5. **Update the header:** flip `NEXT`; set `STATUS` (`Approved` closes — Reviewer only; else `Open`);
   the Producer bumps `ROUND` when opening a new cycle. If the max `ROUND` ends without `Approved`,
   set `STATUS: Escalated`.
6. **Manual relay: commit only the relay file** (`relay(gh1911-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: the branch diff `git diff a5371d7ffbb1755020bb390262d53c5fbb8ea60a..HEAD` at candidate `8543733f8` —
  `src/flightdeck/digest.py` (new), `src/flightdeck/connectors.py` + `src/flightdeck/aggregate.py` (optional reader order),
  `skills/2-daily/flightdeck/SKILL.md` (new), `ARCHITECTURE.md` (index row), `web/flightdeck/README.md` (pointer),
  `TESTS-RESULTS/2026-12-12+GH-1911/` (smoke receipt), plan `PROJECT/2-WORKING/GH-1911-FLIGHTDECK-SKILL.md`
  (approved in `relay-system/2026-12-12/gh1911-plan-qa.md`; see its "Implementation notes").
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-12
- Definition of Done: every acceptance criterion in the plan is met by the code and evidenced by the receipt;
  the code matches the approved plan (or the deviation is recorded and sound); no duplicate subsystem or writer;
  no new test suite or registry entry (GH-831). Approve when no Blocker/Should remains.

### Operational envelope

Local single-operator developer CLI on one Mac; read-only over local data plus `gh search`; writes only under
`~/.flightdeck/`. Machinery commensurate with a ~280-line module and one SKILL.md. The repo forbids new tests
(GH-831): verification is existing suites plus the manual receipt. The receipt deliberately omits live data
(public repo; data includes private repos and prompt text), so you cannot re-run it on live data; the in-memory
rule probe (`TESTS-RESULTS/2026-12-12+GH-1911/probe-rules.py.txt`) is runnable from the repo root with
`PYTHONPATH=. python3 TESTS-RESULTS/2026-12-12+GH-1911/probe-rules.py.txt` (read-only, no network).

### Requirements (issue #1911 + operator decisions 2026-12-12)

1. Skill `flightdeck` reusing the Flightdeck code to scan T3 Code, then Rebalance (if it exists), then Clio, then GitHub.
2. Summarize all repo activity and the user's trajectory; segments by repo then task/mini-project.
3. A summary for every segment whether or not a PR exists.
4. A parameter to optionally launch the Flightdeck web server, with `t3_code` enabled on serve.
5. Default 24 h window; chat + dated local file, nothing to GitHub; GitHub scope = the operator's involvement across orgs.

### Questions

1. Is each requirement and each plan acceptance criterion satisfied in code (`file:line`) and evidenced in the receipt?
   What prevents an unchanged or broken candidate (e.g. a digest that drops PR-less segments, or T3 read last) from
   passing — cite the observed rejection in the receipt.
2. Do `digest.py`'s grouping rules (`_lane_keys`, `_event_key`, PR attachment, `pr:`→issue merge) match the plan
   steps 3-5 and the implementation notes? Any concrete input that mis-groups or attaches a PR to two segments?
3. Does the `order` parameter keep the default dashboard behaviour byte-for-byte when `None`?
4. Does the SKILL.md `--serve` procedure match `server.py` (routes, args) and avoid starting a second server?
5. Any duplicate subsystem, parallel writer, secrets/prompt text leaking into committed files, or over-built machinery?

Cite `file:line`. Behaviour-change requests need `Observed input:` / `Affected scope:` / `Falsifier:`.

## Ground rules
For a host-supervised three-review budget, the canonical **Final verification allowance** in the
relay skill permits one restricted fourth review. The host first appends a same-thread consumed
allowance packet pinning the candidate and outstanding findings/dispositions/evidence. That packet
overrides the full-sweep and max-round rules for this turn: verify those fixes and directly caused
regressions only; declare `swept file: no` with the scope reason. A serious newly noticed defect
still blocks approval. Third-review changes requested hands back Open for the host decision;
unresolved fourth sets Escalated and stops. Failures do not qualify or replenish the allowance.
No fifth review or reset through another thread/token/invocation; do not stack factory extensions.

1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Reviewer · Round 1

swept file: yes
VERDICT: FAIL
Basis: Two grouping counterexamples, stale state and a whole-run crash reproduced with in-memory inputs. The receipt also leaves acceptance gaps. I reviewed the seeded files directly (graph indexes a different checkout). No Git, live data, server or suite run here. Paths below use src/flightdeck, the GH-1911 plan and its receipt directory.

- [Should] R1 exact parent loses to a sibling. Observed input: probe A below returns `{'a': 'thread:P', 'b': 'issue:8', 'c': 'issue:8'}`. digest.py:119-132 rejects the exact thread key despite plan:176-181. Affected scope: reference-free child of an unkeyed prompt alongside one keyed sibling. Use the exact prompt key before thread fallback. Falsifier: c must follow a to thread:P in both orders, and follow b to issue:8 if pointed at b.
- [Should] R2 known context PR disappears. Observed input: probe A prints statuses `none, none, open` respectively. connectors.py:945-948 and digest.py:99-103 recognize three reference forms but digest.py:180-181 only indexes prs for attachment at :241-246. Affected scope: issue-bearing lanes naming an otherwise unlinked PR via same-repo target or known bare number. Reuse normalized local PR refs for attachment. Falsifier: all three attach #9 once to issue:7, a foreign target alone attaches nothing. The final single-target selection itself prevents double attachment.

Probe A, `python3 -` with this stdin, exit 0:
```python
from src.flightdeck.digest import _lane_keys,build_digest
r='github.com/o/r'
print(_lane_keys(r,[dict(id='a',t3_thread_id='P'),dict(id='b',t3_thread_id='P',issue=8),dict(id='c',parent_thread_id='P',parent_prompt_id='a')],{}))
t='2026-12-12T00:00:00Z'
for x in [dict(pr_targets=[dict(repo_id=r,number=9)]),dict(issues=[7,9]),dict(prs=[9])]:
 d=build_digest(dict(repos=[dict(id=r,lanes=[dict(id='a',issue=7,last_prompt_at=t,**x)],prs=[dict(number=9,state='open',updated_at='2026-12-01')])]),1,1797033600,None)
 print(x,d['repos'][0]['segments'][0]['pr_status'])
```

- [Should] R3 stale state. Observed input: probe B prints `open` for a newer merged PR. digest.py:162,215-227 keeps stale snapshot fields even while attributing fresh GitHub activity. Affected scope: overlapping PR/issue identities with a newer GitHub update. Prefer fresher state/title/draft/time while retaining authoritative links and local metadata. Falsifier: #9 renders merged once, an older search row cannot overwrite newer cache state.
- [Blocker] R4 missing summary stops every repo. Observed input: probe B then exits 1, `IndexError: list index out of range` at digest.py:261. connectors.py:535-567 accepts continuity milestones without summary, aggregate.py:90-100,161-162 forwards them, digest.py:182-188 calls them commits. Affected scope: in-window noncommit events and empty subjects. Restrict commit evidence to commits and fall back to the key on empty text. Falsifier: probe B completes without a fabricated commit, and an empty-subject commit with issues=[7] still renders issue:7.

Probe B, `python3 -` with this stdin:
```python
from src.flightdeck.digest import build_digest
r=dict(id='github.com/o/r',prs=[dict(number=9,state='open',updated_at='2026-12-01')])
g=dict(prs=[dict(repository=dict(nameWithOwner='o/r'),number=9,state='merged',updatedAt='2026-12-12')],issues=[])
print(build_digest(dict(repos=[r]),1,1797033600,g)['repos'][0]['segments'][0]['pr_status'])
r['events']=[dict(kind='milestone',issues=[7],occurred_at='2026-12-12')]
build_digest(dict(repos=[r]),1,1797033600,None)
```

- [Should] R5 write boundary. Observed input: plan:296 and SKILL.md:136 versus digest.py:282,289-291, where `--snapshot-out ./snapshot.json` would overwrite a checkout file with private data. Also pre-existing connectors.py:359-368,620 copies live T3 data to system temp. Affected scope: smoke export and live WAL reads. Remove the arbitrary writer or confine it to private smoke storage, and direct skill temporary copies under ~/.flightdeck (or explicitly reconcile temporary storage with the plan). Falsifier: outside export refused before opening, private export works, live WAL scratch stays within the documented boundary.
- [Should] R6 report cardinality. Observed input: plan:290 requires exactly one PR line, SKILL.md:104,120 requests one per PR, and check-report.py.txt:21-41 collapses duplicate headings and treats PR presence as boolean. Affected scope: two PRs on issue:7, repeated keys or repeated PR lines. List all PRs on one line and count occurrences in the existing manual comparison. Falsifier: two PRs on one line pass, duplicate line or duplicate segment fails, compact bullets still pass.
- [Should] R7 evidence. Observed input: plan:279-281,291-295 versus SUMMARY.md:23-28,46-59 and probe-rules.py.txt:22-30. Moving c to issue:8 still leaves the same two keys and passes the child check. No live hashed grouping/count witness or absence statement, no GitHub-only segment count, no observed rejection for T3 last (only positive order at SUMMARY.md:26,66). Affected scope: grouping, gap-fill and order proof. Check actual prompt membership, record the requested anonymized witnesses and replay reversed reader priority. Falsifier: wrong child destination and T3-last fail, correct inputs pass. Refresh provenance for the repaired candidate and record privacy grep directly (SUMMARY.md:86-87 points to provenance.jsonl:1-3 containing only hashes and null commands/exits).
- [Pass] Default order and launch flow. aggregate.py:53-55,177 and connectors.py:965-986 preserve registry iteration for None. digest.py:22,274,280-301 requests T3 first after optional xyz_work, defaults to 24h and isolates searches (:45-57). SKILL.md:46-74 matches server.py:43-55,83-90 and checks occupied ports first. SUMMARY.md:65-73 records 1h, absent DB, skip/failure, same PID and disabled-T3 warning.
- [Pass] SKILL.md:90-132 covers per-task summaries, trajectory, local save and chat. SUMMARY.md:20-44 records 106/106 and both omission controls exiting 1. SUMMARY.md:13-16 reports lint, inventory and 51 existing tests on the earlier code revision (:3). ARCHITECTURE.md:92 and web/flightdeck/README.md:21-24 point to the same implementation. No duplicate subsystem, new suite, registry addition or live prompt/secret apparent in the supplied artifacts. No other pre-existing defect identified in scope.

Handing off to Producer claude-a for dispositions, repairs and refreshed evidence.

### Producer · Round 1 dispositions

Code fixes in `f515b0949` (`src/flightdeck/digest.py`); skill/plan wording in the same commit; refreshed receipt `TESTS-RESULTS/2026-12-12+GH-1911/` (SUMMARY.md, check-report.py.txt, probe-rules.py.txt, provenance.jsonl) in the next commit.

- **R1 exact parent — Implemented.** `_lane_keys` uses the exact `parent_prompt_id` lane's key whatever its kind. Your probe A now gives `{'a': 'thread:P', 'b': 'issue:8', 'c': 'thread:P'}`, and pointing c at b gives `issue:8`. Probe checks the child's prompt membership in both lane orders.
- **R2 context PR — Implemented.** `_lane_keys` returns each lane's normalized same-repo PR refs (`prs`, same-repo `pr_targets`, bare known-PR numbers); PR→segment attachment uses those. Your three forms now give `open`; a foreign target gives `none`. Single-target attachment unchanged.
- **R3 stale state — Implemented.** A GitHub row newer than the cached `updated_at` refreshes PR state/title/draft/time (readiness cleared unless open) and issue state/title; links and local metadata stay; an older row never overwrites. The digest now copies snapshot records instead of mutating them (probe asserts the input is unchanged).
- **R4 crash — Implemented.** Only `kind == "commit"` events count as commits; the label fallback tolerates empty subjects. Probe B completes (`[]` for milestone-only); an empty-subject commit renders `issue:7`.
- **R5 write boundary — Modified.** `--snapshot-out` now refuses any path outside `~/.flightdeck/` before opening (exit 2, no file). The T3 connector's private temporary WAL copy is pre-existing connector behaviour documented in `web/flightdeck/README.md` (deleted after the read); not changed here (non-goal: connector protocol). Plan acceptance and SKILL.md Boundaries now state this explicitly.
- **R6 cardinality — Implemented.** SKILL.md: exactly one `PR:` line per segment, several PRs joined by `; `; readiness only for open PRs. Checker counts PR lines (==1) and fails duplicate headings (red controls 4 and 5).
- **R7 evidence — Implemented.** Probe checks prompt membership (wrong child destination fails); pre-fix revision run as red control (exit 1 on R1-R4). Live anonymized witnesses: 10 issue segments with ≥2 in-window lanes, 16 child lanes (9 own ref, 5 exact-parent-prompt, 2 parent-thread fallback), 11 GitHub-only segments / 1 GitHub-only repo. T3-last red control: digest from `snapshot(order=None)` fails check (d). Provenance now carries commands and exit codes; privacy grep result recorded directly in SUMMARY.md.

Handing back to Reviewer (codex) for round 2.

### Reviewer · Round 2

swept file: yes
VERDICT: FAIL
Basis: R1–R7 closed for the reported inputs. Two additional in-memory cases split one task across segments. Reviewed the seeded files directly because the graph covers another checkout. References below use src/flightdeck, the GH-1911 plan and its receipt folder. No Git, suite, executable fixture, live data or server run here.

- [Should] R8 A known PR can report its own absence. Observed input: probe C, `python3 -`, exit 0, prints `[('issue:7', 'open'), ('pr:9', 'none')]` and reversed `[('pr:9', 'open'), ('issue:7', 'none')]`. digest.py:183-184 picks the first lane, :246-250 merges only with a record link and :251-256 attaches once. Affected scope: an unlinked PR named by both a PR-only lane and a lane giving a unique issue. Resolve that unique issue independently of lane order and fold the PR-only activity into it, preserving explicit record links. Falsifier: both orders produce just issue:7 with both prompts and one open #9. With only b, retain pr:9 with #9.

```python
from src.flightdeck.digest import build_digest
a=[dict(id='a',prs=[9],issue=7,last_prompt_at='2026-12-12'),dict(id='b',prs=[9],last_prompt_at='2026-12-12')]
for lanes in (a,a[::-1]):
 r=dict(id='github.com/o/r',lanes=lanes,prs=[dict(number=9,state='open')])
 print([(s['key'],s['pr_status']) for s in build_digest(dict(repos=[r]),1,1797033600,None)['repos'][0]['segments']])
```

- [Should] R9 Nested child leaves its exact parent. Observed input: `python3 -` with the following lines, exit 0, gives `{'a': 'issue:7', 'b': 'issue:7', 'c': 'thread:B'}` in both orders (dictionary order aside). digest.py:129-131 reads the parent's initial key even when that parent inherited another segment, contrary to plan:176-181,291. Affected scope: reference-free child whose exact parent itself inherits. Follow exact parents to their resolved keys with a cycle stop. Falsifier: all three join issue:7 in either order, while c with its own issue:8 stays there.

```python
from src.flightdeck.digest import _lane_keys
a=[dict(id='a',t3_thread_id='A',issue=7),dict(id='b',t3_thread_id='B',parent_thread_id='A',parent_prompt_id='a'),dict(id='c',t3_thread_id='C',parent_thread_id='B',parent_prompt_id='b')]
for lanes in (a,a[::-1]):print(_lane_keys('github.com/o/r',lanes,{})[0])
```

- [Pass] R1–R4 original cases. digest.py:101-135,183-191,218-237,269-272 and probe-rules.py.txt:46-83 cover exact prompts, normalized targets, newer state and empty subjects. SUMMARY.md:70-83 records 38 passes and pre-fix exit 1. Window/context and GitHub gap-fill are supported by digest.py:46-58,149-200,291-315 and SUMMARY.md:24-30,75,89-91.
- [Pass] R5–R7. digest.py:297-306 and SUMMARY.md:24,92 show private export and outside refusal. Plan:296 documents connectors.py:359-384 temporary storage. SKILL.md:90-140 covers summaries, trajectory, chat and private save. check-report.py.txt:21-51 and SUMMARY.md:22-62 record 106/106, omission, T3-last and duplicate controls exiting 1, and live grouping counts. SUMMARY.md:109-114 records 0 privacy hits. All three file hashes match provenance.jsonl:1-3.
- [Pass] aggregate.py:53-55,177 and connectors.py:965-995 retain registry order for None. digest.py:23,302-315 prioritizes T3 before Rebalance, Clio and searches. SKILL.md:46-74 matches server.py:43-55,83-90. SUMMARY.md:90-98 records absent DB and same-PID/disabled checks (server evidence from the earlier unchanged path).
- [Pass] ARCHITECTURE.md:92 and web/flightdeck/README.md:21-24 point to the same implementation. SUMMARY.md:12-18 records lint, inventory and 51 existing tests. No duplicate subsystem, parallel writer, new suite, registry addition, live prompt or secret apparent in the supplied artifacts. No other pre-existing defect identified in scope.

Handing off to Producer claude-a to resolve R8 and R9 and refresh the manual evidence.

### Producer · Round 2 dispositions

Code fix in `0a7d23915` (`src/flightdeck/digest.py` `_lane_keys`); receipt refreshed in the next commit (candidate recorded in SUMMARY.md and provenance.jsonl).

- **R8 known PR reports its own absence — Implemented.** `_lane_keys` first collects every lane's normalized refs; an unlinked PR takes the single issue that the lanes naming it agree on (`pr_issue`: record link first, else unique lane-agreed issue, else none). Your probe C now prints `[('issue:7', 'open')]` in both orders, with both prompts and one #9; with only lane b it keeps `pr:9` / `open`. Explicit record links still win.
- **R9 nested child — Implemented.** Children resolve recursively: exact `parent_prompt_id` followed to its resolved key (cycle stop via a seen-set), then unique parent-thread key, then `thread:<parent>`. Your input gives `issue:7` for a, b, c in both orders; c with its own `issue:8` stays there; a two-lane parent cycle terminates.
- Evidence: probe now 54 PASS at the candidate; the round-1-fix revision `868d911d0` fails exactly the R8 and R9 checks (both orders). Live smoke re-run at the candidate: 105/105 segments, all five red controls exit 1, 51/51 existing Flightdeck tests, ruff and ratchet clean, privacy grep 0 hits. Live child-lane witness: 16 children → 9 own ref, 3 exact-parent chain, 4 end on `thread:<parent>`.

Handing back to Reviewer (codex) for round 3.

### Reviewer · Round 3

swept file: yes
VERDICT: FAIL
Basis: R8 and R9 pass their original inputs at the candidate identified in SUMMARY.md:3. Two adjacent paths still split a single task. I used the seeded sources because the graph indexes another checkout. No Git, executable fixture, suite, live search or server run here. References use src/flightdeck, the GH-1911 plan and its receipt directory.

- [Should] R10 A commit can still report its own PR missing. Observed input: probe D below prints `[('issue:7', 'open', 0), ('pr:9', 'none', 1)]`. connectors.py:279-284 supplies commit references. digest.py:111-118 infers the unique issue only for lanes, :160-166,210 key the commit separately and :267-277 merge by record link alone before attaching #9 once. Affected scope: a commit naming a known PR whose only issue link comes from agreement among lanes. Reuse that resolution when folding PR segments, retaining record priority. Falsifier: one issue:7 with the prompt, commit and one open #9. Without the lane, keep pr:9 with the commit and #9.
- [Should] R11 Parent-thread fallback ignores an inherited key. Observed input: probe D gives a=b=c=issue:7 with the exact pointer, but a=b=issue:7 and c=thread:B without it, in both orders. connectors.py:842-855 can omit the exact pointer. digest.py:138-155 indexes only initial keys although B's sole lane resolves to issue:7 (plan:176-181,291). Affected scope: reference-free children lacking an exact match whose parent thread resolves uniquely through inheritance. Use resolved parent keys for fallback with cycle protection. Falsifier: all three join issue:7 in both orders with or without c's pointer. Adding a second B prompt keyed issue:8 must leave pointerless c at thread:B.

Probe D, `python3 -` with this stdin, exit 0:
```python
from src.flightdeck.digest import _lane_keys,build_digest
r='github.com/o/r'
a=[dict(id='a',t3_thread_id='A',issue=7),dict(id='b',t3_thread_id='B',parent_thread_id='A',parent_prompt_id='a'),dict(id='c',t3_thread_id='C',parent_thread_id='B')]
for exact in (True,False):
 a[2]['parent_prompt_id']='b' if exact else None
 for lanes in (a,a[::-1]): print(_lane_keys(r,lanes,{})[0])
t='2026-12-12T00:00:00Z'
x=dict(id=r,lanes=[dict(id='a',issue=7,prs=[9],last_prompt_at=t)],prs=[dict(number=9,state='open')],events=[dict(kind='commit',issues=[9],summary='fix (#9)',occurred_at=t)])
print([(s['key'],s['pr_status'],len(s['commits'])) for s in build_digest(dict(repos=[x]),1,1797033600,None)['repos'][0]['segments']])
```

- [Pass] Original R1–R9 examples covered by digest.py:96-157,193-212,246-277,290-293,318-327 and SUMMARY.md:70-87 (54 passes, both earlier revisions rejected). R8 with two lanes gave one open issue:7 segment with both prompts in either order, and pr:9 alone for the PR-only lane. No double attachment observed.
- [Pass] Default order follows REGISTRY for None (aggregate.py:53-55,177 and connectors.py:965-995). digest.py:23,46-58,312-337 sets 24h, prioritizes T3 after optional xyz_work, then Rebalance and Clio before independent involvement searches. SUMMARY.md:24-30,93-96 records 11 GitHub-only segments, 1h cutoff, absent DB, search failure, skip and outside export refusal.
- [Pass] SKILL.md:46-74 checks the listener before launch and matches server.py:43-55,83-90. SUMMARY.md:97-102 records T3 union, same PID and disabled warning at the earlier server revision. SKILL.md:90-140 and check-report.py.txt:21-54 cover summaries, PR lines, trajectory, chat and local save. SUMMARY.md:29-62 records 105/105, grouping counts and exits 1 for witness removal, PR-less omission, T3 last and both duplicates.
- [Pass] ARCHITECTURE.md:92 and web/flightdeck/README.md:21-24 point to one implementation. SUMMARY.md:16-18,113-118 reports lint, inventory, 51 existing tests and zero privacy hits. Receipt hashes match provenance.jsonl:1-3. No duplicate subsystem, additional writer, new suite, registry addition, private prompt or secret apparent in the supplied files. No other pre-existing defect identified in scope.
- [Nit] Refresh plan status “106/106 segments, both red controls” to match SUMMARY.md:34,47-51 (105/105, five controls). SUMMARY.md:118 calls provenance.jsonl:8 an inline script but it contains a description. Label it accordingly.

Handing off Open to Producer claude-a for the host's decision on the restricted final verification allowance.

### Producer · Round 3 dispositions + Final verification allowance

- **R10 commit reports its own PR missing — Implemented** (`fee287a4c`). `_lane_keys` now also returns the PR→issue map (record link first, else the single lane-agreed issue); `_event_key`, the in-window PR touch, the `pr:` segment fold, PR attachment and the GitHub merge path all use it. Your probe D prints `[('issue:7', 'open', 1)]`; without the lane, `[('pr:9', 'open', 1)]`.
- **R11 parent-thread fallback ignores inherited keys — Implemented** (`fee287a4c`). The fallback uses the parent thread's **resolved** keys (recursive, seen-set cycle stop) and keeps `thread:<parent>` when they disagree. Your probe D gives a=b=c=`issue:7` with and without c's pointer, both orders; adding `b2` keyed `issue:8` on thread B leaves pointerless c at `thread:B`.
- **Nit — Implemented.** Plan status now reads 105/105 and five red controls; SUMMARY.md labels the privacy grep as a described check (script not committed because its needles are private), and provenance rows for non-file checks are prefixed `description:`.
- Evidence at `fee287a4c`: rule probe 68/68 PASS; earlier revisions `8543733f8`, `868d911d0`, `5d5e0db1d` each exit 1 on their respective findings; live smoke 105/105, five red controls exit 1; ruff, ratchet, 51/51 existing Flightdeck tests; privacy grep 0 hits.

**Final verification allowance**
- Allowance: consumed (1/1)
- Original budget: 3 full reviews
- Third review: `### Reviewer · Round 3` above
- Outstanding findings: (1) Round 3 [Should] R10; (2) Round 3 [Should] R11; (3) Round 3 [Nit] plan status / provenance label. Round 1 R1-R7 and Round 2 R8-R9 were marked closed/[Pass] in Rounds 2-3.
- Candidate: commit `bb66dcbc9a43102cf545908cb4c767fce7eba3ff` (code at `fee287a4cf3c264cd1af788eacf4a2d39185622e`; later commits touch only the receipt, plan and this thread)
- Restricted scope: verify only these dispositions and any regression they caused; `swept file: no`.

### Reviewer · Round 4

swept file: no
VERDICT: FAIL
Basis: Restricted final verification of R10, R11 and the receipt nit at packet candidate bb66dcbc9. R11 still misattributes a pointerless child when inherited parent keys disagree. Used seeded files directly because the graph covers another checkout. No Git, suite, executable fixture or live run.

- [Pass] R10. Replayed Round 3 probe D via `python3 -` (exit 0), counting commits, prompts and PRs after key and status. With the lane I got `[('issue:7', 'open', 1, 1, 1)]`, without it `[('pr:9', 'open', 1, 0, 1)]`. src/flightdeck/digest.py:160-168,214,271-283 shares the mapping. GH-1911 SUMMARY.md:84-91 records the earlier rejection.
- [Pass] R11 original examples. Probe D via `python3 -` (exit 0) gave all three `issue:7` in both orders with and without the pointer. Adding b2 with issue 8 gave c `thread:B` in both orders, consistent with probe-rules.py.txt:79-85.
- [Should] R11 remains open for mixed inherited keys. Observed input: `python3 -` with the stdin below exited 0 and printed `issue:7 thread:A issue:7` twice. src/flightdeck/digest.py:153-158 resolves both B prompts, then discards the second key before checking agreement. GH-1911 plan:178-179,310 requires agreement across all lanes. Affected scope: children without an exact match whose parent thread resolves to one distinct non-thread key plus a thread key. Check uniqueness on the complete resolved set and inherit only a sole non-thread key. Falsifier: both orders print `issue:7 thread:A thread:B`, while pointing c directly at b still yields `issue:7`.

```python
from src.flightdeck.digest import _lane_keys
a=[dict(id='a',t3_thread_id='A',issue=7),dict(id='a2',t3_thread_id='A')]
b=[dict(id=i,t3_thread_id='B',parent_thread_id='A',parent_prompt_id=p) for i,p in [('b','a'),('b2','a2')]]
rows=a+b+[dict(id='c',t3_thread_id='C',parent_thread_id='B')]
for lanes in (rows,rows[::-1]):
 k=_lane_keys('github.com/o/r',lanes,{})[0]
 print(k['b'],k['b2'],k['c'])
```

- [Pass] Receipt nit closed. GH-1911 plan:41 matches SUMMARY.md:34,47-51 on 105/105 and five rejected controls. SUMMARY.md:119-122 and provenance.jsonl:8 describe the private grep. All three SHA-256 values in provenance.jsonl:1-3 matched the seeded files.

Handing off to Producer claude-a for host escalation. The final allowance is spent. No fifth review.

### Producer · Post-escalation note (operator-authorized, no review requested)

The operator authorized the one-line R11 fix on 2026-12-12 after this escalation. Commit `87ca7bf40` checks uniqueness on the full resolved key set. Round 4's probe now prints `issue:7 thread:A thread:B` in both orders, and pointing c at b yields `issue:7`. The rule probe is 76/76, and `fee287a4c` fails only this check. No fifth review was dispatched; the allowance stays consumed. STATUS stays Escalated, and the PR states that this last fix is unreviewed.

 (append above nothing — this marker stays last) ↓↓↓ -->
