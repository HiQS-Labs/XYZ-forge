# RELAY · GH-1750 Kickstart §6 gaps 7-8 docs review
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-01.
-->

NEXT: Reviewer
STATUS: Open
ROUND: 2 / 3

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

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
