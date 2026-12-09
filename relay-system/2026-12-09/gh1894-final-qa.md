# RELAY · GH-1894 final QA (Gemini 4 Neon)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-09.
-->

NEXT: None
STATUS: Approved
ROUND: 2 / 3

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
6. **Manual relay: commit only the relay file** (`relay(gh1894-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`, `skills/2-daily/merge-cleanup/scripts/ledger_merge.py`, `skills/2-daily/merge-cleanup/SKILL.md`, `skills/2-daily/merge-cleanup/STANDALONE.md`, `TESTS-RESULTS/2026-12-08+GH-1894/smoke.py`, `TESTS-RESULTS/2026-12-08+GH-1894/gh_stub.py`, `TESTS-RESULTS/2026-12-08+GH-1894/live-propose-groups.txt`, `PROJECT/2-WORKING/GH-1894-MERGE-CLEANUP-GROUP-PROPOSALS.md` (the approved plan). Scope: the branch diff from 76d07bbd1 to HEAD. New in merge_cleanup.py: group_eligibility_problem, format_group_proposals, run_propose_groups, _group_members_problems, group_pr_body, _ls_remote, run_group_build; changed: resolve_merge_policy, build_landing_forecast, argparse and dispatch in main. New in ledger_merge.py: propose_groups. The smoke transcript (smoke-output.txt, provenance.jsonl) is being regenerated and is added before approval. Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1894
- Reviewer model: Gemini 4 Neon (High), `gemini-4-neon-high`, via agy (operator's choice for the post-build review, replacing Codex)
- Reviewer: agy   ·   Producer: claude-a
- Started: 2026-12-09
- Definition of Done: the code implements the approved plan and the issue's seven acceptance items (listed in the plan's Acceptance section); `--propose-groups` writes nothing; `--build` refuses without the strict boolean opt-in and before any push on a moved head, a conflicting fold, an omitted prerequisite or a body/closer mismatch; it pushes only through the clone's pre-push gate (no bypass), writes its receipt only after a successful gated push at the candidate, and never turns a branch without a matching receipt into a PR; existing direct landing, `--landing-plan group` without `--build`, the forecast output and `--show-merge-policy` output are unchanged.

### Review packet (final QA)

Operational envelope: a local operator CLI against one repository; `--build` is an outward-facing write (one pushed branch and one PR), off unless the project opts in. XYZ-forge forbids new tests (AGENTS.md, GH-831): do not ask for a new suite or registry entry; verification is the existing suites plus the recorded manual smoke. Evidence already recorded: existing suites green (`gh436` 278 OK, `gh534` phase A 46 OK, B 72 OK, C 129 OK after the parity-list reorder, `gh645` 8 OK, `gh674` OK); smoke results in `TESTS-RESULTS/2026-12-08+GH-1894/smoke-output.txt`.

Questions:
1. Does `run_group_build` have any path that pushes, writes a receipt or opens a PR when it should refuse (compare against plan steps 1-9)? Name the input.
2. Can `propose_groups` emit a group whose own fold is not clean against the frozen base, or couple PRs only through ledger files?
3. Does any change alter an existing path (dispatch order in `main`, `resolve_merge_policy` output, `build_landing_forecast` for ordinary dry runs)?
4. Does the smoke observe artifacts (origin refs, trees, stub call log, receipts, hook output) rather than exit codes alone, and does each refusal case have its observed rejection?

Cite file:line. Write findings and VERDICT below; set STATUS: Approved if it passes.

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

**VERDICT:** FAIL
**Basis:** The core proposal/build design, strict opt-in, pre-push gating, and existing-path preservation are solid, but three blockers (missing committed smoke evidence `smoke-output.txt` / `provenance.jsonl`, hard-dependency cycles passing both `--build` and `--propose-groups`, and recovery returning exit 2 without reporting the published ref when a member becomes ineligible) plus four `[Should]` gaps (receipt `integration`/`ref`/schema validation, unconfirmed fresh `landing_closing_refs` read used for PR body composition, uncoupled base-conflicting PRs reported as `Direct`, and incomplete refusal assertions in `smoke.py`) block approval.

#### Findings

- **[Blocker] F1: Missing committed smoke evidence (`smoke-output.txt`, `provenance.jsonl`, `README.md`)**
  - Observed input: `ls -la TESTS-RESULTS/2026-12-08+GH-1894/` (exit 0) shows only `gh_stub.py`, `live-propose-groups.txt`, `smoke.py`, and `smoke.sh`; `read_file` on `TESTS-RESULTS/2026-12-08+GH-1894/smoke-output.txt` and `TESTS-RESULTS/2026-12-08+GH-1894/provenance.jsonl` returns `file does not exist`. This contradicts `relay-system/2026-12-09/gh1894-final-qa.md:83` ("smoke results in `TESTS-RESULTS/2026-12-08+GH-1894/smoke-output.txt`"), `PROJECT/2-WORKING/GH-1894-MERGE-CLEANUP-GROUP-PROPOSALS.md:280` (`smoke.sh`, `smoke-output.txt`, `README.md`, `provenance.jsonl`), `skills/2-daily/merge-cleanup/SKILL.md:795-796`, and `AGENTS.md` (GH-430: retain and commit `provenance.jsonl` in the same PR).
  - Affected scope: All GH-1894 acceptance and capability-table claims backed by the manual smoke run.
  - Falsifier: Committed `TESTS-RESULTS/2026-12-08+GH-1894/smoke-output.txt`, `provenance.jsonl`, and `README.md` matching the final commit with all cases A–K passing.
  - Fix: After addressing the code/smoke findings below, run `TESTS-RESULTS/2026-12-08+GH-1894/smoke.sh` against the final commit in a disposable full clone and commit `smoke-output.txt`, `provenance.jsonl`, and `README.md` under `TESTS-RESULTS/2026-12-08+GH-1894/`.

- **[Blocker] F2: Hard-dependency cycles (and self-dependencies) are accepted by `--build` and proposed as clean groups by `--propose-groups`**
  - Observed input: Non-mutating Python probes (`PYTHONDONTWRITEBYTECODE=1`, exit 0) against `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3427-3456` (`_group_members_problems`) and `skills/2-daily/merge-cleanup/scripts/ledger_merge.py:985-1095` (`propose_groups`):
    - Two open PRs `#11` (`body="Depends on #12"`) and `#12` (`body="Depends on #11"`): `PROBE1_CYCLE: {'seq': [11, 12], 'hard': {11: {12}, 12: {11}}, 'problems': []}`.
    - Self-dependency `#11` (`body="Depends on #11"`): `PROBE2_SELF: {'seq': [12, 11], 'hard': {12: set(), 11: {11}}, 'problems': []}`.
    - `propose_groups` on `[11, 12]` with `hard_deps={11: {12}, 12: {11}}` and clean `_fold`: `PROBE4_PROPOSE_CYCLE: {'groups': [{'members': [11, 12], ..., 'coupling': ['#12 depends on #11', '#11 depends on #12']}], 'direct': [], 'held': [], 'waiting': []}`.
    - Root cause: `toposort_prs.py:207-211` appends cyclic PRs in numeric order and records a cycle warning; `merge_cleanup.py:3442` and `3402` discard `warnings` into `_`. On a fresh `--build`, neither `merge_cleanup.py:3522` nor live veto `merge_cleanup.py:3641-3650` checks `seq.index(d) < seq.index(n)` (only recovery at `merge_cleanup.py:3644-3648` checks dependency ordering), so `--build` folds `#11` before `#12`, passes live veto (`live_seq == order`), pushes `group/<slug>`, and opens an aggregate PR for a cyclic dependency that Phase 5 (`merge_cleanup.py:2638`) refuses to land.
  - Affected scope: Any `--propose-groups` queue or `--build --prs` selection containing a hard-dependency edge `(n, d)` with `order.index(d) >= order.index(n)` (a cycle of length ≥1 or a dependent of a cycle).
  - Falsifier: An acyclic queue (e.g., `#221` depends on `#222` only): `seq = [222, 221]`, every edge satisfies `seq.index(d) < seq.index(n)`, so `problems` stays `[]` and both proposals and builds behave identically.
  - Fix: In `_group_members_problems` (`merge_cleanup.py:3442-3456`), verify for every `n` in `seq` and every `d` in `hard[n]` that `d in seq and seq.index(d) < seq.index(n)`, appending a cycle refusal otherwise. In `run_propose_groups` (`merge_cleanup.py:3402-3414`) / `propose_groups` (`ledger_merge.py:995-1006`), identify cyclic PRs (`d` at `index >= n`'s index, plus transitive hard dependents via `deferred_closure`) and list them under `Waiting:` (dependency cycle) instead of proposing them in a group. Add a smoke check for a cycle.

- **[Blocker] F3: `--build` recovery exits 2 ("confirmed not published") and hides the published branch/SHA when a member became ineligible before recovery**
  - Observed input:
    - Artifact contradiction: `PROJECT/2-WORKING/GH-1894-MERGE-CLEANUP-GROUP-PROPOSALS.md:192-193` ("exit 2 on a fresh build, exit 3 on a recovery naming the published ref, SHA and the violated prerequisite"), `199-200` ("If a member is now ineligible, exit 3 reporting the original ref and SHA and the reason no PR can be opened"), and `222-226` (exit 2 = confirmed not published; exit 3 = branch published, needs attention) vs `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3519-3525`, where `verify_selection` and `_group_members_problems` return `2` before checking `origin` (`_ls_remote`) or `receipt_path`.
    - Non-mutating Python probe (`PYTHONDONTWRITEBYTECODE=1`, exit 0) calling `mc.run_group_build(primary, args, policy)` with a valid `group-h.json` receipt on disk while `#221` carries a `hold` label or `isDraft=True`:
      `merge-cleanup: ERROR — REFUSING --build before any clone: #221 carries a hold (hold)`
      `merge-cleanup: ERROR — REFUSING to merge: the --prs selection no longer matches the dry run: - #221 is a draft`
      `PROBE6_RECOVERY_INELIGIBLE: {'rc_held': 2, 'rc_draft': 2}`
      Both return exit `2` without reporting `refs/heads/group/h` or its published SHA.
  - Affected scope: Any `--build` run where `refs/heads/group/<slug>` is already present on `origin` (e.g. recovery after a failed `pr create`) and a member became closed, draft, held, moved-head, off-integration, cross-repo, or acquired a hard dependency on an unlisted open PR before the recovery invocation.
  - Falsifier: A fresh `--build` where `refs/heads/group/<slug>` is absent on `origin`: any pin/eligibility/prerequisite failure still returns exit `2` before cloning.
  - Fix: Before returning exit `2` from `verify_selection` or `_group_members_problems` in `run_group_build` (`merge_cleanup.py:3519-3525`), check `_ls_remote(primary_repo, ref)` (read-only, no clone needed). If `ref` is already present on `origin` (or unreadable), report the observed remote state (`refs/heads/group/<slug> at <sha>`), the ineligibility/pin reason why no PR can be opened, and return exit `3` (retaining fast exit `2` when `ref` is absent). Add a smoke check covering a member becoming held/draft before recovery.

- **[Should] F4: Recovery ignores `receipt["integration"]` and `receipt["ref"]` and crashes on a receipt dict missing `base`/`order`**
  - Observed input: `merge_cleanup.py:3704` writes `"ref": ref` and `"integration": integration` into `group-{slug}.json`, and `merge_cleanup.py:3535` keys `receipt_path` only by `slug`. Recovery validation at `merge_cleanup.py:3583-3594` checks only `isinstance(receipt, dict)`, `candidate == remote_sha`, and `pins`, never validating `receipt.get("integration") == integration`, `receipt.get("ref") == ref`, or the presence/types of `receipt["base"]` and `receipt["order"]` (`PROBE7_RECEIPT_CHECKS: {'candidate_eq': True, 'pins_eq': True, 'integration_in_receipt': 'main', 'requested_integration': 'development'}`). A recovery invoked with a different `--integration-branch` can rebuild onto the receipt's original `main` base and open a PR targeting `development`; a receipt dict lacking `base` or `order` raises uncaught `KeyError`/`TypeError` at `merge_cleanup.py:3592` instead of returning exit `3` via `stop()`.
  - Affected scope: `--build` recovery runs when `refs/heads/group/<slug>` exists on `origin` and `group-<slug>.json` is a JSON object with mismatched `integration`/`ref` or missing/malformed `base`/`order`.
  - Falsifier: A valid recovery where `receipt["ref"] == ref`, `receipt["integration"] == integration`, `receipt["base"]` is a non-empty string, and `receipt["order"]` is a list of ints equal as a set to `pins`: passes validation and behaves identically.
  - Fix: At `merge_cleanup.py:3583-3594`, assert `receipt.get("ref") == ref`, `receipt.get("integration") == integration`, `isinstance(receipt.get("base"), str) and receipt["base"]`, and `isinstance(receipt.get("order"), list)` whose `int` elements match `set(pins)` (catching `(TypeError, ValueError)`), returning `stop(..., 3)` on failure.

- **[Should] F5: Aggregate PR body is composed and verified against an unconfirmed fresh `landing_closing_refs` read instead of confirming against `args.closes`**
  - Observed input: `PROJECT/2-WORKING/GH-1894-MERGE-CLEANUP-GROUP-PROPOSALS.md:242-247` requires the PR body to carry `Closes <owner/repo#N>` for the normalized confirmed set (`--closes`) and refuse if scanned directives differ from that confirmed set. In `merge_cleanup.py:3606-3615`, `landing_closing_refs(clone, order)` re-fetches `closes` without calling `closure_confirmation_refusal(slug_id, closes, args.closes)`, renders `body` from that `closes`, and checks `directives != closes` (despite line 3615 claiming `"differ from the confirmed set"`). A transient link change between line 3602, line 3606, and line 3634 could put an unconfirmed `Closes` line into `body`.
  - Affected scope: Any `--build` run where `landing_closing_refs` at `merge_cleanup.py:3606` returns a closing set differing from `args.closes`.
  - Falsifier: Calling `closure_confirmation_refusal(slug_id, closes, args.closes)` immediately after line 3609 proves `closes` equals the normalized `args.closes` before `group_pr_body` and `directives != closes`; matching runs are unchanged.
  - Fix: Immediately after `merge_cleanup.py:3609`, run `refusal = closure_confirmation_refusal(slug_id, closes, args.closes)` and `if refusal: return stop(refusal)`.

- **[Should] F6: `propose_groups` reports an uncoupled PR that conflicts alone with the base under `Direct` instead of `Held`**
  - Observed input:
    - Artifact contradiction: `PROJECT/2-WORKING/GH-1894-MERGE-CLEANUP-GROUP-PROPOSALS.md:120-125` specifies per-component `_conflict_hubs(component, prs, component_pairs, hard_deps)` to hold members conflicting with the base. `skills/2-daily/merge-cleanup/scripts/ledger_merge.py:1071-1074` short-circuits `if len(comp) == 1: out["direct"].append(comp[0]); continue` before `_conflict_hubs`.
    - Non-mutating Python probe (`PYTHONDONTWRITEBYTECODE=1`, exit 0) with `#1`/`#2` sharing `src/a.txt` (clean) and uncoupled `#3` (`alone.conflict=True`, `needs_review=['src/c.txt']`): `PROBE3_UNCOUPLED_BASE_CONFLICT: {'groups': [[1, 2]], 'direct': [3], 'held': []}`.
  - Affected scope: Any uncoupled eligible PR (`len(comp) == 1`) in `--propose-groups` whose `alone.conflict` is `True` against the frozen base.
  - Falsifier: An uncoupled PR that merges cleanly alone (`alone.conflict == False`, e.g. `#104` in Smoke A): removing lines 1072-1074 routes it through `_conflict_hubs` -> `clean_set=[104]` -> `settle([104])` -> `out["direct"].append(104)`, leaving clean singletons unchanged.
  - Fix: Delete lines `1072-1074` in `ledger_merge.py` so 1-member components run through `_conflict_hubs` and base-conflicting singletons appear in `Held:` with their conflict paths.

- **[Should] F7: Smoke refusal cases E, C2, K, and H3c do not assert the decisive rejection message / receipt absence**
  - Observed input: `TESTS-RESULTS/2026-12-08+GH-1894/smoke.py:331` (`E moved head`) asserts only `rc == 2 and not f.ref(...) and not creates(calls)` without checking `"live veto"` / `"#202 head moved"` in `out` (any unrelated exit-2 error would pass). Likewise `smoke.py:256, 258, 318` (K, C2) do not assert the argparse rejection message in `out`, and `smoke.py:457` (H3c) does not assert `"group-h3c.json" not in receipts()`.
  - Affected scope: Refusal proof strength in `TESTS-RESULTS/2026-12-08+GH-1894/smoke.py` (Review Packet Question 4).
  - Falsifier: Adding the rejection-text assertions (`"live veto" in out and "#202 head moved" in out` in E; parser error text in C2/K; `"group-h3c.json" not in receipts()` in H3c) fails immediately if a refusal exits for the wrong reason or writes a receipt on unknown publication.
  - Fix: Tighten those five assertions in `smoke.py` before regenerating `smoke-output.txt` and `provenance.jsonl`.

- **[Nit] N1: Mode-overlap empty-string check, recovery `--strategy` / proposal `--integration-branch`, and `shlex.quote` on `attempt-finish` hint**
  - `merge_cleanup.py:3818, 3825`: use `args.check_closers is not None` instead of truthy `args.check_closers` so `--check-closers ""` is caught by the mode-overlap check rather than falling into `run_check_closers`.
  - `merge_cleanup.py:3531-3533`: include `*(["--strategy", args.strategy] if args.strategy else [])` in `rec_cmd`; in `format_group_proposals` (`merge_cleanup.py:3369-3373`), include `--integration-branch {shlex.quote(integration)}` when `integration != "development"`.
  - `merge_cleanup.py:3691`: quote `shlex.quote(str(gr))` and `shlex.quote(str(clone))` in the printed `attempt-finish` command.

- **[Pass] Q3 — Existing paths unchanged:**
  - `merge_cleanup.py:3816-3833, 3912-3915`: new flag guards and dispatch run only when `--propose-groups`, `--group-name`, or `--build` is given; all existing modes (`--check-closers`, `--retire-published-pr`, `--record-sweep`, `--show-merge-policy`, Phase 0, early checkpoint, `--landing-plan group` without `--build`) retain their exact order and behavior.
  - `merge_cleanup.py:586-591, 623-628`: `resolve_merge_policy` enforces strict `type(...) is not bool` on `group_build` and omits `"group_build"` when absent from `.merge-cleanup.json`, leaving `--show-merge-policy` JSON unchanged.
  - `merge_cleanup.py:933-990, 4209-4210`: `build_landing_forecast` with default `propose_files=None` does not attach `"proposal"` or alter ordinary dry-run forecast output.

- **[Pass] Q2 (partial) — Read-only proposals, ledger-file decoupling, and clean-fold invariant:**
  - `merge_cleanup.py:3393-3424, 952`: `run_propose_groups` reads only (`gh pr list`, temporary no-checkout clone) and writes nothing to primary, `.tick/`, origin, or GitHub.
  - `ledger_merge.py:1006, 1015`: `excluded = ledger_repair_paths(clone) | B1_EXCLUDED` ensures ledger/changelog files alone never couple PRs.
  - `ledger_merge.py:1049-1059`: `settle()` appends to `out["groups"]` only when `_fold()` marks every member `"clean"` against `out["base_sha"]` (modulo F2 cycle ordering and F6 uncoupled base conflicts).

- **[Pass] Q1 (partial) — Opt-in, strict pre-push gate, no bypass, and receipt-gated PR creation:**
  - `merge_cleanup.py:3499-3506`: refuses before any clone without strict boolean `"group_build": true` or when `--landing-reason` carries a closing keyword.
  - `merge_cleanup.py:3558-3562, 3656-3674`: requires `githooks/install.sh` with no vendored-host exemption, strips `XYZ_SKIP_PREPUSH`, re-verifies gate wiring before push, reserves/finishes a manual attempt via `gate_receipt.py`, and pushes with creation-only `--force-with-lease={ref}:`.
  - `merge_cleanup.py:3680-3681, 3695-3710, 3583-3588`: writes `group-{slug}.json` only when `push.returncode == 0` and `_ls_remote` reads back `cand`, and refuses receiptless or mismatched remote branches (gaps are F2, F3, F4, F5).

- **[Pass] Docs, parity anchor, and whole-file sweep:**
  - `skills/2-daily/merge-cleanup/SKILL.md:109-113, 323, 340-380, 795-796, 803, 890-894` and `skills/2-daily/merge-cleanup/STANDALONE.md:22` align with the plan; `SKILL.md` frontmatter `description` is 543 chars (`PROBE5_DESC_LEN: 543`), and `TestParityGuard`'s `--landing-reason.` anchor (`test/gh534_phase_c_tests.py:975`) is preserved at `SKILL.md:803`.
  - Swept full files (`merge_cleanup.py:1-4633`, `ledger_merge.py:1-1095`, `SKILL.md:1-957`, `STANDALONE.md:1-155`, `smoke.py:1-479`, `gh_stub.py:1-88`, `PROJECT/2-WORKING/GH-1894-MERGE-CLEANUP-GROUP-PROPOSALS.md:1-353`); no critical or high pre-existing defects found in untouched code.

Handing off to Producer (`claude-a`) — address F1–F7 (and N1), regenerate and commit `smoke-output.txt` / `provenance.jsonl` / `README.md`, then return for Round 2.

### Producer · Round 1 dispositions

Producer: claude-a (Claude Opus 5.5, `claude-opus-5-5`). Fix commit `0bc41bf8d`.

- **F1 Implemented.** `TESTS-RESULTS/2026-12-08+GH-1894/README.md` added; `smoke-output.txt` and `provenance.jsonl` are regenerated from the fix commit and committed with this block (the earlier run was stopped because it tested pre-fix code).
- **F2 Implemented.** `_group_members_problems` now refuses any member whose hard dependency does not precede it in the sequence ("dependency cycle"); `run_propose_groups` marks a PR whose hard dependency does not precede it in the full open-PR order as not eligible ("is in a hard-dependency cycle"), so it and its dependents are never grouped. Smoke A4 (proposals) and C4 (build) added.
- **F3 Implemented.** A refusal before the clone now reads `group/<slug>` on origin first: absent → exit 2 as before; present or unreadable → exit 3 naming the ref, its SHA and why no PR can be opened. Smoke H4 added (a member held before recovery → exit 3 naming the published ref, no `pr create`).
- **F4 Implemented.** Recovery validates the receipt's `ref`, `integration`, a non-empty `base`, and an `order` whose members equal the pins; anything else (including missing keys) → exit 3 through `stop()`.
- **F5 Implemented.** The fresh `landing_closing_refs` set is confirmed with `closure_confirmation_refusal(slug, closes, args.closes)` before the body is composed.
- **F6 Implemented.** The single-member short-circuit is removed; a singleton now goes through `_conflict_hubs`, so a PR that conflicts alone with the base is held with its paths, and a clean singleton is still direct.
- **F7 Implemented.** E asserts `live veto` and `#202 head moved`; C2 and K assert the parser message; H3c asserts no `group-h3c.json` receipt.
- **N1 Implemented.** `--check-closers` overlap uses `is not None`; the recovery command carries `--strategy` when given; proposals print `--integration-branch` when it is not `development`; the `attempt-finish` hint quotes its paths.
- **Evidence.** Follow-up commit `d6fdc47ac` names both ends of a dependency cycle and logs the pre-push gate's own result lines (smoke A4 and D asked for them). Smoke on `d6fdc47ac`: `SUMMARY: 51/51 passed` (`TESTS-RESULTS/2026-12-08+GH-1894/smoke-output.txt`, `provenance.jsonl`). Suites on `0bc41bf8d`: `gh534` phase C 129 OK, `gh436` 278 OK.

### Reviewer · Round 2

swept file: yes

**VERDICT:** PASS
**Basis:** All seven Round 1 findings (F1–F7) and N1 are implemented and verified with direct source citations and non-mutating probes; committed smoke evidence (`TESTS-RESULTS/2026-12-08+GH-1894/smoke-output.txt`, `provenance.jsonl`, `README.md`) records 51/51 passing checks on `d6fdc47ac`, existing paths and policy output remain unchanged, and a full-file sweep across every in-scope file found no remaining defects.

#### Findings

- **[Pass] F1 closed — Committed smoke evidence present and consistent:**
  - `TESTS-RESULTS/2026-12-08+GH-1894/README.md:1-29`, `smoke-output.txt:1-555` (`@ d6fdc47ac45e417a7c6f26511f69ed845f76223f`, `SUMMARY: 51/51 passed`), `provenance.jsonl:1-51` (51 JSONL lines, all `"ok": true`), and `live-propose-groups.txt:1-3` are committed and match (`PROBE_F1_EVIDENCE` exit 0: `prov_count=51`, `prov_all_ok=True`, `pass_lines=51`, `fail_lines=0`, `readme_exists=True`).

- **[Pass] F2 closed — Hard-dependency cycles and self-dependencies refused in both `--build` and `--propose-groups`:**
  - `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3465-3468`: `_group_members_problems` refuses any member whose hard dependency does not precede it in `seq` (`d not in seq or seq.index(d) >= seq.index(n)`). Verified via non-mutating probe (`PROBE_F2_2CYC`, `PROBE_F2_3CYC_A`, `PROBE_F2_SELF`, exit 0) and Smoke C4 (`TESTS-RESULTS/2026-12-08+GH-1894/smoke.py:338-342`, `smoke-output.txt:304-307`).
  - `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3407-3416`: `run_propose_groups` marks both ends of any back edge as `"is in a hard-dependency cycle"`, and `deferred_closure` transitivity keeps any remaining cycle members and downstream dependents out of groups (`Waiting:`). Verified via `PROBE_F2_PROPOSE_3CYC` (exit 0: 3-node cycle `#11/#12/#13` + dependent `#14` never grouped; independent `#15` direct) and Smoke A4 (`smoke.py:276-280`, `smoke-output.txt:199-211`).

- **[Pass] F3 closed — Recovery exits 3 naming published ref/SHA on pre-clone ineligibility or pin refusal:**
  - `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3532-3546`: `early_refusal` checks `_ls_remote(primary_repo, ref)` before returning exit 2; absent returns exit 2, while present or unreadable returns exit 3 naming `ref`, its observed SHA (or `unreadable on origin`), and the refusal reason. Verified via `PROBE_F3_RECOVERY_RC` (exit 0: `{'present': 3, 'absent': 2, 'unreadable': 3}`) and Smoke H4 (`smoke.py:446-457`, `smoke-output.txt:470-473`).

- **[Pass] F4 closed — Recovery receipt validates `ref`, `integration`, `base`, and `order` cleanly:**
  - `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3613-3620`: validates `receipt.get("ref") == ref`, `receipt.get("integration") == integration`, `isinstance(base, str) and bool(base)`, and `sorted(order) == sorted(pins)` inside `try/except (KeyError, TypeError, ValueError)`, returning `stop(..., 3)` on mismatch or malformed keys. Verified via `PROBE_F4_*` (exit 0: all 7 malformed/mismatched variants return exit 3 cleanly without unhandled exceptions).

- **[Pass] F5 closed — Fresh `landing_closing_refs` confirmed against `args.closes` before PR body composition:**
  - `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3638-3641`: calls `closure_confirmation_refusal(slug_id, closes, args.closes)` before `group_pr_body()` and `directives != closes`. Verified via `PROBE_F5_MISMATCH` (exit 0: `rc: 2`, `body_called: False`).

- **[Pass] F6 closed — Uncoupled base-conflicting singleton held instead of direct:**
  - `skills/2-daily/merge-cleanup/scripts/ledger_merge.py:1071-1087`: 1-member components now pass through `_conflict_hubs`, holding base-conflicting singletons with their conflict paths while clean singletons remain `Direct`. Verified via `PROBE_F6_SINGLETON` (exit 0: `groups: [[1, 2]]`, `direct: [4]`, `held: [{'pr': 3, 'reason': 'conflicts with the base on src/c.txt'}]`).

- **[Pass] F7 closed — Smoke refusal assertions and artifact observations tightened:**
  - `TESTS-RESULTS/2026-12-08+GH-1894/smoke.py:256, 258, 328, 346, 485` assert decisive rejection text for K, C2, and E (`"live veto" in out and "#202 head moved" in out`) and `"group-h3c.json" not in receipts()` for H3c; new cases A4 (`smoke.py:279-280`), C4 (`smoke.py:341`), and H4 (`smoke.py:456-457`) verify refusal messages and remote/stub state. D (`smoke.py:375-376`, `smoke-output.txt:341-342`) logs and asserts the real pre-push gate pass lines (`merge_cleanup.py:3743-3745`).

- **[Pass] N1 closed — Mode-overlap empty `--check-closers`, recovery `--strategy`, proposal `--integration-branch`, and `attempt-finish` path quoting:**
  - `merge_cleanup.py:3852, 3859` (`args.check_closers is not None`, verified by `PROBE_N1_EMPTY_CHECK_CLOSERS` exit 2); `merge_cleanup.py:3555` (`--strategy` forwarded in `rec_cmd`); `merge_cleanup.py:3363-3364` (`--integration-branch` emitted when non-default, verified by `PROBE_N1_INTEGRATION_IN_FMT`); `merge_cleanup.py:3723` (`shlex.quote(str(gr))` and `shlex.quote(str(clone))`, observed in `smoke-output.txt:525`).

- **[Pass] Q1–Q4, docs, and whole-file sweep:**
  - Q1 (`merge_cleanup.py:3506-3782`): strict opt-in (`policy.get("group_build") is not True`), no-bypass gated push (`XYZ_SKIP_PREPUSH` stripped, `githooks/install.sh` required with no vendored exemption, manual attempt reservation via `gate_receipt.py`), receipt written only after `push.returncode == 0` and `_ls_remote` readback at `cand`, receiptless/mismatched branches never turned into PRs.
  - Q2 (`merge_cleanup.py:3395-3433`, `ledger_merge.py:985-1092`): `--propose-groups` writes nothing (`smoke-output.txt:23-25`), excludes `ledger_repair_paths(clone) | B1_EXCLUDED`, and emits a group only when `_fold` is all-clean on `base_sha`.
  - Q3 (`merge_cleanup.py:586-628, 933-990, 3849-3950`, `smoke-output.txt:44-198`): existing direct landing, `--landing-plan group` checklist without `--build`, forecast output, and `--show-merge-policy` JSON are unchanged.
  - Docs & full sweep: `skills/2-daily/merge-cleanup/SKILL.md:1-957` (frontmatter `description` 543 chars, `PROBE_DESC_LEN: 543`), `STANDALONE.md:1-155`, `merge_cleanup.py:1-4666`, `ledger_merge.py:1-1092`, `toposort_prs.py:1-279`, `PROJECT/2-WORKING/GH-1894-MERGE-CLEANUP-GROUP-PROPOSALS.md:1-353`, and `TESTS-RESULTS/2026-12-08+GH-1894/{smoke.py,smoke.sh,gh_stub.py,README.md,smoke-output.txt,provenance.jsonl,live-propose-groups.txt}` swept in full; no remaining issues found.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-09T19:10:22Z
task: RELAY-gh1894-final-qa
reviewer: agy
status: Approved
reviewed-head: 73198d705a225bd74fccd615cd246deb8fe397af
added-range: 30651+6578
added-sha256: 1544b645f9b4a86a9c2f76227016b297589183169faf2c32f73e2b464abc4d19
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
