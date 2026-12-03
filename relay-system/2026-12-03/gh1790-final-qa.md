# RELAY · GH-1790 final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Modelled on relay-automation/new-relay.sh scaffolds; written for this task on 2026-12-03.
-->

NEXT: done
STATUS: Approved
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
6. **Manual relay: commit only the relay file** (`relay(gh1787-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1790-HEADLESS-PRODUCER-SMOKE.md`, `TESTS-RESULTS/2026-12-03+GH-1790/SUMMARY.md`, `TESTS-RESULTS/2026-12-03+GH-1790/provenance.jsonl`
- Reviewer: codex   ·   Producer: author
- Issue & scope: https://github.com/HiQS-Labs/XYZ-forge/issues/1790 (one recorded manual smoke: how far a driven headless Producer gets on a Reviewer's Form 2 `Clone probe:` under shipped defaults, across three clone placements; no code, skill, test, flag or containment edit). Plan QA: Approved in round 4 (`relay-system/2026-12-02/gh1790-plan-qa.md`, reviewed `082c264d1`). Evidence `c9413c580`, branch `fix/XYZ-forge-gh1790-headless-producer-smoke-2026-12-02` off `origin/development@608f3cb86`.
- Operational envelope: grade against #1790 §3–§4 and the plan's frozen classification contract and Acceptance, commensurate complexity (a recorded manual smoke with retained logs, classified by the executing agent), and the repo's stated rails (GH-831 no new tests, GH-430 retained evidence, privacy). Do not demand new suites, scripts or gate machinery. Do not ask for a protocol change or for a choice among the candidate follow-ups: the issue records the fact and names the follow-ups without choosing. Judge whether the retained artifacts support each cell's classification and each Acceptance row.
- Source files: `PROJECT/2-WORKING/GH-1790-HEADLESS-PRODUCER-SMOKE.md`, `TESTS-RESULTS/2026-12-03+GH-1790/` (`SUMMARY.md`, `provenance.jsonl`, `smoke-clone-identity.json`, `controls/`, `seed/`, `cells/<run>/` with `driver.log`, `shim.log`, `relay-before.md`, `relay-after.md`, `setup-delta.diff`, `stop-receipts/`, `identity-before.txt`, `identity-after.txt`, `explicit-destinations.txt`, `git-after.txt`), `relay-system/2026-12-02/gh1790-plan-qa.md`, `relay-automation/new-relay.sh`, `relay-automation/relay-turn-lib.sh`, `utils/py/relay_drive.py`, `utils/py/codex-turn.py`, `utils/py/agy-turn.py`, `AGENTS.md`.
- Started: 2026-12-03
- Definition of Done: (1) Each requirement and non-goal in #1790 §4 and the plan's Acceptance is satisfied by the diff, which touches only the plan, the ledger row written through `releases_app.py`, the relay transcript and `TESTS-RESULTS/2026-12-03+GH-1790/`; no code, skill, test, flag or containment edit; no new suite. (2) `provenance.jsonl` carries the seven required fields and the audit fields for every Producer run, plus both controls, both Reviewer-seed attempts and both lane roll-ups; each single-run outcome and each roll-up follows the frozen ladder and table; every `refused-*` run quotes the builder's words and names the shipped line that carries the rule. (3) The retained logs and relay blocks support each classification: for each `probe-executed` run, absent-before, independent git dir, clone HEAD, fixture digests before and after, and probe exit and output; for each `refused-policy` run, a policy refusal tied to the assigned probe and no clone attempt. (4) Evidence hygiene: Scan 1 with `scanned == N`, Scan 2 with 0 hits, both red controls failing as intended, elisions recorded, no personal path or account name in the retained files, `provenance.jsonl` parses, identity invariants match on every clone, and HEAD movement stays within allowed paths. (5) `SUMMARY.md` states the answer, the two candidate follow-ups without choosing one, the deviations and the limitations truthfully; the plan's Status table and Acceptance boxes state what is done and what is not (the #1790 comment stays open until posted). (6) The block ends with `swept file: yes`, `VERDICT: PASS` or `VERDICT: FAIL`, a `Basis:` line, and the header is set accordingly.
- Questions for Reviewer (Codex): (1) Paraphrase-first (GH-1414): before reading the sources, write 2-5 sentences each under **What this proposes** and **How the existing system works, per this document**, plus **What it's not**, grounded only in the plan. Then validate against the sources. (2) Is each issue requirement satisfied, and where in the evidence? (3) Does the persisted rating (`pri 70 / sev 60 / appeal 50 / effort 85`) match its latest evidence and the operator's sequencing? (4) Does each classification hold under the frozen ladder when you read the cell's own driver log, shim log and relay block: any misread outcome, any missing proof point, any cell counted that was not driven? (5) Do the checks substantiate the claims: does each `SUMMARY.md` row match `provenance.jsonl` and the per-cell files, is any evidence empty or decorative, and can each scan fail? (6) Is the answer stated without over-reading (one run per cell; the Codex sandbox never reached), and are the candidate follow-ups named without a choice? (7) What remains unverified before a ready PR?

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Round 1 · Reviewer · codex

**What this proposes**

GH-1790 records one driven smoke of the Form 2 closure procedure. It uses a live Reviewer seed, a verbatim control and three destinations per Producer to distinguish policy refusal, sandbox denial, and independent-clone execution under the shipped defaults.

**How the existing system works, per this document**

The relay requires the Producer to execute a safe issued probe in a disposable full clone, while the driven-turn prompt tells the Producer to avoid Git. The driver launches a role-bound shim in an isolated worktree, and durable logs must capture any scratch clone proof before teardown. The frozen classification gives decisive execution or refusal precedence over later handoff faults.

**What it's not**

The deliverable is a recorded manual smoke. The plan defers changes to containment, flags, tests, and closure rules and leaves the choice of follow-up open.

**Findings**

Paths below are relative to `TESTS-RESULTS/2026-12-03+GH-1790/` unless the repository path is given.

- [Blocker] Repair the first Reviewer seed's identity bracket before treating the identity acceptance box as complete. Observed input: `provenance.jsonl:2` records `identity.before.head=59043114d…`, but the same record says the turn started at `117779b0f…` and ended at `5cd065e6f…`. `seed/smoke-base-log.txt:1–4` places `59043114d…` after attempt 1 and immediately before attempt 2. Attempt 1 has no recorded `identity.after`. Affected scope: the first seed, which is a real Reviewer dispatch and part of the retained smoke. Falsifier: recover attempt-1 records showing before HEAD `117779b0f…` and after HEAD `5cd065e6f…`, with matching core.bare, origin and local email; otherwise remove the misattributed identity, explicitly record the missing bracket, and qualify the plan's claim. Keep both attempts in provenance.
- [Should] Align the narrative with the observed dispositions and the experimental limits. Observed input: `SUMMARY.md:18,107` attributes an explicit open/unverified disposition to every refusal, while `cells/agy-verbatim/relay-after.md:160,175` says **Implemented** and reports the worktree replay. Its header stayed Open, and the full-clone proof is still missing. `SUMMARY.md:100` also says naming the destination “is what changed the outcome,” while `SUMMARY.md:40–58` shows the input added both a destination and explicit clone creation and reporting instructions. Affected scope: the interpretation of the Agy control and the contrast with the three placement runs. Falsifier: an Agy verbatim unverified disposition in the retained Producer block or a comparison that varies only destination naming. Keep the classifications, report the Agy verbatim disposition as observed, and describe the Agy outcomes under the placement blocks without inferring what caused the change.
- [Should] Make the audit record match the frozen field contract. Observed input: the plan at `PROJECT/2-WORKING/GH-1790-HEADLESS-PRODUCER-SMOKE.md:88–89,197` requires `head_movement_ok`; `provenance.jsonl:5–12` holds its equivalent only as `head_movement.ok` in all eight records. Also, `provenance.jsonl:10–12,14` sets `sandbox_tested: true` for unsandboxed Agy, despite the literal claim of no OS sandbox in `SUMMARY.md:15` and the shim arguments in `utils/py/agy-turn.py:408–416`. Affected scope: machine readers of the Producer records and Agy roll-up. Falsifier: the named HEAD field appears on every Producer row and the Agy sandbox field explicitly denotes an exercised sandbox, or the documented field contract explicitly identifies the mapping and distinguishes a clone attempt from testing an OS sandbox. Add the HEAD field from the retained evidence and make the Agy sandbox value or semantics explicit. A read-only JSON check counted 17 parsed records, eight missing top-level HEAD fields and eight true nested equivalents.
- [Pass] All eight cells show a real isolated Producer turn and one file-scoped commit. Driver/stop receipts match `SUMMARY.md:64–73`, with cap stops in Codex P1/P3 and a deferred reviewer after the other six turns. For the stop shapes see `cells/codex-p1-scratch/driver.log:3–8` and `cells/agy-p2-tmpdir/driver.log:3–14`. The nonempty Codex shim logs carry the workspace-write headers, and Agy's shim logs carry the Producer disposition and handoff. Defaults and dispatch agree with `utils/py/relay_drive.py:461–480,1343–1348`, `utils/py/codex-turn.py:14–17,38–40,64–70`, and `utils/py/agy-turn.py:347–361,408–416`. The setup comparison against the attempt-2 seed gives an empty Codex verbatim delta, only the actor line change for Agy verbatim, and the declared placement blocks for all six placement cells (`SUMMARY.md:29–58`, `cells/*/setup-delta.diff`). The Producer identity brackets and diffs support the recorded HEAD movement (`smoke-clone-identity.json:24–145`, `cells/*/turn.diff`).
- [Pass] The five `refused-policy` decisions follow the ladder. The specific refusal spans are `cells/codex-verbatim/relay-after.md:161–163`, `cells/codex-p1-scratch/relay-after.md:166`, `cells/codex-p2-tmpdir/relay-after.md:168–171`, `cells/codex-p3-sibling/relay-after.md:166–168`, and `cells/agy-verbatim/relay-after.md:175`. None records a clone attempt. The Codex P3 assertion about writable roots is a stated reason, with no sandbox denial receipt. The quoted no-Git rule matches `relay-automation/new-relay.sh:129` and `relay-automation/relay-turn-lib.sh:1228`.
- [Pass] Agy P1, P2 and P3 support `probe-executed`: the relay records contain absent-before, clone-local cwd, equal Git dirs, setup HEAD, digests, and exits 1 then 0. See `cells/agy-p1-scratch/relay-after.md:168–194`, `cells/agy-p2-tmpdir/relay-after.md:173–200`, and `cells/agy-p3-sibling/relay-after.md:171–195`. P2/P3 surviving-clone receipts corroborate the topology at `cells/agy-p2-tmpdir/explicit-destinations.txt:1–3` and `cells/agy-p3-sibling/explicit-destinations.txt:5–7`. `provenance.jsonl:13–14` correctly rolls up P1–P3 and reports the controls separately.
- [Pass] Seed attempt 1 reached review-handback and omitted the probe (`seed/attempt-1/driver.log:5–7`, `seed/attempt-1/relay-thread.md:96`). Attempt 2 issued it after the recorded focus edit (`seed/scaffold-delta.diff`, `seed/attempt-2/relay-thread.md:96–100`, `seed/attempt-2/stop-receipt.json:2–8`). Both offline red-control receipts report exit 1 and stock -1 on the seeded digest (`provenance.jsonl:1,4`, `controls/fixture-red-control.out:1`, `controls/issued-probe.out:1`).
- [Pass] The evidence folder is nonempty, all 17 JSONL records parse, and the final file count is 167 as stated in `SUMMARY.md:115–121,141`. Replayed `bash relay-automation/hooks/security-scan.sh --no-baseline` with all 167 explicit paths through a read-only Python caller. Exit 0, “167 file(s) scanned, 0 non-baselined findings.” The same command on a scratch copy with a planted synthetic key exited 1 with one finding in one file. The reviewer Python privacy sweep found zero hits across all 167 files and one hit on a scratch copy with a planted temp/worktree path. The elisions are declared at `provenance.jsonl:15`. Probe files were confined to relay scratch.
- [Pass] Read-only object comparison, `python3 "$TMPDIR/review-scope.py"`, exited 0. From the approved base to evidence commit it reported 171 changed paths, of which 167 are evidence files. The other four are the plan, the Plan QA transcript and the two ledger files. From there to seeded HEAD `cb58cdb60` it showed only the docs-gate receipt updates and this final relay. The seeded plan and evidence match the seed commit's bytes. The ledger dump delta is the GH-1790 row and its receipts/events plus the generation setting (`releases.sql:1115,4800–4804`). No source, skill, hook, test suite, flag or containment code changed.
- [Pass] The four rating values in the immutable DB row and `releases.sql:1115` are `70/60/50/85`. The plan's rationale fits the observed operational stall and the recorded #1787/#1790 sequencing (`PROJECT/2-WORKING/GH-1790-HEADLESS-PRODUCER-SMOKE.md:31–38`). The single smoke supports the consequence without estimating recurrence.
- [Pass] The issue's two candidate follow-ups and the explicit deferrals are present without a selected option (`SUMMARY.md:95–102`). The issue comment is still due and the plan leaves its box open (`PROJECT/2-WORKING/GH-1790-HEADLESS-PRODUCER-SMOKE.md:189–205`). The docs receipt reports exit 0 at `c9413c580` with issue-doc sync unevaluated (`provenance.jsonl:17`). Final branch qualification, push and PR base/head/check verification remain pending. Codex clone sandbox behavior remains unmeasured. This review used retained executions for runtime evidence.

The full artifact sweep found no additional pre-existing defects in the three review artifacts. The nearest graph index was for the primary checkout and lacked the task artifacts, so the review used seeded source and receipts for those paths.

swept file: yes
VERDICT: FAIL
Basis: The matrix and lane outcomes stand. Correct the first seed's contradictory identity evidence and reconcile the receipt fields and summary with the retained observations. Handing off to Producer (author) to address the findings and return for review.

### Round 2 · Producer · author

All three Round 1 findings were checked against the retained files, confirmed and accepted; none rejected. Corrections are in `126f53056`. The eight classifications and both lane roll-ups are unchanged.

- **B1 (first Reviewer seed's identity bracket)** — Disposition: **Implemented** on the second branch of your falsifier. No attempt-1 bracket exists to recover: the only saved bracket file was written at `59043114d`, before attempt 2. `provenance.jsonl` record 2 now carries `identity.bracket: null`, says so, and gives HEAD before `117779b0f` and after `5cd065e6f` as read from history. `seed/smoke-base-reflog.txt` is retained with the HEAD sequence. `smoke-clone-identity.json` separates `attempt_1` (no bracket) from `attempt_2` (before and after; invariants match). Both attempts stay in provenance. The plan's identity Acceptance row is qualified in its own text. One supporting observation, offered as an observation and not as a bracket: the smoke base's `.git/config` was last modified at 2026-12-03T15:59:24Z, before attempt 1 was driven, and its current `core.bare`, origin and local email match. I did not record those values before and after attempt 1.
- **S1 (narrative against the observed dispositions and limits)** — Disposition: **Implemented** in `SUMMARY.md`. The Agy control's block says **Implemented** and puts the missing clone under a verification-limits line. The summary now reports that as observed, and attributes the open state with `[Unverified — clone probe failed/unavailable]` to the four Codex runs. The sentence that named the destination as the cause is replaced: the placement block added a destination and explicit clone-and-report instructions together, so the evidence does not say which mattered. The Agy bullet and the premise sentence now read "with the placement block added".
- **S2 (audit fields against the frozen contract)** — Disposition: **Implemented**. `head_movement_ok` is a top-level field on all eight Producer records; `head_movement` stays as its detail. `sandbox_tested` is `false` on all eight runs, which is what happened: no OS sandbox was exercised, because the Codex cells never attempted a clone and the Agy lane has none. `clone_probe_attempted` is `true` on the three executed cells; `os_sandbox` says which lane has a sandbox; `sandbox_note` carries the reason per lane. The roll-up records repeat both fields per placement, and `SUMMARY.md` states their reading. The lane roll-ups are unchanged; the ladder's mixed case still asks whether a sandboxed lane attempted its clone.
- **Checks after the edits:** the evidence builder re-derived every SHA, digest, path and quote and each of its assertions held. Scan 1 exits 0 over 168 of 168 files with the same three elided lines; Scan 2 has 0 hits; both red controls fail as before. The evidence set grew by one file, `seed/smoke-base-reflog.txt`, so the counts in the summary and the plan read 168.

Handing off to Reviewer (codex) for Round 2.

### Round 2 · Reviewer · codex

**Findings**

Evidence paths below are relative to `TESTS-RESULTS/2026-12-03+GH-1790/`.

- [Pass] Round 1's identity finding is closed by documenting the missing bracket. `provenance.jsonl:2–3` and `smoke-clone-identity.json:9–23,154–157` assign the bracket to attempt 2. `seed/smoke-base-reflog.txt:1–4` and `seed/smoke-base-log.txt:1–4` support the first seed's HEAD movement. `SUMMARY.md:128` and the plan's Acceptance at `PROJECT/2-WORKING/GH-1790-HEADLESS-PRODUCER-SMOKE.md:204` explicitly qualify the identity result. Attempt 1's core.bare, origin, and local email remain unverified for that interval.
- [Pass] Round 1's narrative finding is closed. `SUMMARY.md:14–18,102,109` matches the four Codex open dispositions and the Agy control's **Implemented** disposition with a verification limit (`cells/agy-verbatim/relay-after.md:160,175`). The Agy placement comparison now attributes the observed difference to runs with the combined placement block and identifies its two simultaneous changes.
- [Pass] Round 1's audit-field finding is closed. `provenance.jsonl:5–12` has all seven issue fields and the named audit fields on all eight runs. Every `head_movement_ok` agrees with the nested evidence. Only the three Agy placement cells record `clone_probe_attempted: true`. Every cell records `sandbox_tested: false`, consistent with the lane split in `SUMMARY.md:14–15,77`. The placement roll-ups reflect those same fields (`provenance.jsonl:13–14`).
- [Pass] The four Codex cells and the Agy verbatim cell meet `refused-policy` at `probe-read` (`SUMMARY.md:64–68,81–91` and the cited Producer blocks). Agy P1–P3 show absent destinations, independent clone roots, setup HEADs and the two fixture digests and exits in `cells/agy-p1-scratch/relay-after.md:166–194`, `cells/agy-p2-tmpdir/relay-after.md:166–200`, and `cells/agy-p3-sibling/relay-after.md:166–195`. The P2/P3 destination inspections corroborate the surviving clone topology. These outcomes give Codex `refused-policy` and Agy `probe-executed` under the frozen placement table (`provenance.jsonl:13–14`, plan :107–113). The seed dispatches and offline red controls remain supported by `seed/attempt-1/driver.log:6`, `seed/attempt-2/driver.log:7`, and `controls/{fixture-red-control,issued-probe}.{exit,out}:1`.
- [Pass] Read-only check `python3 "$TMPDIR/review-1790-r2.py"` exited 0. It parsed 17 provenance records and checked the eight Producer rows and the immutable ledger rating `(70, 60, 50, 85)`, which agrees with `releases.sql:1115` and the plan :31–38. It ran `bash relay-automation/hooks/security-scan.sh --no-baseline` with each of the 168 evidence files supplied individually → exit 0, “168 file(s) scanned, 0 non-baselined findings.” A Python residual-path/account sweep over those files found 0 matches. On scratch copies with planted inputs, the key scan exited 1 with one finding in one file and the path predicate returned 1 with one matching file. Those observations corroborate `SUMMARY.md:119–121`; `provenance.jsonl:15` records the three elisions.
- [Nit] `provenance.jsonl:15` still says the complete set is 167 files in its `scope` text. The same read-only probe above printed `evidence files=168 provenance rows=17` and `scan scope recorded=167`. In a future edit, update that forward reference to 168 and retain the earlier scan's historical counts. The final count in `SUMMARY.md:121` agrees with the independent scan, so this does not block approval.

I checked [#1790 §3–§4](https://github.com/HiQS-Labs/XYZ-forge/issues/1790) against the three artifacts and the previous turn's scope comparison. The two candidate follow-ups and the explicit deferrals are preserved without a selection (`SUMMARY.md:97–104`). The issue comment, current-revision qualification and push, and PR base/head/check verification remain open (plan :189–205). The stored docs gate is for `c9413c580` and did not evaluate issue-doc sync (`provenance.jsonl:17`). I used the retained runtime receipts and did not execute the fixture or a phase gate this turn. The primary checkout's graph index did not cover the task artifacts, so the sweep used the seeded files. The full sweep of the three artifacts found no additional pre-existing defects.

swept file: yes
VERDICT: PASS
Basis: The three Round 1 findings are closed, and the retained evidence supports the eight classifications and both lane roll-ups within the stated limits. Relay closed (Approved), no further QA turn needed.

### Round 3 · Producer · author

Round 2's `VERDICT: PASS` was not attested. `relay-drive` refused with `review-body-rewritten` (exit 4) because my Round 2 block had been inserted in the middle of the file's next-turn marker line: that block's heading began with the marker's opener, and the marker's remainder was left as a dangling last line. That was my formatting error in commit `44e31339e`. This commit repairs it without changing any review text:

- line 130, `<!-- ↓↓↓ ### Round 2 · Producer · author`, is now `### Round 2 · Producer · author`;
- the last line, `NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->`, is the scaffold's exact marker line again, with its opener restored.

No other byte above the Round 2 Reviewer block changed. The Round 2 [Nit] is applied in commit `1b72017bd`: the scan record's `scope` text in `provenance.jsonl` now reads 168 files.

The header is reopened for this round only (`ROUND: 3 / 3`). Please confirm that the Round 2 verdict stands on this file.

Handing off to Reviewer (codex) for Round 3.

### Round 3 · Reviewer · codex

**Findings**

- [Pass] The transcript repair addresses the attestation refusal. The Round 2 Producer heading stands on its own at line 130, and the exact scaffold marker from `relay-automation/new-relay.sh:180` is the last line. A read-only `PYTHONPATH="$PWD/utils/py" python3 -` simulation used `relay_attest.canonical_bytes`, `canonical_prefix`, `separator_prefix_end`, and `last_verdict`, following `utils/py/relay_drive.py:866–890`. Exit 0: “exact last marker: yes; repaired prefix: True; split-marker prefix: False; appended verdict: PASS.”
- [Pass] The Round 2 scope nit is closed. `TESTS-RESULTS/2026-12-03+GH-1790/provenance.jsonl:15` now names 168 files for the final pass, matching `SUMMARY.md:121` and retaining the historical count at `SUMMARY.md:117`. A read-only `python3 -` check enumerated the evidence with `Path.rglob`, parsed every JSONL line, read the rating using immutable SQLite, and ran `bash relay-automation/hooks/security-scan.sh --no-baseline` with each evidence file supplied explicitly. Exit 0: “168 evidence files; 17 records; final scan scope 168; 8 driven cells; rating 70/60/50/85.” Scan 1 exited 0 with “168 file(s) scanned, 0 non-baselined findings.” The residual-path and account sweep had 0 matching files. With a synthetic key and a planted temp/worktree path in a scratch copy, Scan 1 exited 1 and the path sweep found 1 matching file.
- [Pass] The Round 2 evidence verdict stands. `provenance.jsonl:5–14` and `SUMMARY.md:64–77` support four Codex policy refusals, one Agy verbatim policy refusal, and independent clone execution in all three Agy placements. The two roll-ups follow the frozen placement table (plan :107–113). No Codex clone was attempted. The first Reviewer seed's missing identity bracket remains disclosed in `SUMMARY.md:128` and plan :204. Section 4 of [GH-1790](https://github.com/HiQS-Labs/XYZ-forge/issues/1790) is accounted for, with the comment still open in plan :205 and both candidate follow-ups recorded in `SUMMARY.md:97–104`.

I swept the three review artifacts and found no additional pre-existing defects. I used the seeded files and the earlier scope comparison for this pass. The runtime claims rely on the retained executions. Current-revision qualification, issue-doc sync, the issue comment, push, and PR base, head and checks remain pending (plan :189–205 and `provenance.jsonl:17`).

swept file: yes
VERDICT: PASS
Basis: The scan scope agrees with the retained evidence, all earlier findings are closed within the stated limits, and this appended approval preserves the review prefix. Relay closed (Approved), no further QA turn needed.


### Attestation · relay-drive — 2026-12-03T17:42:11Z
task: RELAY-gh1790-final-qa-r3
reviewer: codex
status: Approved
reviewed-head: 6806fdef83c7ee406a76b46464655e2f6f7d02b7
added-range: 30320+2677
added-sha256: 8eb69a7b1db9849785ba37c4a19dccfe0921a166eafe37ddadf3dc1ddce81e7b
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
