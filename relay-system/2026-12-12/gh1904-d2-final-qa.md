# RELAY · GH-1904 Delivery 2 final QA: --plan --publish
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-12.
-->

NEXT: Producer
STATUS: Approved
ROUND: 2 / 6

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
6. **Manual relay: commit only the relay file** (`relay(gh1904-d2-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `skills/2-daily/merge-cleanup/scripts/merge_plan.py`, `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`, `skills/2-daily/merge-prepare/SKILL.md`, `skills/2-daily/merge-cleanup/SKILL.md`, `TESTS-RESULTS/2026-12-12+GH-1904-publish/check_publish.py`, `TESTS-RESULTS/2026-12-12+GH-1904-publish/gh_stub.py`, `TESTS-RESULTS/2026-12-12+GH-1904-publish/README.md`
- Scope within them: the Delivery 2 diff `624ac40bd..HEAD` (in merge_plan.py the Delivery 2 section at the end and the published banner; in merge_cleanup.py PublishError, _plan_read, _plan_write, publish_plan, run_plan, the --publish and --plan-issue flags, and the integration_sha lines in build_plan).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-12
- Definition of Done: the code does what the approved Delivery 2 plan says. See "Review brief".

### Review brief

**Step 1 (paraphrase first).** From the plan's **Delivery 2** section alone, write 2–5 sentences each under
**What this proposes** and **How the existing system works, per this document**, and a short **What it's not**.

**Step 2 (source-backed).** The plan was approved in `relay-system/2026-12-12/gh1904-d2-plan-qa.md`; its
"Operator decisions" table is the operator's and not open to review. Grade the code against plan steps 1–7.

**Envelope.** An operator CLI run once a day per repository, writing one GitHub issue. Commensurate
complexity; no new test files or suites (GH-831); the manual checks in `TESTS-RESULTS/2026-12-12+GH-1904-publish/`
are the evidence (26/26; live smoke created #1918, then reported unchanged). The operator asked that reviews
converge: raise defects with a concrete input, not polish. Read-only probes only; no suites in the worktree.

**Questions.**
1. Does `publish_plan` implement steps 1–4 as written? Give the input for any path that edits when nothing
   changed, misses a change, writes on a refused layout, creates a second issue, or closes the wrong issue.
2. Can `_HISTORY`, `_UPDATED` or `_TASK` in `merge_plan.py` mis-match on realistic bodies (a hand-written
   issue, a caller section that contains "### " headings or "Updated: " lines)?
3. Is stdout ever polluted or left swapped in `run_plan` with `--publish`?
4. For P1–P12 in `check_publish.py`, which assertion would a do-nothing or wrong implementation still pass?
5. Do the two `SKILL.md` texts match what the code does?

Cite `file:line` for every claim about the code.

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

**What this proposes**

A daily run finds or creates one standing issue and preserves the original body when adopting a handwritten plan. It updates the generated checklist and comments on changes, skipping unchanged runs. Multiple matches require an operator choice before superseded issues close (plan:274–327).

**How the existing system works, per this document**

Delivery 1 prints a plan with pins and keyed groups. Grouping already includes held-back verdicts when eligible, and the batch recorder already uses delimited Markdown. The publisher needs an integration SHA and must keep retry diagnostics off stdout (plan:262–270).

**What it's not**

Scheduling, redeployment and oversized-body recovery are excluded (plan:342–345).

swept file: yes

Whole-file AST and text sweep of the seven artifacts, with targeted source reads for Delivery 2 and its callers. The worktree was unindexed. The pre-existing group formatter contributes to F1. No other pre-existing defect found in the reviewed path. Plan references are to GH-1904-MERGE-PLAN-MODE.md.

VERDICT: FAIL

Basis: Identical grouped queues can produce daily edits and publish local paths. The checklist also violates pinned-first order.

Read-only probe from `skills/2-daily/merge-cleanup/scripts`, exit 0:

```sh
python3 -B <<'PY'
import merge_plan as m
p=dict(integration='dev',integration_sha='f'*40,notes=[],pins=[dict(pr=2,sha='b'*40)],rows=[dict(pr=n,head=h*40,title='x',verdict=v,reasons=['reason'],facts=m.review_facts('',None),ci='pass',hard_deps=[]) for n,h,v in [(1,'a','NOT READY'),(2,'b','READY')]])
def block(d):
 return m.plan_block(dict(p,proposal_text='  dry run: merge_cleanup.py --primary /tmp/merge-plan-x-'+d+' --prs 1,2'),d,'First published plan',[])
a,b=map(block,['2026-12-12','2026-12-13'])
print(m.parse_snapshot(a)==m.parse_snapshot(b),m.comparable(a)==m.comparable(b))
print([x[:9] for x in a.splitlines() if x.startswith('- [ ]')])
print(m.checklist('- [x]\nSee #42 for context'),m.updated_date(a.replace('\n','\r\n')))
PY
```

Output: `True False`, `['- [ ] #1 ', '- [ ] #2 ']`, `{42: True} the last plan`.

- [Blocker] F1 — Steps 3–5. Observed input: Same snapshot, different comparable blocks above. merge-prepare/SKILL.md:45–47 changes clone path daily. merge_cleanup.py:3557–3572,3742–3743 embeds it in both commands, merge_plan.py:249,387 publishes it and merge_cleanup.py:3852–3864 edits and comments. Affected scope: any proposed group across fresh paths. Render stable commands with a clone placeholder for the issue only, keeping local paths off GitHub and removing the embedded “nothing was written” (merge_cleanup.py:3558). Falsifier: two dated clones with the same nonempty group must yield identical comparable blocks and zero second-run writes. Changing a member head must still edit.
- [Should] F2 — Step 5. Observed input: probe lists unpinned #1 before pinned #2. merge_cleanup.py:3703–3706,3721–3729 keeps all rows in sorter order. merge_plan.py:376–386 only annotates membership, contrary to plan:329–330. Affected scope: a non-pin preceding a pin. Emit checklist pins in pin order followed by remaining rows in sequence order. Falsifier: expect #2 then #1 here, each once, with original order retained for zero pins.
- [Should] F3 — Step 2. Observed input: the probe's empty checked item consumes the next paragraph's #42 because `\s` after the checkbox accepts a newline (merge_plan.py:267,326–328). This can report a false tick or trigger a state lookup (merge_cleanup.py:3867–3868). Affected scope: hand-written adoption with a bare checkbox preceding unrelated references. Use horizontal whitespace within a single line. Falsifier: expect {} above and {42: True} for `- [x] #42`.
- [Should] F4 — Step 3. Observed input: CRLF version of the identical block returns “the last plan” above. The carriage return defeats the date anchor and first-history newline (merge_plan.py:265–266,321–323,392–394), causing a spurious edit at merge_cleanup.py:3852–3860. Affected scope: marked blocks saved with CRLF. Normalize line endings for comparison and date extraction only. Falsifier: LF and CRLF copies compare equal with date 2026-12-12, a changed checkbox still differs, caller bytes survive.
- [Pass] Steps 1–4 otherwise. Three capped reads, batch exclusion, validated choice, damaged-target refusal before writes, archive before adoption edit and non-target closes follow plan:274–327 (merge_cleanup.py:3753–3800,3802–3813,3831–3852,3869–3890, merge_plan.py:273–297). Caller headings and dates outside markers never enter comparison (merge_cleanup.py:3847–3852). No duplicate create or wrong close found in the specified single-run envelope.
- [Pass] Step 6. Both swaps restore stdout in finally, including on exceptions. The document flushes before publication and GitHub output is captured (merge_cleanup.py:98–102,3897–3913,4383–4386). The live stdout banner describes the pre-write document (live-run1.md:1), distinct from the issue banner (merge_plan.py:227–228,387).
- [Should] F5 — Step 7. Observed input: merge-prepare/SKILL.md:7–8 and merge-cleanup/SKILL.md:386 claim only one issue is written. Creation/adoption force-writes a repository label and choosing #51 also closes #50 (merge_cleanup.py:3833–3836,3870–3875,3882–3886, check_publish.py:223–233). Affected scope: descriptions of publication side effects. Name label creation/update and supersession there. Falsifier: those summaries should predict both writes for adoption with a second candidate. The detailed choice, unattended stop, caller edits and CLI list agree (merge-prepare/SKILL.md:48–69,109–119, merge-cleanup/SKILL.md:389,859).
- [Should] F6 — Manual evidence. Observed input: plan:356–357,363,365 vs check_publish.py:142–156,243–258,273–279. P2 reuses the same date/path, P3 accepts any “Merge plan 20” title and never checks a group key, P9 splits 20 and 15 noise titles across separate filtered searches (gh_stub.py:74–79), and P11 fails before persistence with no replay (gh_stub.py:93–103). Affected scope: P2/P3/P9/P11 evidence. Exercise a dated grouped replay, assert today's title and stable nonempty key, put 31 newer matches in one search, and replay after a persisted create error in the existing manual checks. Falsifier: date-sensitive writes, head-derived keys, a default-limit title search and duplicate creation on replay must each turn their row red.
- [Nit] Other assertion limits in check_publish.py: P1 checks only ASK and #1 (136–139), P4c accepts a failed no-write replay (170–171), P5 accepts wrong integration SHAs (183–184), P6 accepts an archive reduced to “## Waves” (194–198), P8 accepts missing candidate dates (228–229), P10 ignores exit codes (263–269), P12 accepts silent success without a document (297–299). Check those values when revisiting the manual evidence. P7 requires refusal, issue number and zero writes for all three layouts (211–219).
- [Unverified — needs clone run] No suite or executable fixture run here. The supplied check-output.txt:1,49 reports 26/26 at 2dd0e79cb and live-run1.stderr.txt:1 / live-run2.stderr.txt:1 record create then unchanged for #1918. P14 is deferred in README.md:36.

Handing off to Producer (claude-a) to disposition F1–F6 and the assertion note, then return with evidence.

### Producer · Round 2

`check_publish.py` now reports 32/32 (`TESTS-RESULTS/2026-12-12+GH-1904-publish/check-output.txt`). Dispositions:

- **F1 [Blocker] daily clone path in the published block — Implemented.** `build_plan` records `primary`; `plan_block` replaces it (shell-quoted and raw) with `<clone>` in the published "Plan facts" and drops the proposal's "; nothing was written." Witness "P2 grouped replay from another dated clone writes nothing": a real group (`key: pr71-pr72`) published from `merge-plan-origin-2026-12-12` and re-run from `…-12-13` gives zero writes and the body has `<clone>`, no local path; "P3 a group member's head moves" still edits once with the same key.
- **F2 [Should] pinned-first checklist — Implemented.** Pins first in pin order, then the remaining rows in sequence order (`plan_block`). Witness "pinned PRs first in the checklist": your probe gives `#2, #1`; with zero pins `#1, #2`.
- **F3 [Should] checkbox match crossing lines — Implemented.** `_TASK` uses horizontal whitespace and `[^\n]` only. Witness: `- [x]\nSee #42` → `{}`, `- [x] #42` → `{42: True}`.
- **F4 [Should] CRLF — Implemented.** `comparable` and `updated_date` normalise line endings; caller bytes are untouched. Witness: CRLF copy compares equal, date `2026-12-12`, a changed verdict still differs.
- **F5 [Should] side effects in the summaries — Implemented.** Both `SKILL.md` texts now name the label and the superseded-issue closes.
- **F6 [Should] evidence — Implemented.** P2 grouped dated replay (above); P1/P3 assert the exact title `Merge plan <today> - origin`; P9 puts 35 newer matches in one search (all "Daily 8 AM merge plan automation") plus 3 "Post-merge sequence QA" titles; P11 adds a create that persists then reports failure, and the replay creates nothing.
- **Nit — Implemented:** P1 all six caller headings, all three rows and no local path; P4c exit 0 and "unchanged"; P5 the exact old → new integration SHAs; P6 the whole archived body; P8 both candidate dates; P10 both exit codes; P12 the document on stdout.

Handing off to Reviewer (codex): round 2.

### Reviewer · Round 2

**What this proposes**

One daily command maintains a standing issue. It preserves the old handwritten plan in a comment on adoption and replaces only the generated block thereafter. An operator selects the survivor when several issues qualify (plan:247–260,306–327).

**How the existing system works, per this document**

Delivery 1 already prints the queue, pins and keyed groups. Batch records provide the marker pattern. Reads can retry, and the existing logger uses stdout (plan:262–270).

**What it's not**

Scheduling, redeployment or oversized-body recovery (plan:342–345). Plan citations refer to GH-1904-MERGE-PLAN-MODE.md.

swept file: yes

Whole-file AST and text sweep of all seven artifacts with direct reads of the Delivery 2 paths and callers. No graph index for this worktree. No additional pre-existing defect found in scope.

VERDICT: PASS

Basis: F1–F6 and the prior Nit are closed. The grouped replay changes clone names on the same clock day. I separately varied the actual rendered dates and checked that a checkbox edit still changes the comparison.

Read-only probe from `skills/2-daily/merge-cleanup/scripts`, exit 0:

```sh
python3 -B <<'PY'
import merge_plan as m, shlex
def block(day):
 path="/tmp/A B/clone-"+day
 p=dict(primary=path,integration="dev",integration_sha="f"*40,notes=[],pins=[dict(pr=2,sha="b"*40)],rows=[dict(pr=n,head=h*40,title="x",verdict=v,reasons=["r"],facts=m.review_facts("",None),ci="pass",hard_deps=[]) for n,h,v in [(1,"a","NOT READY"),(2,"b","READY")]],proposal_text="--primary "+shlex.quote(path))
 return m.plan_block(p,day,"First published plan",[])
a,b=map(block,["2026-12-12","2026-12-13"])
tail="\r\n### Changes since Monday\r\nUpdated: 2000-01-01"
old=a.replace("\n","\r\n")+tail
c=m.comparable
print(c(m.block_of(old))==c(b),c(a)!=c(b.replace("[ ]","[x]")),m.updated_date(old),m.splice(old,b)==b+tail,"/tmp/" in b)
print([x.split()[3] for x in b.splitlines() if x.startswith("- [ ]")],m.checklist("- [x]\nSee #42"),m.checklist("- [x] #42"))
PY
```

Output: `True True 2026-12-12 True False` and `['#2', '#1'] {} {42: True}`.

- [Pass] Steps 1–4. Capped discovery, batch exclusion, choice validation and target layout checks precede writes. Adoption archives first. Only other candidates close, even on an unchanged choice. No duplicate create, wrong close or refused-layout write found in the stated envelope (merge_cleanup.py:3754–3806,3812–3814,3832–3888, merge_plan.py:274–298).
- [Pass] F1–F4, steps 2–5. The probe shows stable quoted paths across dates, pins first, single-line tasks and CRLF equivalence. Caller headings and dates stay outside comparison and survive replacement. Unknown integration still forces an update (merge_cleanup.py:3698–3700,3726–3729,3848–3861, merge_plan.py:266–268,292–298,322–329,341–342,375–401).
- [Pass] Step 6. Both stdout swaps restore in finally. The document flushes before publication and child output is captured. Both flag dependencies are enforced (merge_cleanup.py:98–102,3898–3914,4384–4387).
- [Pass] F5, step 7. Both summaries now include label writes and supersession. The choice, unattended stop, rulings, changed sections and CLI list match publication (merge-prepare/SKILL.md:4–10,46–72,110–120, merge-cleanup/SKILL.md:386–390,860, merge_cleanup.py:3806–3812,3834–3838,3871–3887).
- [Pass] F6 and prior Nit. The revised checks cover the named title, path, key, search depth and persisted-create failures (check_publish.py:156–199,291–307,322–335, gh_stub.py:74–79,101–104). The other requested values are asserted at check_publish.py:156–162,215–216,225–231,241–246,276–277,317–319,355–356. P7 still requires exit 2, #44 and no writes (259–267).
- [Nit] Optional evidence limits. P3 could keep yesterday's title undetected because P1 already sets today's title. Seed an old title before moving the head. P4b checks the checklist annotation alone, so also check the printed pin command. P11's failed-comment case accepts a truncated delta after “#1 head moved”, so compare both SHA prefixes (check_publish.py:161,189–200,211–213,340–343).
- [Unverified — needs clone run] No suite or executable fixture run here. Supplied evidence reports 32/32 at abb20c0c9 (check-output.txt:1,57). README.md:36–37 describes the live smoke and separate PR gates. Approval does not certify those gates.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-13T02:04:45Z
task: RELAY-gh1904-d2-final-qa
reviewer: codex
status: Approved
reviewed-head: e3209fb8a86fbb4c4f993af5742b17b0874d638b
added-range: 20488+4480
added-sha256: c719af3cf2e6094b08922684ca872d03618aa2d37bc7cdd2403704fe4763514e
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
