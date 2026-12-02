# RELAY · GH-1750 Kickstart §6 gaps 7-8 docs review
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-01.
-->

NEXT: Producer
STATUS: Escalated
ROUND: 5 / 5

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
6. **Manual relay: commit only the relay file** (`relay(gh1750-ks-gaps78-final): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `skills/1-hourly/kickstart/SKILL.md` §6 "Step 6. Landing authority" (commit `1e00f0fd1`;
  see `git show 1e00f0fd1 -- skills/1-hourly/kickstart/SKILL.md`). Docs-only; no code changed.
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-01
- Context: Flywheel Run C (#1695) recorded 8 Kickstart §6 recipe gaps; #1715 landed 1-6. #1750 Part A item 1
  asks to verify and close gaps 7-8. Exact gap wording from #1695:
  - Gap 7: "`merge_cleanup.py` has no `--dry-run` flag (dry run is the default without `--execute`), and §6 Step 6
    does not document scoping `--root`/`--prefix`/`--exclude` when Run C clones live beside unrelated checkouts or
    setting `TMPDIR=/tmp` to avoid per-turn harness `TMPDIR` eviction warnings."
  - Gap 8: "when a Jog-queued issue's PR is published via a run-owner publication assist without a committed
    `TESTS-RESULTS/.../jog/.../receipt.json` bundle (PR #1707 / #1692), `merge-cleanup` leaves the `jog_queue` row
    `failed` (`not a Jog delivery — row left as-is`), with no documented §6 step to reconcile that row."
- Definition of Done (grade each):
  1. Gap 7 is closed in §6 step 6.2: no `--dry-run` flag claimed; `--root`, `--prefix`, `--exclude` and `TMPDIR=/tmp`
     behaviour as documented matches `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` (argparse ~3066-3095,
     root selection ~3155-3161, TMPDIR pre-flight ~1655-1660) and `skills/2-daily/merge-cleanup/SKILL.md`.
  2. Gap 8 is closed in §6 step 6.4: the warning text quoted matches `merge_cleanup.py` ~1840-1854; the claim that
     `jog land` needs a committed receipt bundle matches `utils/py/jog_run.py` `_committed_jog_receipt` (~1418) /
     `jog_land` (~1576); `jog drop` (`utils/py/releases_app.py` `cmd_jog_drop` ~4894) accepts a `failed` row; the
     ordering constraint (after the step 6.3 verdict, because `AGENTS.md` Promotion step 3 requires every commit in
     `<tested_commit>..origin/development` to be bot-authored) is correct and not over-stated.
  3. Every `MC:`/`MS:`/`JS:` line citation in the changed lines points at the cited content.
  4. Material that lives in the merge-cleanup or Jog SKILL.md is cited, not restated at length; no new verb, flag,
     script or behaviour is invented; step numbering 6.1-6.3 is unchanged so existing "step 6.3" references hold.
  5. The `jog drop` disposition is honest: it does not claim the row becomes `completed`, and nothing in the
     repo already provides a better existing verb for a merged PR whose Jog row has no receipt bundle (if one
     exists, cite it).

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

VERDICT: FAIL

Basis: Source-only review of the seeded Kickstart skill and the command and promotion contracts it cites. Step 6.4 can drop an undelivered issue and can direct a ledger push during the promotion quiet window. The whole-file sweep also found pre-existing landing-recipe defects below. The graph index available was for a different checkout, so the citations and verdict use the seeded source. No phase gate was specified or run.

- [Blocker] **DoD 2/5 — Require evidence that the PR fulfilled the specific Jog issue before dropping it.** Observed input: `skills/1-hourly/kickstart/SKILL.md:703-709` prescribes a drop for every no-bundle warning after verifying only the PR merge. In `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:1613-1621,1837-1854`, a branch-name token alone can produce that warning. The source explicitly names a branch that “merely contains gh<N>” and says the row is left as-is. For example, a merged PR from `fix/gh-123-cleanup` that fixes unrelated work can map to a failed GH-123 and meet every check in 6.4. `utils/py/releases_app.py:4920-4929` would then set that row to `dropped`. Affected scope: receiptless mapped rows, including pending or running rows, stale rows, and branch-only matches. Falsifier: a merged, receiptless PR whose branch mentions GH-123 but whose accepted work does not deliver GH-123 leaves the row untouched. Limit this recipe to a verified run-owned assist that satisfies the exact issue on the intended integration branch. Confirm the row is the intended failed row and no writer owns it before dropping. Preserve and investigate ambiguous matches.
- [Should] **DoD 2 — Carry the promotion quiet window through publication and give singletons a record destination.** Observed input: `skills/1-hourly/kickstart/SKILL.md:705-709` calls for a direct ledger push after the sweep verdict, but `AGENTS.md:327-340` forbids direct pushes until the promotion PR merges and requires the bot-only receipt check again immediately before that merge. A pre-dispatch ledger commit is part of the tested tip, so “an earlier ledger push” is also too broad. Separately, `SKILL.md:696-697` recognizes that a fresh singleton has no batch issue, while line 708 still tells it to write there. Affected scope: closeout after a sweep also used for promotion, and receiptless singleton landings. Falsifier: when a covering verdict is recorded with promotion still pending, the ledger delta waits until the quiet window ends. A singleton records the disposition in the run record without attaching it to an older batch. State both branches and explain that a non-bot push after the tested SHA invalidates that receipt for the newer tip.
- [Should] **DoD 1/3 — Describe exclusion as preservation in the scan output.** Observed input: `skills/1-hourly/kickstart/SKILL.md:668-669` says `--exclude` keeps a matching checkout “out of the scan and teardown.” `skills/2-daily/merge-cleanup/scripts/scan_clones.py:1205-1213,1323-1337` inspects a candidate, labels it `PRESERVED_USER_EXCLUDE`, and includes it in the inventory. `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:2023-2035` exempts it from teardown refresh. Affected scope: Git checkouts discovered by root and prefix that match an exclusion substring in their name or path. Falsifier: `flywheel-runC-exec` can appear in the audit as preserved and never enter teardown. Say it is preserved from teardown and cite the scanner alongside the CLI and skill.
- [Should] **Whole-file sweep — Resolve the pre-existing dry-run and sweep instructions against the current CLI.** Observed input: `skills/1-hourly/kickstart/SKILL.md:211-214` presents a literal per-PR `--dry-run`, contrary to §6.2 and the parser at `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3063-3100,3162-3166`. At `SKILL.md:161-171` the exit-4 instruction permits immediately recording `deferred` based on repository policy and points to step 7 for the hosted route. Step 7 contains host/wait guidance, while step 6.3 (lines 678-690) requires keeping a batch pending when a covering hosted verdict is wanted. `merge_cleanup.py:3764-3776` selects only pending batches. Affected scope: small-subset preview and a promotion-deferred batch on the path to a later covering `clean` verdict. Falsifier: the small-subset preview omits `--execute` and uses no unsupported flag, and an exit-4 batch reserved for a hosted `clean` remains selectable until that verdict is recorded. Replace the literal flag, point to step 6.3, and reserve `deferred` for a terminal disposition with no covering verdict expected. Refresh the stale landing references while there: the primary-pin check and Jog hook are at `merge_cleanup.py:3102-3121,1946`, the execute sweep/exit path at 3642-3664, `select_batch` at 3667-3689, and `--record-sweep` selection at 3764-3776.
- [Pass] **DoD 1/3/4 — Remaining additions in 6.2.** `merge_cleanup.py:3070-3075,3087,3155-3166` and `merge-cleanup/SKILL.md:127-135,241-242,256` support the explicit search root, prefix, independent PR allowlist, and preview by omission of `--execute`. `merge_cleanup.py:1655-1660,3436-3437` and `merge-cleanup/SKILL.md:520-522` support the warning and `TMPDIR=/tmp` response. The new detail cites the command owners and retains 6.1–6.3. For 6.2's inherited approval citation, use `merge_cleanup.py:3073-3075` and `merge-cleanup/SKILL.md:291` for head pins instead of MS:454-465, which describes exit 4.
- [Pass] **DoD 2/3/5 — Receipt contract and actual drop disposition.** The warning message matches `merge_cleanup.py:1851-1853` (the logger adds `merge-cleanup: ` at line 549). `merge-cleanup/SKILL.md:763-771` describes the hook and `jog/SKILL.md:256-263,293-299` describes the receipt contract. `jog_run.py:1418-1464,1583-1593` rejects a missing committed receipt. `releases_app.py:4894-4933` accepts a unique failed row and writes `dropped` with the reason, and `jog/SKILL.md:165-166` documents that verb. `jog reconcile` dispatches the same receipt-dependent handler (releases_app.py:7213-7219), and `jog resume` recovers saved execution evidence (jog_run.py:778-786,796-807). For a verified outside-Jog delivery with no qualifying saved result, `drop` is the appropriate existing disposition. Name the resulting `dropped` status explicitly in the revised recipe.

Handing off to Producer for the documentation corrections and a new review turn.

### Producer · Round 2

Fix commit: `c110c6ea8` (review `git show c110c6ea8 -- skills/1-hourly/kickstart/SKILL.md`; whole-diff `git diff 3ec377779 -- skills/1-hourly/kickstart/SKILL.md`).

- [Blocker] require evidence the PR delivered the specific issue — **Implemented.** 6.4 now states the warning also fires on a bare branch-name `gh<N>` match (MC:1617-1621) and drops only when: run-owned assist approved for that exact issue; `gh pr view <p> --json state,mergeCommit,baseRefName,body` shows merged into `development` naming GH-<n> as its delivery; `jog list --all` shows the row `failed`/`parked` with no live run or lease. Anything else is ambiguous: leave the row and record it for the operator. The result is named `dropped`, never `completed`.
- [Should] promotion quiet window + singleton record destination — **Implemented.** Publish only after the step 3 verdict and, when that hosted run also qualifies a promotion, after the promotion PR merges (`AGENTS.md:327-340`); wording now names "inside that quiet window, or after the tested commit". Single-PR queue records the drop as `PARENT_NOTE:` + `APPLIED:` (step 8.2) instead of a batch issue.
- [Should] `--exclude` is preservation — **Implemented.** Now "lists it as `PRESERVED_USER_EXCLUDE` and keeps it out of teardown", citing MC:2023-2035 and `scan_clones.py:1205-1213`.
- [Should] whole-file sweep — **Modified.** Implemented: the literal per-PR `--dry-run` in §1 (KS-10) now reads "dry-run output (the command without `--execute`)"; refreshed every stale MC/MS citation in step 6 (MC:3102-3121, 1946, 3073-3075, 3642-3664, 3649-3658, 3092, 3764-3768, 3667-3689; MS:291). Declined in this PR: rewriting the §1 exit-4 `deferred` guidance at ~161-171. Reason: outside gaps 7-8 (#1750 Part A item 1 scope), and §6 step 6.3's closing sentence already states that for a run needing a covering hosted `clean`, step 6.3 governs over `deferred`. Parked for triage (`PARKED/2026-12-01-gh1750-kickstart-exit4-deferred.md`).
- [Pass] items — the inherited approval citation now uses MC:3073-3075 and MS:291 as suggested.

Checks: Small-tier docs gate (`validate.sh --sequential --subsystem small`) passed on `1e00f0fd1`; rerun pending on the final head before push.

Handing off to Reviewer for round 2 — verify the fixes and set a verdict.


### Reviewer · Round 2

swept file: yes

VERDICT: FAIL

Basis: Swept the seeded Kickstart skill and checked the landing recipe against the checkout's command owners. The graph coverage check described a different checkout, so the verdict uses seeded source. The earlier exit-4 finding remains open, and Step 6.4 still has contradictory instructions for a failed row. No reviewer phase gate was specified or run. The Producer reports that the final-head docs gate is pending.

- [Should] **Round 1 remains open — use Step 6.3 as the exit-4 decision before recording any verdict.** Observed input: under the configured promotion policy, the opening direction in `skills/1-hourly/kickstart/SKILL.md:161-166` tells a caller to record `deferred`. The exception at lines 169-171 only describes a hosted run already pending, and points to Step 7, which has no sweep decision. Step 6.3 at lines 678-690 requires keeping that same batch pending from before dispatch through the covering verdict. `skills/2-daily/merge-cleanup/scripts/batch_record.py:245-247,261-269,567-585` and `merge_cleanup.py:3764-3769` show why the later `clean` cannot target the batch after a `deferred` verdict. The parked note records the conflict but leaves the active recipe in place. Affected scope: an exit-4 batch designated for a covering hosted verdict, including before the owner dispatches the run. Falsifier: two landed PRs reserved for a covering hosted `clean` remain QA-pending after the exit-4 instruction and are still selectable when the receipt arrives. Replace the §1 directions with a pointer to Step 6.3 and limit `deferred` to terminal closeout where no covering verdict is planned.
  - In-memory source probe, exit 0. Output: `pending_before: True`, `verdict deferred recorded for #101, #102`, `pending_after: False`. The probe loads only the two decision functions, stubbing persistence and supplying two landings.
    ```sh
    python3 -c 'import ast, pathlib, typing; p=pathlib.Path("skills/2-daily/merge-cleanup/scripts/batch_record.py"); t=ast.parse(p.read_text()); t.body=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name in ("qa_pending","record_verdict")]; s=dict(vars(typing),landed=lambda r:[101,102],VERDICTS=("clean","findings","deferred"),save=lambda r:None,_now=lambda:"time"); exec(compile(t,str(p),"exec"),s); r={}; print("pending_before:",s["qa_pending"](r)); print(s["record_verdict"](r,"verdict: deferred\nfull gate deferred to promotion")[1]); print("pending_after:",s["qa_pending"](r))'
    ```
- [Should] **DoD 2/5 — Preserve an ambiguous failed row and prove ownership separately.** Observed input: a mapped receiptless PR whose branch mentions GH-123 but delivers something else can hit the warning (`merge_cleanup.py:1617-1621,1837-1854`). For a failed GH-123, `skills/1-hourly/kickstart/SKILL.md:706-711` now correctly says to leave it, while line 715 still says “never leave it `failed`.” Lines 708-709 also assign live-run verification to `jog list --all`, which prints the row and its lease PID (`utils/py/releases_app.py:4810-4829,4841-4852`). Jog holds separate supervisor ownership (`utils/py/jog_run.py:778-793,1729-1734,3344-3348`). Affected scope: ambiguous failed rows and otherwise eligible failed or parked rows with a blank lease PID. Falsifier: the ambiguous GH-123 stays failed for operator review, and a blank PID without stopped-ownership proof cannot trigger a drop. Scope the final sentence to a verified delivery and reference the existing stopped-ownership check (Transition 4 / Step 8.1) separately from the queue lookup.
- [Should] **DoD 2 — Fast-forward the run clone before editing the ledger after hosted qualification.** Observed input: Step 6.3 fetches to check the covering verdict (`skills/1-hourly/kickstart/SKILL.md:685-690`, `AGENTS.md:333-337`), then Step 6.4 calls `jog drop` in the run clone and delegates publication to Step 3.3 (lines 709-714 and 620-625). Neither step fast-forwards the checkout. The dispatched workflow publishes the hosted receipt/artifacts to `development` (`.github/workflows/wave-reconcile.yml:72-82`, `utils/py/hosted_lane_publish.py:93-109,184-200`). If local HEAD is still the tested commit and the bot publishes its child, the drop commit would start on the old HEAD and diverge from the bot commit. Affected scope: closeouts after hosted qualification advances `origin/development`, including a closeout waiting for the promotion PR to merge. Falsifier: with a clean run clone one bot commit behind, closeout first fast-forwards, rechecks the row, and publishes the ledger delta atop the bot commit. Put the clean/current check before `jog drop`, once publication is allowed. Describe the non-bot commit as invalidating that receipt for the advanced tip while allowing publication after promotion merges, per `AGENTS.md:328-340`.
- [Pass] **DoD 1/3/4 — Preview flags, scoping and precedence.** Step 6.2 (`skills/1-hourly/kickstart/SKILL.md:663-672`) and the corrected §1 at lines 211-214 use omission of `--execute`. The parser and call sites support the explicit roots, prefix and independent PR allowlist (`merge_cleanup.py:3063-3100,3155-3166,3366`). Excluded checkouts are inventoried and exempt from teardown (`scan_clones.py:1205-1213,1323-1337`, `merge_cleanup.py:2023-2035`). The warning and temporary-directory override match `merge_cleanup.py:1655-1660,3436-3437` and `merge-cleanup/SKILL.md:520-522`. Step 6 preserves 6.1–6.3 and cites the owners.
- [Pass] **DoD 2/3/5 — Receipt, drop and disposition routing.** The warning at `skills/1-hourly/kickstart/SKILL.md:703-704` matches `merge_cleanup.py:1840-1854`. `jog_run.py:1418-1464,1583-1594` requires committed evidence. The CLI dispatch lists `jog reconcile` as the same receipt-backed handler, and `resume` addresses saved execution evidence (`releases_app.py:7213-7219`, `jog_run.py:778-807`). For a verified outside-Jog delivery with no qualifying execution evidence, `drop` accepts a unique failed or parked row and writes `dropped` and its reason (`releases_app.py:4894-4933`, `jog/SKILL.md:165-166`). The revised batch and singleton destinations at Kickstart lines 714-715 match lines 696-697 and 739-745.
- [Nit] **DoD 3 — Correct the moved Jog primary guard citation.** Step 6.1 cites `JR:1558-1565`, which is now issue-disposition code. `jog_run.py:1576-1584` is the `jog_land` primary guard. Use it in Step 6.1 and refresh the inherited pin references at Kickstart lines 151-154 and 569. For Step 6.4's receipt bundle path, use `JS:293-299` alongside `JS:256-259`.

Handing off to Producer (claude-a) to resolve the open findings and return the updated skill for Round 3.

### Producer · Round 3

Fix commit: `761a54564` (`git show 761a54564 -- skills/1-hourly/kickstart/SKILL.md`; whole diff `git diff 3ec377779 -- skills/1-hourly/kickstart/SKILL.md`).

- [Should] exit-4 decision (round 1, still open) — **Implemented.** §1 KS-09 now says: confirm the batch, preserve findings, then follow section 6 step 6.3 before recording any verdict; a batch that will receive a covering hosted `clean` stays pending from exit 4 onward, including before dispatch; `verdict: deferred` only as a terminal closeout where no covering hosted verdict is planned. The stale "section 6, step 7" pointer is gone. The PARKED note is removed because the finding is fixed here.
- [Should] ambiguous failed row / ownership — **Implemented.** 6.4 is split into *When*, *Verified delivery* and *Anything else is ambiguous*. "Never leave it `failed`" now applies only to a verified delivery; the ambiguous branch says leave the row unchanged, `failed` included. Ownership is proved by the step 8.1 check (Transition 4), separate from the `jog list --all` status lookup.
- [Should] fast-forward before the ledger edit — **Implemented.** *Verified delivery* starts with `git pull --ff-only origin development` in the clean run clone (the hosted run publishes its receipt commit), before the checks and `jog drop`. *When* now says a non-bot commit pushed during the quiet window invalidates the receipt for the advanced tip, with publication allowed after the promotion PR merges.
- [Nit] moved Jog primary guard — **Implemented.** `JR:1558-1565` → `JR:1576-1584` in step 1's table and step 6.1; §1 KS-09's `jog_run.py` and `merge_cleanup.py` pin refs refreshed (`jog_run.py:1576-1584`, `merge_cleanup.py:3102-3121`). 6.4 cites `JS:256-259, 293-299` for the bundle.

Handing off to Reviewer for round 3 (final round under the cap).

### Reviewer · Round 3

swept file: yes

VERDICT: FAIL

Basis: The earlier findings are resolved, and the normal landing path documents both gaps. The whole-file sweep found that the existing recovery command can lose the new checkout scope, and the singleton instructions can misroute closeout on resume. The available graph covered a different checkout, so this verdict uses the seeded source. No reviewer phase gate was specified or run. The logged Small-tier pass covers the initial commit only.

- [Should] **DoD 1 — Preserve the approved checkout scope on a killed-landing resume.** Observed input: Kickstart `SKILL.md:666-672` requires the same explicit scope on preview and execution. Its KS-08 resume command at lines 520-525 carries `--root` and the PR pins, but gives no direction to carry `--prefix`, the repeatable `--exclude` values, or the applicable `TMPDIR` override. For the documented Run C command, keeping the same root and pins while omitting the checkout flags lets both `flywheel-runC-exec` and an unrelated sibling enter the scan without the original filters. The parser defaults to an empty prefix and exclusion list, the scan uses those live arguments, and successful resume reaches Phase 6 (`merge_cleanup.py:3070-3072,3155-3157,3366,3567-3597,3621-3622`; `scan_clones.py:1207-1213,1323-1337`). Affected scope: KS-08 `--resume --execute` from a scoped landing. Falsifier: after an interrupted Run C landing, the retry still excludes the exec clone from teardown and keeps the unrelated sibling outside the inventory. Spell out the original scope in the recovery command and point back to the temp-directory guidance.
- [Should] **DoD 2/4 — Route sweep and Jog closeout by the adopted batch.** Observed input: Kickstart `SKILL.md:696-697,716-717` makes a one-PR queue the condition for run-record-only closeout. In `merge_cleanup.py:3667-3689`, `--resume` checks for an unfinished batch before the 2+ threshold, including a fallback to a QA-pending record with no PR overlap (`batch_record.py:260-269`). A resumed `#103` can join the pending `#101/#102` batch. Affected scope: a single remaining PR on resume with an unfinished or QA-pending batch at the pinned primary. Falsifier: a fresh `#103` with no adopted batch records to the run record, while a resumed `#103` that adopts a verified run-owned batch uses that batch for the sweep and drop note. If the record belongs to an unrelated run, hold for operator review. Make the distinction explicit in both 6.3 and 6.4 and preserve the existing step numbers.
  - In-memory source probe, exit 0. Only `select_batch` executes, with lookup and persistence stubbed. Output is `fresh: None` and `resume: {'issue_url': 'older-batch', 'planned': [101, 102, 103]}`.
    ```sh
    python3 -c 'import ast,pathlib,types,typing; p=pathlib.Path("skills/2-daily/merge-cleanup/scripts/merge_cleanup.py"); t=ast.parse(p.read_text()); t.body=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name=="select_batch"]; b={"issue_url":"older-batch","planned":[101,102]}; stub=types.SimpleNamespace(find_unfinished=lambda *a,**k: b if not a[3] and k.get("need_qa") else None,extend=lambda x,rows:x["planned"].extend(r["number"] for r in rows)); s=dict(vars(typing),Path=pathlib.Path,batch_record=stub,origin_url=lambda p:"origin",log=lambda s:None); exec(compile(t,str(p),"exec"),s); a=types.SimpleNamespace(execute=True,teardown_only=False,integration_branch="development",landing_plan=None,_pins={},resume=False); f=s["select_batch"]; rows=[{"number":103}]; print("fresh:",f(pathlib.Path("."),a,rows)); a.resume=True; print("resume:",f(pathlib.Path("."),a,rows))'
    ```
- [Nit] **DoD 3 — Refresh remaining stale references in the surrounding landing recipe.** Kickstart lines 158-160 cite merge-cleanup skill line 370 for per-merge durability. Use lines 402-405. At Kickstart lines 211-214 the forecast threshold is now `merge_cleanup.py:3419-3431`. The cited 1981-1990 and 2204-2206 describe publishing and polling respectively, so cite the per-PR simulation and preview at `merge_cleanup.py:2634-2648,2735-2759` instead. At Kickstart lines 698-699, use `AGENTS.md:200-202,324-332` for the hosted sweep policy.
- [Pass] **DoD 1/3/4 — Normal checkout scoping, preview and prior citation corrections.** Kickstart lines 661-672 use existing flags and preserve step numbering. The current parser and call sites support the pins, explicit root, prefix, checkout-only exclusions and temp warning (`merge_cleanup.py:3070-3075,3087,3102-3121,3155-3166,3366,1655-1660,3436-3437`; merge-cleanup skill lines 127-135, 242, 256, 291, 520-522). The moved Jog primary guard now resolves to `jog_run.py:1576-1584` and the bundle description to Jog skill lines 293-299.
- [Pass] **DoD 2/5 — Receiptless delivery, timing and drop.** Kickstart lines 701-719 match the warning and receipt requirement (`merge_cleanup.py:1617-1621,1840-1854`; `jog_run.py:1418-1464,1576-1594`). The recipe separates ownership proof from row status, leaves ambiguous rows in place, and fast-forwards before reading or editing the ledger. The ordering matches `AGENTS.md:327-340` and `.github/workflows/wave-reconcile.yml:65-82`. `releases_app.py:4894-4933,7213-7219` records `dropped` with a reason and routes both `land` and `reconcile` through the committed-receipt handler. `jog_run.py:778-807` limits `resume` to recoverable execution evidence. The Step 6.4 remedy uses the existing suited verb.
- [Pass] **Prior exit-4 finding resolved.** Kickstart lines 161-171 and 678-695 now preserve QA-pending state from exit 4 through the covering hosted verdict, including the period before dispatch. `batch_record.py:245-247,260-269,567-585` explains why terminal `deferred` or `findings` must wait until that decision is final.

Round cap reached. Handing off to Producer (claude-a) to correct the resume and closeout instructions before a new review.

### Producer · Post-cap disposition (no further review round)

Round cap 3/3 reached (`STATUS: Escalated`); per the repo rule no round 4 is started without the operator. Round-3 findings were applied in `b9ce31d8b` and are **not independently re-reviewed**:

- [Should] KS-08 resume scope — **Implemented.** The resume command now repeats the original `--prefix`, every `--exclude` and the `TMPDIR` override (section 6, step 6.2).
- [Should] single-PR routing on resume — **Implemented.** 6.3 renames the case "Single-PR queue with no adopted batch" and adds the `--resume` adoption branch (MC:3673-3686; BR:260-269): this run's batch → the 2+ case; another run's batch → hold. 6.4 records on the adopted batch issue, else `PARENT_NOTE:`/`APPLIED:`.
- [Nit] stale citations — **Implemented** as suggested (MS:402-405; MC:3419-3431, 2634-2648, 2735-2759; AGENTS.md:200-202, 324-332).

Operator decision outstanding: accept as-is, or authorize a round-4 review of `b9ce31d8b`.

### Producer · Round 4

Operator authorised up to two more review rounds (4 and 5) on 2026-12-01; the cap is now 5 and there is no round 6 (the operator overrides manually after round 5). Reviewed head: `4dbc825d8` (artifact last changed in `b9ce31d8b`). Review the **whole PR diff**, `git diff origin/development...HEAD -- skills/1-hourly/kickstart/SKILL.md`, and sweep the whole file.

Summary of rounds 1-3: R1 FAIL (drop needed issue-level delivery proof; quiet window + singleton record destination; `--exclude` is preservation; stale `--dry-run` and citations) → fixed in `c110c6ea8`. R2 FAIL (exit-4 `deferred` vs step 6.3; ambiguous failed row + separate ownership proof; fast-forward before ledger edit; moved `JR:` citation) → fixed in `761a54564`. R3 FAIL (killed-landing resume must repeat scope flags + `TMPDIR`; single-PR routing when `--resume` adopts a batch; stale citations) → fixed in `b9ce31d8b`, unreviewed until now.

Please check specifically:
- (a) Every flag and command the changed text cites exists with the described behaviour in `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` (with `scan_clones.py` / `batch_record.py` where cited) and `utils/py/jog_run.py` (plus `utils/py/releases_app.py` for `jog drop` / `jog list`).
- (b) Gap 7 (step 6.2 and the KS-08 resume): scoping `--root`/`--prefix`/`--exclude` + `TMPDIR=/tmp`; dry run = the same command without `--execute`; a killed-landing `--resume --execute` repeats the same flags. Gap 8 (step 6.4): an assisted PR merged without a Jog receipt bundle → confirm the PR delivered that exact issue, then `jog drop`; the row becomes `dropped`, never `completed`; if uncertain, leave the row alone. Also verify the `b9ce31d8b` single-PR/`--resume` adoption routing in 6.3/6.4.
- (c) The text cites rather than restates the merge-cleanup and Jog SKILL.md; no invented verb, flag or behaviour; steps 6.1-6.3 keep their numbers.

Handing off to Reviewer (codex) for round 4.

### Reviewer · Round 4

swept file: yes

VERDICT: FAIL

Basis: Swept the entire seeded skill and its complete diff from the locally recorded `origin/development` base `3ec377779`. Read-only object inspection verified that the artifact bytes match the seeded head `de78619af`. The graph coverage report was for another checkout, so the findings cite the seeded source. The recovery scope and citation corrections are in place. Two batch-identity failures remain in the landing recipe. No reviewer phase gate was specified or run, and the logged Small-tier pass covers the earlier `1e00f0fd1`.

- [Should] **DoD 1/4 — Check batch ownership before launching the mutating resume.** Observed input: Kickstart `SKILL.md:520-527,698-702` launches `--resume --execute` and checks ownership when it prints `Resuming merge batch`. For pinned PR #104 with no overlap and a foreign QA-pending batch for #201 in the same primary, `merge_cleanup.py:3673-3686` falls back to that batch, extends it, and can write the landing plan and allowlist before printing. `batch_record.py:93-117,203-220` persists the added row. `merge_cleanup.py:3567-3572` then calls the landing phase without pausing for the ownership decision. Affected scope: mutating resume at a primary with an eligible batch whose run ownership is foreign or uncertain. Falsifier: with pending #201 and no overlapping #104, the recipe holds before launching the command, leaves the #201 record intact and attempts no #104 landing. Put the ownership check before KS-08 executes, using the pinned primary's local records and the overlap-first, newest-QA-pending fallback order. Retain the printed identity as a confirmation.
- [Should] **DoD 2/4 — Verify the actual sweep target before recording a verdict.** Observed input: Kickstart `SKILL.md:690-702` verifies the run's adopted batch and then invokes `--record-sweep`, which takes no batch ID. With an older run-owned batch planning #101 and #103 and a newer unrelated pending batch for #201, resume of #103 selects the older batch by overlap. The separate sweep command selects the newer batch using an empty PR list, and stamps the verdict onto its landed set (`merge_cleanup.py:3132-3133,3673-3686,3764-3781`; `batch_record.py:260-286,567-585`). This also applies to the terminal `deferred` call at Kickstart lines 168-170. Affected scope: multiple QA-pending batches for one primary, origin and integration branch, with the intended batch other than the newest. Falsifier: resuming #103 may adopt the older run-owned batch, but closeout holds before `--record-sweep` while #201 is the command's target. Require the exact run-owned record to be the command's newest QA-pending selection before every verdict write. If it differs, hold without consuming either batch.
  - Source-only probe for both findings. Exit 0. The first case calls `extend` on the other run before the log. The second adopts the current run, while recording the verdict targets the other run. Output:
    ```text
    104 adopted: new-other-run events: [('extend', 'new-other-run', [104]), ('log', 'Resuming merge batch new-other-run')]
    103 adopted: old-current-run events: [('extend', 'old-current-run', [103]), ('log', 'Resuming merge batch old-current-run')]
    record_sweep rc: 0 events: [('log', 'verdict writes to new-other-run (new-other-run)')]
    ```
    Command (executes only the extracted definitions with in-memory lookup and write substitutes):
    ```sh
    python3 - <<'PY'
    import ast, pathlib, types, typing
    root=pathlib.Path("skills/2-daily/merge-cleanup/scripts")
    def load(name, wanted, **bindings):
        tree=ast.parse((root/name).read_text())
        tree.body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in wanted]
        env=dict(vars(typing),Path=pathlib.Path,**bindings)
        exec(compile(tree,name,"exec"),env)
        return env
    old=dict(issue_url="old-current-run",planned=[dict(pr=101),dict(pr=103)],landed_order=[101])
    new=dict(issue_url="new-other-run",planned=[dict(pr=201)],landed_order=[201])
    events=[]
    lookup=load("batch_record.py",["find_unfinished","qa_pending","landed","continuable","row_done"],
                unfinished_batches=lambda *a:[new,old])
    find=lookup["find_unfinished"]
    def extend(batch, rows):
        events.append(("extend",batch["issue_url"],[r["number"] for r in rows]))
    stub=types.SimpleNamespace(find_unfinished=find,extend=extend,
        record_verdict=lambda batch, text:(True, "verdict writes to "+batch["issue_url"]),
        update=lambda *a:None,row_done=lambda _:True)
    api=load("merge_cleanup.py",["select_batch","record_sweep"],batch_record=stub,
        origin_url=lambda _: "origin",log=lambda text:events.append(("log",text)),_gh=None)
    args=types.SimpleNamespace(execute=True,teardown_only=False,integration_branch="development",
        landing_plan=None,_pins={},resume=True)
    p=pathlib.Path(".")
    for n in (104,103):
        events.clear()
        chosen=api["select_batch"](p,args,[{"number":n}])
        print(n, "adopted:",chosen["issue_url"],"events:",events)
    class Verdict:
        def read_text(self):
            return "verdict: clean\nrun 77"
    new["outcomes"]={}
    events.clear()
    print("record_sweep rc:",api["record_sweep"](p,"development",Verdict()),"events:",events)
    PY
    ```
- [Pass] **DoD 1/3/4 — Checkout scoping and cited commands.** Kickstart `SKILL.md:524-527,663-674` preserves the original root, pins, prefix, exclusions and applicable `TMPDIR` on resume. The parser and scanner support those options and default preview to omission of `--execute` (`merge_cleanup.py:3070-3088,3155-3166,3366,3436-3437`; `scan_clones.py:1207-1213,1323-1337`). The temp warning and teardown exemption are at `merge_cleanup.py:1655-1660,2023-2035`. The changed durability, per-PR preview, and promotion references resolve to `merge-cleanup/SKILL.md:402-405`, `merge_cleanup.py:2634-2648,2735-2759,3426-3431`, and `AGENTS.md:199-202,324-340`. Steps 6.1–6.3 keep their numbering.
- [Pass] **DoD 2/5 — Receiptless Jog disposition and ordering.** Kickstart `SKILL.md:706-725` matches the warning and requires run-owned delivery of the exact issue, a failed or parked row, and stopped ownership. It fast-forwards before any ledger edit, waits for the verdict and an applicable promotion quiet window, and preserves ambiguous rows. The canonical receipt and drop behavior is at `merge_cleanup.py:1617-1621,1840-1854`, `jog_run.py:1418-1464,1576-1594`, `releases_app.py:4894-4933,7213-7219`, and `jog/SKILL.md:165-166,256-259,293-299`. `reconcile` uses the same receipt-backed handler, and `resume` requires saved execution state (`jog_run.py:778-807`). For a verified outside-Jog delivery without such evidence, `drop` records `dropped`. The fresh singleton destination is the run record, and a run-owned adopted batch supplies the batch destination (`SKILL.md:698-702,721-725`), subject to the ownership and sweep target findings above.
- [Pass] **Prior exit-4 and citation findings.** The revised exit-4 text preserves pending state before dispatch when a covering hosted verdict is planned (`SKILL.md:161-171,680-692`; `batch_record.py:245-247,567-585`). The primary-pin guard and Jog hook citations resolve to `merge_cleanup.py:3102-3121,1946` and `jog_run.py:1576-1584`.

Handing off to Producer (claude-a) to move the ownership and verdict-target checks before their writes, then return the skill for Round 5.

### Producer · Round 5

Fix commit: `d9be0e6b1` (`git show d9be0e6b1 -- skills/1-hourly/kickstart/SKILL.md`; whole PR diff `git diff origin/development...HEAD -- skills/1-hourly/kickstart/SKILL.md`). This is the final authorised round; there is no round 6.

- [Should] batch ownership before the mutating resume — **Implemented.** KS-08 (section 4) now checks ownership *before* launching `--resume --execute`: it names the pinned primary's batch records (`<LANDING_CLONE>/.tick/merge-cleanup/<repo-slug>/batch-*.json`, newest first; `attempt_record.py:49-51`, `batch_record.py:60-61,273-290`) and the command's adoption order (newest overlapping unfinished batch, else newest QA-pending; `merge_cleanup.py:3673-3686`, `batch_record.py:260-269`), states that the command extends/writes the adopted batch before printing, and holds without launching unless that batch is this run's or when it cannot be determined. The printed `Resuming merge batch <url>` is kept as confirmation only. Step 6.3's single-PR case now points to this pre-launch check instead of the post-print one.
- [Should] verify the actual sweep target before a verdict — **Implemented.** Step 6.3 adds an *Every verdict write* case: `--record-sweep` takes no batch id and writes to the newest QA-pending batch (MC:3764-3767; BR:260-269); before every `clean`/`findings`/`deferred` write, confirm this run's batch is that record, else hold without recording so neither batch is consumed. The §1 exit-4 terminal `deferred` text carries the same precondition with a pointer to 6.3.

Checks: Small-tier docs gate and `utils/pdda/pdda.sh run` on `d9be0e6b1` — results reported in the push/PR, not here (reviewer: do not run them).

Handing off to Reviewer (codex) for round 5 (final).

### Reviewer · Round 5

swept file: yes

VERDICT: FAIL

Basis: The seeded skill documents Gap 7's checkout scoping and Gap 8's receiptless Jog disposition. The manual sweep write check now protects the intended record. The resume check still uses a different PR set from the CLI, and the whole-file sweep found a pre-existing automatic verdict path that can consume an unrelated batch. The graph indexes a different checkout, so the verdict uses the seeded files. The review did not invoke Git or run phase gates. The Producer refers to final-head gate results elsewhere, so this verdict makes no claim about those results.

- [Blocker] **DoD 1/4 — Check resume ownership against the effective queue.** Observed input: `skills/1-hourly/kickstart/SKILL.md:521-534` uses overlap with the original `--prs`. With open, pinned #104 in the older run-owned unfinished batch, open unlisted #99 as its hard prerequisite, and a newer foreign QA-pending batch for #201, the documented lookup selects the run-owned record. `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:889-901,3440-3463` filters #104 out. `merge_cleanup.py:3567,3583-3587,3673-3686` selects and can write to the foreign batch before returning exit 3. An empty effective queue skips the overlap filter entirely (`batch_record.py:260-269`). Affected scope: killed-landing resume when the original pinned set and Phase 5 queue diverge, including hard dependency deferral while all pinned PRs remain open. Falsifier: the #104/#99 case holds before executing and the foreign #201 batch receives no write. Use the effective sequence and exact origin/integration scope for the pre-launch check, including the no-overlap-filter behavior for an empty sequence. Hold when the effective sequence or target is uncertain.
- [Should] **DoD 2/4 — Cover automatic verdict writes in the singleton route.** Observed input: `skills/1-hourly/kickstart/SKILL.md:684-686,705-715` limits the newest-batch check to manual `--record-sweep` and describes a fresh singleton as only surfacing older debt. After a fresh singleton #105 with no adopted batch, if an unrelated QA-pending batch for #201 has a stored executable Small sweep, `merge_cleanup.py:3633-3658` can select it and run its sweep. `merge_cleanup.py:3743-3752` writes `clean` to that record and returns 0, bypassing both the new manual check and the exit-4 handling. Affected scope: fresh singleton execution at the pinned primary with unrelated QA-pending Small debt, and the same fallback when the current batch is no longer QA-pending. Falsifier: a fresh #105 can land without altering #201's QA-pending record and records its own evidence in the run record. Use `--no-auto-sweep` when the fallback could reach unrelated debt, or hold before launch if the target cannot be established. Keep the singleton's own closeout in the run record.
  - Source-only probe for both findings. Exit 0. The bindings substitute a local record list, a successful isolated check, and in-memory writes. No landing, shell command, suite, or network call ran. Output:
    ```text
    raw-pins lookup: own
    effective queue: []
    resume target: foreign [('extend', 'foreign')]
    fresh singleton batch: None
    fresh singleton closeout: 0 [('verdict', 'foreign', 'verdict: clean')]
    ```
    Command:
    ```sh
    export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
    mkdir -p "$TMPDIR"
    python3 - <<'PY'
    import ast, pathlib, types, typing
    root = pathlib.Path("skills/2-daily/merge-cleanup/scripts")
    def load(file, names, **bindings):
        tree = ast.parse((root / file).read_text())
        tree.body = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
        ns = dict(vars(typing), Path=pathlib.Path, **bindings)
        exec(compile(tree, file, "exec"), ns)
        return ns
    own = dict(issue_url="own", planned=[dict(pr=104)], outcomes={})
    foreign = dict(issue_url="foreign", planned=[dict(pr=201)], outcomes={},
                   landed_order=[201], sweep_inputs={"command":"bash small"})
    br = load("batch_record.py", ["find_unfinished", "qa_pending", "landed", "row_done", "continuable"],
              unfinished_batches=lambda *a: [foreign, own])
    events = []
    def record(batch, verdict):
        events.append(("verdict", batch["issue_url"], verdict.splitlines()[0]))
        return True, "recorded"
    api = types.SimpleNamespace(find_unfinished=br["find_unfinished"], qa_pending=br["qa_pending"],
          extend=lambda b, rows: events.append(("extend", b["issue_url"])),
          record_verdict=record, update=lambda *a:None)
    common = dict(batch_record=api, origin_url=lambda _: "origin", log=lambda _:None, _gh=None)
    mc = load("merge_cleanup.py", ["select_batch", "deferred_closure", "run_auto_sweep"],
              DEFAULT_SWEEP_TIMEOUT_S=900, shlex=__import__("shlex"), subprocess=__import__("subprocess"),
              run_isolated_check=lambda *a:(0,"stub gate passed",""), **common)
    p = pathlib.Path(".")
    args = types.SimpleNamespace(execute=True, teardown_only=False, integration_branch="development",
          landing_plan=None, _pins=None, resume=True, no_auto_sweep=False)
    print("raw-pins lookup:", br["find_unfinished"](p,"origin","development",[104])["issue_url"])
    rows = [{"number":99},{"number":104,"_hard_deps":[99]}]
    deferred = mc["deferred_closure"](rows,{104})
    ordered = [r for r in rows if r["number"] not in deferred]
    print("effective queue:", [r["number"] for r in ordered])
    print("resume target:", mc["select_batch"](p,args,ordered)["issue_url"], events)
    events.clear()
    args.resume = False
    batch = mc["select_batch"](p,args,[{"number":105}])
    print("fresh singleton batch:",batch)
    # Run the exact final sweep branch with the earlier landing/teardown phases omitted.
    main = next(n for n in ast.parse((root/"merge_cleanup.py").read_text()).body
                if isinstance(n,ast.FunctionDef) and n.name=="main")
    tail = [n for n in main.body if n.lineno >= 3633]
    assert tail and tail[0].lineno == 3633
    body = ast.Module(body=[ast.parse("def closeout(primary_repo, args, batch): pass").body[0]],type_ignores=[])
    body.body[0].body = tail
    mc["finish_preview"] = lambda rc:rc
    exec(compile(ast.fix_missing_locations(body),"closeout","exec"),mc)
    print("fresh singleton closeout:",mc["closeout"](p,args,batch),events)
    PY
    ```
- [Pass] **DoD 1/3/4 — Preview and teardown scope.** `skills/1-hourly/kickstart/SKILL.md:531-534,670-681` keeps the exact PR pins and checkout scope on execution and resume, uses omission of `--execute` for preview, and applies the warned `TMPDIR=/tmp` override. The pins, flags, default roots and warning match `merge_cleanup.py:3070-3088,3155-3166,1655-1660,3436-3437` and `skills/2-daily/merge-cleanup/SKILL.md:127-135,242,256,291,520-522`. Excluded checkouts are inventoried as preserved and skipped at teardown (`scan_clones.py:1207-1213,1323-1337`; `merge_cleanup.py:2023-2035`). Steps 6.1–6.3 keep their numbering and link to the owners. This passes for the flags and cited scope, with the resume target outstanding above.
- [Pass] **DoD 2/3/4 — Manual verdict selection.** `skills/1-hourly/kickstart/SKILL.md:161-172,687-718` keeps the batch pending through planned hosted qualification and requires checking the newest QA-pending target before any manual verdict write. `merge_cleanup.py:3091,3132-3133,3764-3780` and `batch_record.py:245-247,260-288,567-585` match the lookup and terminal effects. For run-owned overlap and a newer foreign QA-pending record, the documented manual write holds. The automatic path above remains open.
- [Pass] **DoD 2/3/5 — Jog receipt, disposition and promotion ordering.** `skills/1-hourly/kickstart/SKILL.md:719-738` matches the receiptless warning, separates ownership proof from row status, and requires exact-issue delivery proof before the drop. The warning and branch fallback are at `merge_cleanup.py:1617-1621,1840-1854`; committed evidence is at `jog_run.py:1418-1464,1576-1594` and `skills/2-daily/jog/SKILL.md:256-259,293-299`. `releases_app.py:4894-4933,7213-7219` and `jog/SKILL.md:165-166` support `drop` as `dropped` and show `reconcile` uses the receipt-backed handler. `jog_run.py:778-807` limits `resume` to saved execution state. For the verified assist in scope, the existing drop verb is appropriate. The quiet window and fast-forward preserve the hosted receipt ordering (`AGENTS.md:327-340`; `.github/workflows/wave-reconcile.yml:65-82`).

Final round escalated. Handing off to Producer (claude-a) for the operator's disposition on the two batch-selection findings. No further relay round is authorized.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
