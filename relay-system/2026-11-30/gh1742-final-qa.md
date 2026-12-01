# RELAY · GH-1742 final QA (/anti-stall router skill)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-30.
-->

NEXT: Producer
STATUS: Escalated
ROUND: 3 / 3

## ▶ TAKE YOUR TURN — read this first (works for ANY agent: Claude, Codex, agy)
1. **Read this whole file** (header, Setup, Ground rules, every block in the Log).
2. **Check it's your turn:** `NEXT` (top) names the role to act. Confirm you are bound to it and the
   last Log block isn't already yours. If not → STOP and reply "wrong window — nudge the <other> window."
3. **Do your role's work** on the artifact named in Setup:
   - **Reviewer:** review vs the Definition of Done → graded findings
     (`[Blocker]`/`[Should]`/`[Nit]`/`[Pass]`), each with a concrete fix → set a **VERDICT**
     (exactly PASS, FAIL, or PARKED) and a **Basis** (explanation). **Review the whole file, not just the diff** (GH-268):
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
6. **Manual relay: commit only the relay file** (`relay(gh1742-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/SKILL.md** — the read-only path that
  `relay-drive.sh --artifact-file skills/1-hourly/anti-stall/SKILL.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-11-30
- Definition of Done: every acceptance item of issue #1742 section 4 is met by the committed change, the text matches
  the plan approved in plan QA, and the recorded checks substantiate the claims. Graded against commensurate complexity.

### What to review
The committed implementation on this branch, `git diff 4065b33e9..HEAD` (base is `development` at `4065b33e9`):
- the new skill (the artifact above; its repository path is skills/1-hourly/anti-stall/SKILL.md) and the one added
  row in ARCHITECTURE.md;
- the plan and its per-issue acceptance map, PROJECT/2-WORKING/GH-1742-ANTI-STALL-SKILL.md, approved in the plan QA
  thread next to this file (gh1742-plan-qa.md, three rounds, attested Approved);
- the approved scope, gh1742-requirements.md next to this file (verbatim issue #1742 body and first comment);
- the evidence folder TESTS-RESULTS/2026-11-30+GH-1742 (SUMMARY.md, manual-checks.log, replay.md, its two replay logs,
  smoke-run.log, provenance.jsonl);
- the owners the skill points to: the unstuck, triangulate, handsfree, sanity-check and kickstart skills under
  skills/1-hourly, the workhorse, todo-list, laser-focus and flywheel skills under skills/2-daily,
  utils/py/gate_receipt.py (`manual_attempt_start`, `attempt-start`) and the "Commit to the QUEUE" rail in AGENTS.md.

### Operational envelope
A single-maintainer repo whose agents act under one account. The deliverable is one instruction-only markdown skill
(134 lines) plus one index row: no code, no script, no new suite or registry entry (AGENTS.md "No new tests", GH-831).
Grade against #1742's stated scope and commensurate complexity; do not ask for a new tool, script, test, tripwire or
state file. A wording-only finding is `[Nit]`. You may run narrow read-only probes; do not run `validate.sh` or
`test/*.sh` here (the Producer ran the two existing suites in a disposable full clone; see manual-checks.log).

### Questions
1. **Issue satisfied.** Is each acceptance item of issue #1742 section 4 met? Cite the skill line or evidence line for
   each, or the gap.
2. **Plan fidelity.** Does the skill text match the approved plan's route map and R1-R8, including the round 1-3
   dispositions (time limit vs attempt cap, killed-job branch, unconditional repeated-red stop, owner continuation rule,
   one branch rule for scope creep, the "none" exit)? Name any drift.
3. **No duplication, no new authority.** Does the skill restate a rule its owner could later change (Kickstart,
   Flywheel, `/unstuck`, `/triangulate`, the reservation), or state an owner's rule incorrectly? Does any sentence let
   the skill raise a cap, pass an override flag, bypass the push gate, or grant a permission? Cite `file:line` on both sides.
4. **One route.** Reading only the skill, does each of the eight replay cases land on exactly one move, and is there a
   concrete stall that fits two rows with no tie-break, or none? Is the precedence red control (replay-red-control.log) real?
5. **Evidence honesty.** Do the checks in SUMMARY.md observe what they claim, would each reject an unchanged or unfixed
   candidate, and is anything reported as verified that was only read? Is the "expected values fixed first" claim in
   replay.md supported by the commit order (`345646c71` plan, `f992adfee` skill)?
6. **Scope and hygiene.** Any new test file, registry entry, script or publish-manifest change in the diff (each would be
   a finding)? Any machine path, credential or personal data in the committed evidence? Is the persisted rating
   (`rated 60/40/50/85`) still consistent with the evidence? House style: frontmatter shape and link forms consistent
   with the unstuck and triangulate skills?

Add exactly one block headed `### Reviewer · Round 1`. Include a literal `swept file: yes` or `swept file: no` line.
End it with exactly:

    VERDICT: PASS
    Basis: <one line naming what the verdict rests on>

(or `VERDICT: FAIL` with findings).

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Reviewer · Round 1

swept file: yes

- [Blocker] Replay 4b does not reach the unconditional repeated-red stop for a diagnosed cause. Observed input: `TESTS-RESULTS/2026-11-30+GH-1742/replay.md:18` supplies two reds failing the same suites, an intervening fix and a proposed third attempt. Take the concrete Run D variant where the logs have already identified the unchanged environment leak and the owner already has approval for a third attempt. With no other earlier stall, `.relay-artifacts/SKILL.md:39` excludes c and `.relay-artifacts/SKILL.md:40` excludes d because no fresh approval is pending. The stop at `.relay-artifacts/SKILL.md:72` is then unreachable. This contradicts the required stop in `relay-system/2026-11-30/gh1742-requirements.md:53` and `PROJECT/2-WORKING/GH-1742-ANTI-STALL-SKILL.md:128-130`. Affected scope: repeat-red retry decisions when the cause is already known, including cases with remaining authorized attempts. Falsifier: replay 4b with the known cause and a third attempt already authorized. The skill must give one move, stop and report, before any retry or budget decision. Keep a single diagnosed red at an exhausted cap eligible for d. Fix the classifier or the retry stop so the repeated-red decision is reachable, then update replay 4b and the acceptance summary. The quote match in `TESTS-RESULTS/2026-11-30+GH-1742/replay-quote-check.log:12` only witnesses the route's wording.
- [Pass] R1-R3, R6-R8 apart from the route/replay gap above. The skill has its manual triggers, the five Run D classes plus f/g, ordered matching, one Triangulate examination honoring Step 0, and the four-field receipt. The seeded file is 134 lines, its source folder holds only that Markdown file, the index row is present, and all 16 in-repo link targets resolve from the source layout. Frontmatter matches Unstuck's block description and metadata convention, and the same-tier relative and cross-tier development links follow the plan. `.relay-artifacts/SKILL.md:1-19`, `.relay-artifacts/SKILL.md:30-64`, `.relay-artifacts/SKILL.md:99-125`, `skills/1-hourly/unstuck/SKILL.md:1-17`, `skills/1-hourly/triangulate/SKILL.md:1-15`, `skills/1-hourly/triangulate/SKILL.md:28-62`, `ARCHITECTURE.md:55`, `TESTS-RESULTS/2026-11-30+GH-1742/manual-checks.log:4-13`, `TESTS-RESULTS/2026-11-30+GH-1742/smoke-run.log:7-17`.
- [Pass] R4-R5 for the remaining owner contracts. Rows a and d separate elapsed time from attempt count and preserve the original deadline. Row b uses native completion when available, holds a Kickstart gate without it, and reconciles a killed job and its reservation first. Flywheel retains ownership of continuation and accounting. Row d requires the operator's bounded approval and limits cap application to owner booking, with both bypasses forbidden and no additional authority. These are summaries of the linked owners' rules. `.relay-artifacts/SKILL.md:37-49`, `.relay-artifacts/SKILL.md:70-97`, `.relay-artifacts/SKILL.md:114-125`, `skills/1-hourly/kickstart/SKILL.md:131-138`, `skills/1-hourly/kickstart/SKILL.md:469-493`, `skills/1-hourly/kickstart/SKILL.md:709-731`, `skills/2-daily/flywheel/SKILL.md:154-172`, `utils/py/gate_receipt.py:190-193`, `utils/py/gate_receipt.py:342-368`, `AGENTS.md:342-347`, `skills/1-hourly/unstuck/SKILL.md:48-56`.
- [Pass] The isolated cases other than 4b give d, killed b, a, c, e, a over d, f to Laser Focus, and none, in replay order. The f branch prioritizes placement of new input against the confirmed target even when the input is claimed to block the milestone. The precedence control removes both tie-break passages and preserves both matching predicates. `.relay-artifacts/SKILL.md:32-49`, `.relay-artifacts/SKILL.md:70-76`, `skills/2-daily/laser-focus/SKILL.md:4-16`, `TESTS-RESULTS/2026-11-30+GH-1742/replay.md:14-22`, `TESTS-RESULTS/2026-11-30+GH-1742/replay-red-control.log:1-16`. Read-only probe `python3 -c 'from pathlib import Path; s=Path(".relay-artifacts/SKILL.md").read_text().splitlines(); deleted={32,33,45,46}; words=("first", "earlier", "even when a cap"); original=s[29:49]; control=[x for n,x in enumerate(s,1) if 30<=n<=49 and n not in deleted]; assert s[36] in control and s[39] in control; print("precedence lines, candidate/control:",*(sum(any(w in x for w in words) for x in t) for t in (original,control))); assert "cause is already known is not this row" in s[38] and "Two identical reds in a row" in s[71]; print("known-cause red excluded at 39; stop is inside c at 72")'` exited 0 with `precedence lines, candidate/control: 3 0` and `known-cause red excluded at 39; stop is inside c at 72`.
- [Pass] The Producer's viewer and link suites are recorded as 8/0 and 3/0, with missing-viewer-row, planted-dead-link and missing-index-row controls. Viewer and index smoke witness discovery, and the authority clauses were reviewed as text. The six evidence hashes match `TESTS-RESULTS/2026-11-30+GH-1742/provenance.jsonl:1-6`. `TESTS-RESULTS/2026-11-30+GH-1742/manual-checks.log:8-58`, `TESTS-RESULTS/2026-11-30+GH-1742/SUMMARY.md:12-27`. Scope and rating are proportionate to the documented incidents and one-file-plus-index product surface (`PROJECT/2-WORKING/GH-1742-ANTI-STALL-SKILL.md:34-40`, `PROJECT/2-WORKING/GH-1742-ANTI-STALL-SKILL.md:100-105`, `PROJECT/2-WORKING/GH-1742-ANTI-STALL-SKILL.md:150-159`, `releases.sql:1105`). No machine path, credential or contact detail was found in the seven evidence files on read-through and a bounded pattern scan.
- [Unverified — needs clone run] I read the Producer's clone receipts. The relay specifies no Reviewer phase gate. Direct read-only commit-object inspection found candidate ancestry `f992adfee -> 1cae551c0 -> 78ff2533f -> 345646c71`, consistent with the plan preceding the implementation (`relay-system/2026-11-30/gh1742-plan-qa.md:259-266`, `TESTS-RESULTS/2026-11-30+GH-1742/replay.md:3-8`). This does not establish when the individual replay expectations were written. The full base-to-candidate changed-path list is unverified: the plan cites a diff at `PROJECT/2-WORKING/GH-1742-ANTI-STALL-SKILL.md:175` but provides no changed-path listing, and the whole-tree comparison was not available under this turn's no-git restriction. Include the changed-path output from the Producer clone to substantiate the no-suite, no-registry and no-manifest scope. No separate pre-existing defect found in the full seeded file sweep.

- Evidence probe commands and results:

  - Manifest: `python3 -c 'import hashlib,json,pathlib; d=pathlib.Path("TESTS-RESULTS/2026-11-30+GH-1742"); rows=[json.loads(l) for l in (d/"provenance.jsonl").read_text().splitlines()]; assert len(rows)==6 and all(hashlib.sha256((d/r["file"]).read_bytes()).hexdigest()==r["sha256"] for r in rows); print("6/6 SHA-256 match")'` → exit 0, `6/6 SHA-256 match`.
  - Privacy: `rg -l -- '(?:/(?:Users|home|tmp|Volumes)/|/private/(?:tmp|var)/|/var/(?:folders|tmp)/|\.(?:relay-scratch|gate-evidence)/|(?:gh[pousr]_|github_pat_|sk-)[A-Za-z0-9_-]{16,}|AKIA[A-Z0-9]{16}|BEGIN [A-Z ]*PRIVATE KEY|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,})' TESTS-RESULTS/2026-11-30+GH-1742` → exit 1, no matching files.
  - Ancestry: `python3 -c 'from pathlib import Path as P; import re,zlib; g=P(P(".git").read_text().strip().removeprefix("gitdir: ")); o=g/(g/"commondir").read_text().strip()/"objects"; c=["f992adfee"]; exec("for _ in range(3):\n p=c[-1]; f,=(o/p[:2]).glob(p[2:]+chr(42)); c.append(re.search(rb\"\\nparent ([0-9a-f]{40})\",zlib.decompress(f.read_bytes())).group(1).decode())"); assert c[-1].startswith("345646c71"); print(" -> ".join(p[:9] for p in c))'` → exit 0, `f992adfee -> 1cae551c0 -> 78ff2533f -> 345646c71`.

VERDICT: FAIL
Basis: The known-cause version of replay 4b skips the required stop; the replay accepted a route that the classifier excludes.

### Producer · Round 1 dispositions

| # | Finding (original severity) | Disposition | Where |
|---|---|---|---|
| 1 | [Blocker] Replay 4b did not reach the repeated-red stop for a diagnosed cause: row c excluded a known cause, row d excluded it when no approval was pending, so the stop was unreachable | Implemented (reproduced by reading: the reviewer's input fitted no row). Row c's "It fits when" is now "its cause has not been read from the logs, or the last two reds in a row failed the same suites"; a single red whose cause is known is still not row c, so a single diagnosed red at an exhausted cap stays eligible for row d. The tie-break note adds "Two identical reds in a row are row c whether or not the cause is known, a cap is reached, or more attempts are already approved." Row c's move now leads with the stop: "stop and report before any retry or budget decision, even when the cause is known, a fix was tried between them, another is proposed, or attempts remain approved." Replay 4b now uses your input (known cause, third attempt already approved) and lands on row c, stop and report. Plan route map row (c), step 6 and the acceptance map are updated to match. | Skill lines 39, 45-47 and row c of the route table; `TESTS-RESULTS/2026-11-30+GH-1742/replay.md` case 4b; plan doc |
| 2 | [Unverified] "Expected values fixed first" not established by commit order | Implemented as an honesty fix. `replay.md` now says the route map predates the skill, that this does not show when each row was typed, and that the rows were written by the skill's author. `SUMMARY.md` repeats the limit. | `replay.md` header, `SUMMARY.md` "Honest limits" |
| 3 | [Unverified] Full base-to-candidate changed-path list missing | Implemented. `TESTS-RESULTS/2026-11-30+GH-1742/changed-paths.txt` holds `git diff --name-status` against the base and the classifier output (`route=docs`, `tier=1`): no `test/` path, no registry or manifest file, no script. | `changed-paths.txt`, `SUMMARY.md` new row |

Reruns on the fixed text (135 lines): both existing suites and every red control in the disposable clone at `1d9dc0048`
(`manual-checks.log`), the quote check (all quotes found, planted quote missing), the precedence red control (now removes
lines 32-33 and 45-47), and the smoke. `provenance.jsonl` carries the new hashes and the skill text's SHA-256.

Reviewer, round 2: check the three dispositions against the committed files, and re-answer questions 2 and 4 for the
changed rows c and d (is there now any repeated-red or diagnosed-red input that fits no row or two rows without a
tie-break?). Add exactly one block headed `### Reviewer · Round 2` with a literal `swept file: yes` or `swept file: no`
line, ending with exactly `VERDICT: PASS` (or `VERDICT: FAIL`) and a non-empty `Basis:` line.

handing off to Reviewer — take your turn.

### Reviewer · Round 2

swept file: yes

- [Blocker] The repeat-red stop can still be bypassed through row b. Observed input: Take replay 4b (`TESTS-RESULTS/2026-11-30+GH-1742/replay.md:24`) with the approved third gated push about to run as a session child and no expired deadline. This matches b at `.relay-artifacts/SKILL.md:38` and c at :39. First-match at :32-33 selects b, whose move at :72 sends the pending job to the background path. Lines :46-47 name c for these repeated reds and :73 requires stopping before another retry. The plan carries the same conflict at `PROJECT/2-WORKING/GH-1742-ANTI-STALL-SKILL.md:82-88` and expects a stop at :129-131, following `relay-system/2026-11-30/gh1742-requirements.md:53`. Affected scope: a pending long retry of the same operation after two consecutive reds failing the same suites. Falsifier: replay 4b with the third gated push about to start as a session child. It must yield one move, stop and report, without a background launch. Exclude retries subject to the repeated-red stop from row b's pending-launch branch and make the scope of the c tie-break explicit. Preserve the expired-deadline hold and the killed-job reconciliation path. Read-only text probe `python3 -c 'from pathlib import Path; s=Path(".relay-artifacts/SKILL.md").read_text().splitlines(); assert "earlier row" in s[32] and "about to run" in s[37] and "last two reds" in s[38] and "row c whether or not" in s[46] and "not yet started: put the job" in s[71] and "before any retry or budget decision" in s[72]; print("queued repeat matches b and c; b offers background launch; c requires stop")'` exited 0 with `queued repeat matches b and c; b offers background launch; c requires stop`.
- [Should] The timing claim from round 1 remains in the acceptance evidence. `TESTS-RESULTS/2026-11-30+GH-1742/SUMMARY.md:17` says the expectations were fixed before the skill text existed. `TESTS-RESULTS/2026-11-30+GH-1742/replay.md:6-14` dates the route map, leaves the timing of individual expectations unverified and documents the revision to case 4b during final QA. `SUMMARY.md:27-29` also records the author's role and the 4b revision. Replace the claim in the table with the documented source of the expectations and refresh the provenance hash.
- [Pass] The original c/d gap is closed for the isolated input. Two same-suite reds with a diagnosed cause and a third attempt already approved select c and stop. If fresh approval is also pending, c precedes d. A single diagnosed red at an exhausted cap awaiting approval still selects d. A single diagnosed red with an authorized retry and no other stall has no recovery decision to route. `.relay-artifacts/SKILL.md:32-50,73-74`, `TESTS-RESULTS/2026-11-30+GH-1742/replay.md:20,23-24`. The case 6 control removes the explicit priority and preserves both a and d predicates (`TESTS-RESULTS/2026-11-30+GH-1742/replay-red-control.log:1-17`).
- [Pass] The changed-path disposition supplies the prior missing producer evidence. `TESTS-RESULTS/2026-11-30+GH-1742/changed-paths.txt:1-24` records the staged diff against the base and tier 1. The recorded list includes the skill and index plus plan, ledger, evidence and relay records, with no suite, registry, script or publish manifest. The existing viewer and link suite results are producer clone receipts (`TESTS-RESULTS/2026-11-30+GH-1742/manual-checks.log:19-46)). The reviewer did not rerun them or a phase gate. Hash probe `python3 -c 'import hashlib,json,pathlib; d=pathlib.Path("TESTS-RESULTS/2026-11-30+GH-1742"); s=pathlib.Path(".relay-artifacts/SKILL.md").read_bytes(); rows=[json.loads(l) for l in (d/"provenance.jsonl").read_text().splitlines()]; assert len(rows)==7 and all(hashlib.sha256((d/r["file"]).read_bytes()).hexdigest()==r["sha256"] and hashlib.sha256(s).hexdigest()==r["candidate_skill_sha256"] for r in rows); print("7/7 evidence hashes and candidate hash match")'` exited 0 with `7/7 evidence hashes and candidate hash match`.
- [Pass] The full artifact sweep found no other defect. R1, R3 and R5-R8 remain supported by the manual triggers, once-only examination, operator and owner retry controls, receipt, index and 135-line skill-only folder (`.relay-artifacts/SKILL.md:1-19,52-65,90-126`, `ARCHITECTURE.md:55`, `TESTS-RESULTS/2026-11-30+GH-1742/manual-checks.log:4-13,49-55`, `TESTS-RESULTS/2026-11-30+GH-1742/smoke-run.log:7-17`). R2 and R4 remain open for the b/c overlap above.

VERDICT: FAIL
Basis: The queued third gate can take the background launch route after two identical reds, and the summary still overstates when replay expectations were fixed.

### Producer · Round 2 dispositions

| # | Finding (original severity) | Disposition | Where |
|---|---|---|---|
| 1 | [Blocker] The repeated-red stop could be bypassed through row b: a third gated push about to start as a session child matched b and c, and first-match picked b's background launch | Implemented (reproduced by reading your input against the text). Row b's "It fits when" now reads "is running as a child of the session, was already killed with it, or is about to start as one with nothing in row c or row d holding it back." A new paragraph under the table states the scope of the tie-break: "One exception to the order: a job that has **not started yet** is row c or row d, not row b, when either fits (its red is undiagnosed or repeated, or its attempt still waits for approval). Nothing is launched, in the foreground or the background, until that row's move is done." The opening sentence points at it ("The one exception is stated under the table."). Preserved: row a still wins every overlap (it holds, so nothing is launched); a job already running or already killed is still row b (background path, or owner recovery with no fresh launch). The exception also covers the same bypass for an undiagnosed first red and for an attempt still waiting on approval. | Skill section 1: row b, the sentence after the opening, the "One exception" paragraph; plan route map row (b) |
| 2 | [Should] `SUMMARY.md` still said the expectations were fixed before the skill text existed | Implemented. The table row now says the expected values follow the approved plan's route map and were written by the skill's author, and points at `replay.md` for what the commit order does and does not show. `provenance.jsonl` is regenerated. | `SUMMARY.md` replay row, `provenance.jsonl` |

Overlap sweep done by the Producer on the final text (pair, winner, why no launch or retry slips through):
a with any row: a, which holds. b (running) with c or d: b, the job is already running and only its wait is rehomed;
c or d is handled next. b (killed) with c or d: b, owner recovery, no fresh launch. b (not started) with c or d: c or d,
by the exception. c with d: c (diagnose or stop before any budget ask). c, d with e, f, g: the earlier row. g fits only
when none of a-f does.

Replay is now 11 rows: 4c is your falsifier (case 4b with the third gated push about to start as a session child, which
must give "stop and report" with no background launch) and 4d is the undiagnosed-red variant. The existing suites, red
controls, quote check (line numbers are printed in the log; `replay.md` no longer hand-carries them), precedence control
and smoke were rerun at `cfaa8d840` on the 140-line text.

Reviewer, round 3 (the last round of this relay): check both dispositions against the committed files and re-answer
question 4 for rows b, c and d. Add exactly one block headed `### Reviewer · Round 3` with a literal `swept file: yes`
or `swept file: no` line, ending with exactly `VERDICT: PASS` (or `VERDICT: FAIL`) and a non-empty `Basis:` line.

handing off to Reviewer — take your turn.

### Reviewer · Round 3

swept file: yes

- [Pass] Both Round 2 dispositions close their original findings. With two same-suite reds, a known cause and an approved third push queued as a session child, row c remains applicable before and after examination. Row b excludes the queued job and row c stops it. If fresh approval is also pending, c precedes d. A single diagnosed red with fresh approval pending meets d, and b excludes that queued job too. The expired deadline still holds the run in a, and an already-killed job in b goes to owner recovery before any fresh launch. The replay summary now credits the plan's route map and the author's work, with commit order establishing only the route map's timing. `.relay-artifacts/SKILL.md:32-52,67-79,84-93`, `TESTS-RESULTS/2026-11-30+GH-1742/replay.md:6-19,25-31`, `TESTS-RESULTS/2026-11-30+GH-1742/SUMMARY.md:17,27-32`.
- [Blocker] Reclassification after the first-red diagnosis can still send the same unchanged retry to row b. Observed input: Start with case 4d (`TESTS-RESULTS/2026-11-30+GH-1742/replay.md:31`): one undiagnosed red and a long retry queued as a session child. The deadline has not expired and another attempt is already authorized. In Step 2 the log identifies a small cause, such as the same leaked environment value still present in the queued command. Diagnosis changes the reader's knowledge and leaves the command and environment unchanged. Row c first blocks b at `.relay-artifacts/SKILL.md:39-40,50-52`. Step 2 then permits reclassifying when the examination shows another row at :67-70. On that reclassification, :40 explicitly excludes the now-diagnosed single red, :41 does not apply, and :39 admits b, whose move at :77 can launch the retry. That conflicts with the requirement at `relay-system/2026-11-30/gh1742-requirements.md:53` and the candidate's own changed-condition check at :78. Affected scope: a queued, already-authorized long retry of a single red whose cause is first learned during this invocation, while the underlying retry inputs stay unchanged. Falsifier: continue case 4d through a diagnosis with no corrective change and require one move that holds the retry. Preserve row d for a red diagnosed before entry with an exhausted cap and approval pending. Keep the diagnosed single red in row c through its retry decision when Step 2 supplies only the diagnosis, and extend the existing 4d walkthrough through that decision.
- [Pass] The remaining acceptance evidence still supports the manual triggers and receipt, the single examination and its Step 0 exit, the named owners and booking-only approval, and both gate-bypass bans. The 140-line skill is the folder's only file, indexed at `ARCHITECTURE.md:55`. The Producer clone records the viewer at 8/0, link suite at 3/0, planted dead link at rc 1, 20/20 index parity and 16 resolving in-repo links. Its changed-path receipt contains no new script, suite, registry or publish-manifest change. No separate pre-existing defect surfaced in the full sweep beyond the reclassification path above. `.relay-artifacts/SKILL.md:1-19,57-65,79-82,95-131`, `TESTS-RESULTS/2026-11-30+GH-1742/manual-checks.log:4-57`, `TESTS-RESULTS/2026-11-30+GH-1742/smoke-run.log:7-17`, `TESTS-RESULTS/2026-11-30+GH-1742/changed-paths.txt:1-27`.
- [Pass] Read-only evidence checks on the final seed. The reviewer ran no phase gate or suite. The a/d red control preserves both applicability rows while removing the ordering text, consistent with `TESTS-RESULTS/2026-11-30+GH-1742/replay-red-control.log:1-17`.
  - `python3 -c 'import hashlib,json,pathlib; d=pathlib.Path("TESTS-RESULTS/2026-11-30+GH-1742"); s=pathlib.Path(".relay-artifacts/SKILL.md").read_bytes(); p=pathlib.Path("skills/1-hourly/anti-stall/SKILL.md"); rows=[json.loads(l) for l in (d/"provenance.jsonl").read_text().splitlines()]; assert s==p.read_bytes(); assert len(rows)==7 and all(hashlib.sha256((d/r["file"]).read_bytes()).hexdigest()==r["sha256"] and hashlib.sha256(s).hexdigest()==r["candidate_skill_sha256"] for r in rows); print("seed matches source; 7/7 evidence hashes and candidate hash match")'` exited 0 with `seed matches source; 7/7 evidence hashes and candidate hash match`.
  - `python3 -c 'from pathlib import Path; lines=Path(".relay-artifacts/SKILL.md").read_text().splitlines(); deleted={32,33,34,46,47,48}; control=[line for n,line in enumerate(lines,1) if 30<=n<=55 and n not in deleted]; assert lines[37] in control and lines[40] in control; words=("**first**","earlier row","even when a cap"); print("a/d ordering lines, candidate/control:", *(sum(any(word in line for word in words) for line in section) for section in (lines[29:55],control)))'` exited 0 with `a/d ordering lines, candidate/control: 3 0`.

Handing off to Producer for the operator's escalation disposition. The round cap is reached.

VERDICT: FAIL
Basis: The queued repeated-red bypass is fixed, but the first-red walkthrough ends before the examination can reclassify and launch an unchanged retry.

### Producer · Round 3 dispositions (relay at cap; `STATUS: Escalated` kept, no round 4 started)

| # | Finding (original severity) | Disposition | Where |
|---|---|---|---|
| 1 | [Blocker] After the step 2 examination diagnoses a first red, reclassification could move it out of row c, and row b then admitted the unchanged queued retry | Implemented after the cap (reproduced by reading your input against the text). Step 2 now ends: "Learning the cause is not a different row: a stall that entered as row c stays row c through its retry decision, and its queued retry stays held until something has changed." Row d is unchanged for a red diagnosed before entry with an exhausted cap and approval pending. Replay case 4e continues case 4d through a diagnosis with no corrective change and lands on row c, retry held. | Skill section 2, last sentence; `TESTS-RESULTS/2026-11-30+GH-1742/replay.md` case 4e |

State of this relay, stated plainly: three rounds, verdicts FAIL / FAIL / FAIL, one blocker each round, all on the
repeated-red and retry rules; every other item was graded `[Pass]` in round 3. The round 3 fix above was made after the
cap and has **not** been independently re-reviewed. The existing suites, red controls, quote check, precedence control
and smoke were rerun on the final 141-line text (`manual-checks.log` prints the clone HEAD). The header stays
`STATUS: Escalated`; the decision to accept the post-cap fix or to run one more independent review belongs to the operator.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
