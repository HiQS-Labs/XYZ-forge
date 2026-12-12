# RELAY · GH-1904 plan QA: merge-cleanup --plan mode
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-12.
-->

NEXT: Producer
STATUS: Approved
ROUND: 4 / 6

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
6. **Manual relay: commit only the relay file** (`relay(gh1904-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1904-MERGE-PLAN-MODE.md` (a plan; no code is written yet)
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-12
- Definition of Done: the plan is safe to build as written. See "Review brief" below.

### Review brief

**Step 1, before reading anything else (paraphrase first).** From the plan document alone, write 2–5
sentences each under **What this proposes** and **How the existing system works, per this document**,
and a short **What it's not**. Label anything you inferred. Only then continue.

**Step 2, source-backed review.** Requirements: GitHub issue HiQS-Labs/XYZ-forge#1904, Delivery 1 only
(its "Features" F1, F2, F3, F7, the Delivery 1 part of F4, and the Delivery 1 acceptance list). You
cannot reach the network; the plan restates the Delivery 1 rules in "Plan" and "Verdict rules", so grade
against those. Source to read: `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` (`run_propose_groups`
near line 3428, `group_eligibility_problem` near 3341, `deferred_closure` near 909, `main` dispatch near
3836–4000), `toposort_prs.py`, `ledger_merge.py` (`propose_groups`), and `AGENTS.md` (*No new tests*).

**Operational envelope.** A read-only operator CLI mode used once a day on two repositories. It prints
text and writes nothing. Grade against the stated requirements and commensurate complexity; do not ask
for machinery, configuration keys or test suites the plan's evidence does not call for. This repo forbids
new test files and suites (GH-831); verification is by manual checks recorded under `TESTS-RESULTS/`.

**Questions.**
1. Are the plan's claims about the code true at the cited places? Name any that is wrong.
2. Verdict rules: is there an input where the stated order gives a wrong or contradictory state (for
   example a PR that is both changes-requested and approved on the head, or a block receipt followed by
   a later pass receipt on the same head)? Give the concrete input.
3. Receipt parsing: the regexes and the "hex token that is a prefix of the head SHA" rule. Name a
   realistic comment that would be counted wrongly, if one exists.
4. Pins: does "READY minus `deferred_closure` over the READY set" keep a READY child off the `--prs`
   line when its hard prerequisite is not READY? Check against the real function.
5. Step 4 refactor: can the proposal-building body of `run_propose_groups` be shared without changing
   `--propose-groups` output? Name what would break.
6. For each verification row V1–V11: what stops an unchanged or wrong implementation from passing it?
   Name any row that a no-op change would pass.
7. Does the plan build a second copy of anything that already exists (PR discovery, sort, hold rule,
   CI reading)? In particular, is there an existing helper that already turns `statusCheckRollup` into
   pass, fail or pending?
8. Is anything in the plan more than Delivery 1 needs, or is a Delivery 1 requirement missing?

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

Delivery 1 adds a read-only `merge_cleanup.py --plan` mode that gathers facts about every open PR and prints a mechanical verdict with reasons. It presents the merge order, eligible head pins, and the existing group proposal with stable membership keys. The thin `merge-prepare` skill walks the caller through rulings, prioritization, and writing the daily plan.

**How the existing system works, per this document**

The existing list call supplies the queue, and the sorter annotates hard dependencies. The group mode applies its own eligibility and dependency checks, then forecasts groups, while the daily planning agent evaluates reviews and receipts by hand. The document says group mode returns before checkout scanning and that the Jog warning precedes mode dispatch.

**What it's not**

Delivery 2 owns publishing, snapshots and deltas. Review independence, the top three, and repo-specific decisions remain with the caller. Execute behavior and group builds are outside the change.

swept file: yes

VERDICT: FAIL

Basis: Reviewed the whole seeded plan against its local Delivery 1 restatement and checked the named source seams. As written, the plan can recommend pins with cyclic prerequisites, treat incidental comments as approvals, and hide unreadable review data. The JSON and read-only verification also need stronger witnesses. No phase gate is configured in this turn. The live smoke and implementation gates remain [Unverified — needs clone run].

References below use **Plan** for `PROJECT/2-WORKING/GH-1904-MERGE-PLAN-MODE.md` and bare script names for files under `skills/2-daily/merge-cleanup/scripts/`.

- [Blocker] Separate missing evidence from an unreadable evidence source.  
  Observed input: An otherwise eligible PR with passing CI and a failed detail read has no known current evidence. Plan:101–103 marks the fetch unreadable, but Plan:124–132 can select the earlier “no review or receipt” NOT READY reason before reaching NEEDS RULING. V6-style empty data and a failed read therefore look alike.  
  Affected scope: Otherwise eligible PRs with unreadable review detail and no independently known NOT READY reason.  
  Falsifier: The same green PR with a failed detail read and then with a successful empty review response gives NEEDS RULING / “review data unreadable” and NOT READY / “no review or receipt,” respectively. Gate the absence inference on a successful read. Explicitly retain the earlier HOLD and known CI failure behavior.

- [Blocker] Require the verdict and SHA to identify the same review receipt.  
  Observed input: For head `abcdef0…`, the exact Plan:138–142 regexes mark “LGTM on abcdef0; rerun CI before merging.” as pass and “Fix at abcdef0 addresses the prior BLOCK on 1111111.” as block (probe below). With green CI and no other evidence, the former can pin a conditional remark and the latter can veto the new head based on an old one. A seven-character token can also resolve to both `abcdef011…` and `abcdef022…` under the stated current/stale prefix rules.  
  Affected scope: Free-form SHA mentions, quoted/conditional verdict words, multi-SHA comments and ambiguous abbreviated SHAs.  
  Falsifier: Both prose examples stay informational, an ambiguous abbreviation supplies no current evidence, and a receipt matching the observed leading `PASS (0 Blockers)` or `BLOCK (1)` form with one unambiguously identified reviewed SHA changes the corresponding head's verdict. Constrain recognition to the observed receipt header and associate its reviewed SHA with that verdict. Preserve raw comments as facts.

- [Blocker] Specify the full discovered queue as the first closure argument and exclude hard cycles from pin eligibility.  
  Observed input: The exact helper returns `[7,8]` with full rows and eligible `{8}` when #8 depends on ineligible #7, but returns `[]` if passed only READY rows. It also returns `[]` when both #7 and #8 are READY and depend on each other (probe below). Plan:105–107 can therefore emit both as pins despite having no valid order. `toposort_prs.py:206–214` appends cycle members in numeric order. The old proposer explicitly removes them at `merge_cleanup.py:3441–3451`.  
  Affected scope: READY rows with ineligible hard prerequisites or with hard cycles in their prerequisite chain.  
  Falsifier: A green #8 is absent from pins and says it is waiting on non-READY #7. An all-green #7↔#8 cycle and its hard descendants are absent with reasons, while an unrelated green PR stays pinned. Reuse the existing cycle helper before `deferred_closure(all_ordered, eligible)`; preserve the full sequence for display.

- [Should] Bind PR detail to the list head before using it for verdicts and containment.  
  Observed input: The list collects `headRefOid` and CI together in `toposort_prs.py:30–39`. The later read in Plan:101–104 omits `headRefOid`, although it supplies unversioned `reviewDecision` and the commit list used at Plan:97–98. For replayed list head A with green CI, detail from head B after an update can still return an old approval at A and a newer decision about B. The plan can label A READY while borrowing review state from B and can report containment from B against A's row.  
  Affected scope: List/detail pairs with a different head or an unusable head in the detail response. This mismatch can be represented directly as two saved responses.  
  Falsifier: Replay list A/detail B and show the row cannot supply a READY pin or a containment claim from B. Replay matching A/A with green CI and current approval and show the pin remains. Request the detail head and treat mismatches as unknown evidence, with an explicit reason.

- [Should] Define CI rollup precedence and use JSON-safe diagnostics.  
  Observed input: Plan:93–94 names four buckets but supplies no mapping. The existing inline reader at `toposort_prs.py:224–233` displays PASS on an empty rollup, an active CheckRun with empty conclusion, and a cancelled CheckRun (probe below). Blind extraction would defeat Plan:130. Separately, a canned first attempt returning “connection reset” followed by success reaches stdout logging through `merge_cleanup.py:239–254,547–548,734–749`; the forecast also calls that retry helper at `merge_cleanup.py:952–967`. Suppressing the Jog warning in Plan:113–114 does not make stdout one JSON value.  
  Affected scope: Non-success/empty rollups and JSON output after a transient retry.  
  Falsifier: Manual replays discriminate passing, failing, active and absent rollups, including a mixed failing/active case, and parse the entire stdout after a retry while retaining the diagnostic on stderr. Document the relevant CheckRun and status-context fields plus precedence. Share rollup normalization where semantics agree, or document the existing display's different contract. The execution helpers use a different source, `gh pr checks --json name,bucket` (`merge_cleanup.py:1104–1174`).

- [Should] Put exclusive plan dispatch ahead of the existing mode-specific paths and state the discovery-cap behavior.  
  Observed input: Plan:64 says the Jog warning precedes every mode, but `--check-closers` returns first at `merge_cleanup.py:3922–3931`. Plan:65,113–114 place plan beside group dispatch, after the primary guard and merge-policy parse. A configured Jog path pointing to a removed folder raises from `utils/py/harness_paths.py:165–174` and returns 2 at `merge_cleanup.py:3943–3959` before any warning can be skipped. A malformed `.merge-cleanup.json` also returns 2 ahead of that seam (`merge_cleanup.py:574–588,3989–3998`). The proposer guard at `merge_cleanup.py:3901–3905` also omits `--checkout`, which can divert dispatch at 3960–3969. Finally, Plan:17,105 promise every open PR, whereas the list caps at 1000 (`toposort_prs.py:30–35`) and the proposer already refuses that boundary (`merge_cleanup.py:3437–3440`).  
  Affected scope: Plan mode on otherwise readable repos with stale primary binding or unusable writer policy, mixed mode switches, and saturated discovery.  
  Falsifier: A valid plan invocation with a stale primary binding still prints the plan; mixed `--plan --propose-groups` and `--plan --checkout PATH` exit 2 at argument validation; a 1000-row replay is explicitly incomplete and emits no pins. Specify the plan-only branch after argument validation and basic path resolution. Keep the legacy proposer dispatch and cap behavior intact.

- [Pass] Verdict precedence is deliberate for explicit negatives. Under Plan:124–142, an outstanding changes request wins over another reviewer's current approval. With no other negative and a non-author same-head PASS after a BLOCK, the newer receipt wins; reversing timestamps reverses that outcome. Retain both cases as manual witnesses and define “latest” from the returned chronology rather than incidental iteration order. Also clarify that HOLD reports the first reason when reusing `group_eligibility_problem` (early returns at `merge_cleanup.py:3341–3354`), or amend Plan:124–125's promise to list every matching reason.

- [Pass] A proposal calculation helper can preserve output. The existing list/retry, sorter and hold rule match Plan:59–63 (`toposort_prs.py:30–49,175–183,206–214`; `merge_cleanup.py:734–750,3341–3354,3428–3468)). Pass the ordered full queue into the shared calculation and keep legacy printing and exit codes at their current seams. Preserve cycle exclusion, hard ordering, waiting-list prepend and both incomplete forms (`merge_cleanup.py:3418–3424,3442–3467`; `ledger_merge.py:995–1005,1049–1063`). Restricting the shared proposal to READY, adding stable keys to the legacy formatter, or merging its queue with the pin forecast when membership differs changes existing output. Keep the proposal advisory and the original build path separate. The inline CI formatter discrepancy above is the pre-existing behavior the plan would encounter. No Delivery 2 work is needed. Issue-only evidence is outside the local review.

#### Verification sweep

- [Should] Tighten the existing rows with manual replay and retained `provenance.jsonl` (Plan:145–163, `AGENTS.md:140–147,181–186`).  
  Observed input: V6's zero-ready draft accepts an always-empty pins renderer. V7 accepts an invocation that makes no calls, and checking only GitHub calls and `.tick` leaves repository writes elsewhere unobserved. The forecast intentionally creates a temporary clone and fetches refs in it (`merge_cleanup.py:948–973`), so the accurate guarantee is no persistent changes or remote writes. V9 equality accepts an unchanged legacy mode or two empty captures. V10 parsing accepts `{}`. V11 can pass unchanged because it is a regression gate.  
  Affected scope: The manual acceptance evidence for the new mode and the legacy refactor.  
  Falsifier: A no-op emitter, empty capture, missing expected call, dropped stable key, or mutated persisted file fails at least one identified row. Use these discriminators:
  - **V1** Pin a nonempty saved input and specific expected mechanical outcomes. Compare PR numbers, verdicts and reasons; bound “caller-owned” exceptions to named judgment cases.
  - **V2** Keep the older-head/current-head mutation with all other gates green and assert both verdict and pin membership.
  - **V3** Keep the three distinct receipt cases and add the same-head recency pair, the conditional/old-block examples and the changes-requested/approved overlap.
  - **V4** Assert the child is present in the sequence with the waiting reason and absent from pins. Flip only the prerequisite to READY and assert both exact pins in order. Add the small cyclic case above.
  - **V5** Require green CI and approval on the contained integration PR. Remove just its SHA from the other verified commit list and require READY. Assert no containment reason for the stacked control, which may legitimately be HOLD.
  - **V6** Assert the row, its draft reason and exit 0; pair the empty case with one eligible positive pin outside the draft row.
  - **V7** Require successful nonempty output plus the expected list/view calls, and compare primary-tree state including any pre-existing `.tick` contents and local refs before/after. Temporary forecast activity belongs outside the primary.
  - **V8** Run conflicts one at a time and require the plan-specific argument diagnostic and no discovery; exit 2 alone passes on the old parser's unknown `--plan` flag. Use the same primary on a positive control.
  - **V9** Check successful, nonempty baseline and candidate stdout on a fixture with an actual group and an excluded or waiting row; compare bytes. Exercise fallback separately and assert stable keys on the same proposal only in plan output.
  - **V10** Require complete stdout to parse with the expected rows, reasons, sequence, pin and proposal fields, alongside the two live smokes. Use a saved successful and failed forecast to witness both group outcomes; a live queue need not contain a group.
  - **V11** Keep the existing suite and final-diff gate for regression coverage. Existing pin and primary checks include `test/gh436-merge-cleanup.py:1645,1851,1885`; new acceptance value comes from the manual replays above.

#### Read-only probe receipt

Executed the following command from the relay worktree. It reads the plan and extracts three pure source functions into memory. Exit 0.

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
python3 - <<'PY'
import ast, re
from pathlib import Path
from typing import Any, Dict, List, Set
root = Path("skills/2-daily/merge-cleanup/scripts")
for name, names in [("merge_cleanup", {"deferred_closure", "_hard_cycle_members"}), ("toposort_prs", {"format_pr_table"})]:
    nodes = [n for n in ast.parse((root / (name + ".py")).read_text()).body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert len(nodes) == len(names)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), name, "exec"))
rows = [{"number": 7, "_hard_deps": [8]}, {"number": 8, "_hard_deps": [7]}]
print("cycle:", sorted(deferred_closure(rows, {7, 8})), sorted(_hard_cycle_members(rows)))
print("full / filtered:", sorted(deferred_closure(rows, {8})), sorted(deferred_closure(rows[1:], {8})))
for rollup in ([], [{"status": "IN_PROGRESS", "conclusion": ""}], [{"status": "COMPLETED", "conclusion": "CANCELLED"}]):
    print("rollup:", repr(rollup), format_pr_table([{"number": 7, "statusCheckRollup": rollup}]).splitlines()[-1].split("|")[7].strip())
doc = Path("PROJECT/2-WORKING/GH-1904-MERGE-PLAN-MODE.md")
block, passed = re.findall(r"\x60([^\x60]+)\x60", doc.read_text().splitlines()[140])
for body in ("PASS abcdef0", "LGTM on abcdef0; rerun CI before merging.", "Fix at abcdef0 addresses the prior BLOCK on 1111111."):
    print("receipt:", repr(body), bool(re.search(block, body)), bool(re.search(passed, body)))
PY
```

```text
cycle: [] [7, 8]
full / filtered: [7, 8] []
rollup: [] PASS
rollup: [{'status': 'IN_PROGRESS', 'conclusion': ''}] PASS
rollup: [{'status': 'COMPLETED', 'conclusion': 'CANCELLED'}] PASS
receipt: 'PASS abcdef0' False True
receipt: 'LGTM on abcdef0; rerun CI before merging.' False True  [Unverified — no citation]
receipt: 'Fix at abcdef0 addresses the prior BLOCK on 1111111.' True False
```

Handing off to Producer (claude-a) to revise the plan and disposition the findings.

### Producer · Round 2

Plan revised in `PROJECT/2-WORKING/GH-1904-MERGE-PLAN-MODE.md` (sections Plan, Verdict rules, CI rule, Verification). Dispositions:

1. [Blocker] Unreadable vs missing evidence — **Implemented.** Absence-of-evidence and changes-requested reasons apply only when the detail is usable. A green PR with a failed detail read is NEEDS RULING "review data unreadable"; HOLD and CI reasons still apply first (Verdict rules table and the sentence under it; V7).
2. [Blocker] Verdict and SHA must identify one receipt — **Modified, stricter than asked.** Checked three more live PRs (XYZ-forge #1900, #1893, #1882): receipt headings vary ("Final review re-run on the new head: Changes Requested", "Head reviewed:", "FYI · PASS", "Operator approval by manual override"). No closed header form covers them, so the script now reads **no** verdict word from any comment. A receipt candidate is a non-bot comment naming exactly one PR commit by full 40-character SHA; a current-head candidate without a counted approval is NEEDS RULING and shows author and first line. Both of your prose examples become ordinary comments (abbreviated SHA), and the ambiguous-prefix case cannot arise (V3 b, c). READY now requires a counted GitHub approval on the head.
3. [Blocker] Full queue and cycles — **Implemented.** `ready` excludes `_hard_cycle_members(all_ordered)`, then `deferred_closure(all_ordered, ready)` with the full ordered queue (Plan step 3; V4 including the cycle and the unrelated PR).
4. [Should] Bind detail to the list head — **Implemented.** The detail read requests `headRefOid`; a mismatch is "head moved during the read": no evidence, no absence reason, no containment, NEEDS RULING (Plan step 2; V7).
5. [Should] CI precedence and JSON-safe diagnostics — **Implemented.** New "CI rule" section with field names and precedence, unknown values read as pending; the display reader in `toposort_prs.py` is left alone with its different contract stated. Diagnostics go to stderr during the plan run (Plan step 3; V8, V12).
6. [Should] Dispatch placement and discovery cap — **Implemented.** `--plan` branches after argument validation and path resolution, before the Jog binding and policy parse; `--propose-groups` and `--checkout` added to the refusal list; a list at the cap is incomplete, exit 2, no pins (Plan steps 3 and 5; V10).
7. [Pass] note on HOLD — **Implemented.** HOLD reports the helper's one reason; "latest" review is by GitHub's returned order (Verdict rules).
8. [Pass] note on the shared helper — **Implemented as described.** The helper takes the ordered full queue; legacy fetch, cap check, printing and exit codes stay in `run_propose_groups`; keys are added only by the `--plan` formatter; the proposal and the pin forecast stay separate (Plan step 4; V11).
9. [Should] Verification sweep — **Implemented.** Rows rewritten as V1–V14 with exact expected numbers, states and reasons, positive controls, primary-tree before/after comparison, the plan-specific refusal message, a byte comparison on a replay with a real group, and full-stdout JSON parsing. `provenance.jsonl` is recorded.

Handing off to Reviewer (codex): re-review the revised plan.

### Reviewer · Round 2

**What this proposes**

Delivery 1 adds a read-only plan command that reports the state of each open PR, pins eligible heads, and prints the existing group proposal with stable membership keys. The revised plan treats comment receipts as candidates for human judgment and requires a current GitHub approval for READY. The thin skill takes the output through operator rulings and the daily plan.

**How the existing system works, per this document**

The current list call gets open PRs, and the sorter annotates hard dependencies. The group proposer applies its existing eligibility and dependency rules, then forecasts the resulting queue. Today the daily planning agent interprets head coverage and review receipts manually.

**What it's not**

Publishing, snapshots and deltas belong to Delivery 2. The caller owns review independence, repo-specific rulings and the top three. Existing execute and group-build behavior are outside Delivery 1.

swept file: yes

References use **Plan** for `PROJECT/2-WORKING/GH-1904-MERGE-PLAN-MODE.md` and script names relative to `skills/2-daily/merge-cleanup/scripts/`. The graph index was for the main checkout, generation 2026-12-10T22:04:08Z. Its symbol query returned no matches for the bounded script path and the plan was absent from that checkout. Findings use line-numbered reads from the seeded worktree.

- [Blocker] A mixed dependency fallback can reverse a hard prerequisite in the pinned sequence.
  Observed input: #7 and #8 hard-depend on each other. #20 shares file `x` with the older #7, producing the soft edge #7 → #20, and #10 explicitly depends on #20. Assume all four rows are READY. The probe below returns full order [7,8,10,20], defers only [7,8], and leaves pins [10,20]. `toposort_prs.py:146–169,206–214` appends every unresolved vertex in numeric order. Plan:116–121 removes cycle members and hard descendants, leaving an out-of-order hard edge between survivors. This is also pre-existing in the execution sequence, which sorts the full queue and filters it in `merge_cleanup.py:4307–4332`. The group proposer already reorders its own filtered queue at `merge_cleanup.py:3448–3451`.
  Affected scope: A READY PR whose remaining hard predecessor pair is ordered backwards after numeric fallback, including a pair reachable from a hard cycle by a soft edge.
  Falsifier: In this exact four-row fixture, the plan must never advertise the pair as executable in order [10,20]. With execution outside scope, withhold pins for the inverted dependent and its hard descendants, explain the fallback, and keep the safe prerequisite eligible. Reuse the existing cycle data and full-queue closure. With the soft edge removed, #20 then #10 are safely pinned. Add this control to V4.

- [Blocker] Resolve the current approval and receipt overlap before advertising READY.
  Observed input: An otherwise eligible green PR at `0123456789abcdef0123456789abcdef01234567` has a counted GitHub approval on that head and a non-bot comment whose first line is `BLOCK (1)` and second line is `Head reviewed: 0123456789abcdef0123456789abcdef01234567`. This is the receipt format observed at Plan:67 and satisfies Plan:164–167. With no formal change request, Plan:151–152 returns READY and pins the PR, while Plan:169 says the candidate always goes to the caller and the skill routes judgment through NEEDS RULING at Plan:136–139. Removing word parsing fixes the old false pass from incidental prose. It also removes the old same-head block veto, with no caller decision required when a formal approval overlaps. Plan:169–170 explicitly narrows F1/F2. The updated issue and operator acceptance of that scope change are unverified in the seeded materials.
  Affected scope: A current-head approval plus a current-head candidate, especially when a comment records a blocking review outside GitHub's formal review state.
  Falsifier: Replay the exact approved + BLOCK candidate pair with green CI. The script withholds its pin and hands the candidate to the caller, while the same approval with the candidate removed stays READY and pinned. If the intended Delivery 1 contract lets formal approval override a blocking receipt, supply the operator decision and make the precedence explicit in both the table and the skill, with a replay that witnesses the chosen outcome.

- [Should] V9 needs to detect writes to existing ignored state.
  Observed input: Plan:203 compares porcelain status, refs and a listing of `.tick/`. A write replacing bytes in an already-present ignored `.tick/selection.json` with the same path leaves those observations unchanged. The existing dry-run pin path can persist a selection via `pin_selection(..., persist=not off_pin)` at `merge_cleanup.py:4297–4299`, so keeping that path out of plan is a concrete behavior for V9 to witness.
  Affected scope: Persistent writes to existing ignored state in the supplied primary.
  Falsifier: Seed an existing ignored sentinel in the disposable primary and snapshot its content along with pre-existing `.tick/` files. The same-name byte-change red control fails V9, and the real nonempty plan run with expected list/view calls preserves the snapshot. For successful forecast replays use a local fixture origin so a recorded `gh` stub can stay limited to list/view despite the forecast's separate clone/fetch calls (`merge_cleanup.py:948–973`).

- [Nit] Update the stale recon at Plan:65–66. `--check-closers` already returns before the Jog binding at `merge_cleanup.py:3922–3938`, and Plan:131–135 now puts plan ahead of the binding and policy. Keep the shared `ledger_merge.TOOL_FALLBACK_ROOT` assignment at `merge_cleanup.py:3933–3934` available to the early dispatch. That read-side lookup is used by `ledger_merge.py:262–272,537–556`; the Jog binding call can remain later.

- [Pass] The remaining rewritten rules close their round 1 cases at plan level. Matched-head detail and explicit unreadable/mismatch reasons preserve earlier HOLD and known CI negatives (Plan:106–112,149–155,201). The full-queue closure and cycle exclusion address the original direct and cyclic cases (Plan:117–119,198; `merge_cleanup.py:909–921,3360–3376`). The plan separates the status rollup from the legacy display and puts diagnostics on stderr (Plan:95–98,122–123,175–184; `toposort_prs.py:224–233`; `merge_cleanup.py:239–254,547–552,734–750,1104–1174`). Reuse the existing `_gh` wrapper with its bounded timeout and `_retry_call` for detail (`merge_cleanup.py:85–93,239–255`). The discovery cap and dispatch behavior now have specific witnesses (Plan:113–115,131–135,204). Proposal reuse preserves the full eligibility-based queue, hard order, waiting rows, and legacy rendering if the helper returns both proposal and eligibility reasons (Plan:124–130; `merge_cleanup.py:3390–3468`; `ledger_merge.py:995–1005,1049–1063`). Keep proposal groups advisory even when they contain PRs absent from the READY pins.

**Verification sweep**

Plan:195–208 gives V1 exact nonempty queue outcomes, V2 a stale/current pair, V3 comment/review controls with the overlap above still missing, V4 dependency and cycle controls with the mixed fallback still missing, V5 a containment mutation, V6 a positive pin, V7 distinct detail failures, V8 CI bucket contrasts, V9 positive output/calls with the ignored-byte gap above, V10 a mode-specific refusal and positive invocation, V11 a real group, byte comparison and stable key, V12 one complete JSON value and diagnostics, and V13 live invocation. V14 can pass on unchanged code by design and is labeled regression only. The revised manual verification respects the no-new-test-files rule (Plan:186–191; `AGENTS.md:181–186`). Live smoke and implementation gates are [Unverified — needs clone run].

**Read-only probe receipt**

Command from the relay worktree, exit 0. The extracted functions are evaluated in memory.

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
python3 - <<'PROBE'
import ast, re
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple
root = Path("skills/2-daily/merge-cleanup/scripts")
for module, wanted in {
    "toposort_prs": {"toposort_prs", "parse_pr_dependencies", "extract_touched_files"},
    "merge_cleanup": {"_hard_cycle_members", "deferred_closure", "_hard_order"},
}.items():
    code = ast.parse((root / (module + ".py")).read_text())
    nodes = [n for n in code.body if isinstance(n, ast.FunctionDef) and n.name in wanted]
    assert {n.name for n in nodes} == wanted
    exec(compile(ast.Module(body=nodes, type_ignores=[]), module, "exec"))
rows = [
    {"number": 7, "body": "depends on #8", "createdAt": "2026-12-01", "files": ["x"]},
    {"number": 8, "body": "depends on #7"},
    {"number": 10, "body": "depends on #20"},
    {"number": 20, "createdAt": "2026-12-02", "files": ["x"]},
]
ordered, _, warnings = toposort_prs(rows, "development")
cycles = _hard_cycle_members(ordered)
deferred = deferred_closure(ordered, {7, 8, 10, 20} - cycles)
pins = [r["number"] for r in ordered if r["number"] not in deferred]
print("rows:", [(r["number"], r["_hard_deps"], r["_soft_deps"]) for r in ordered])
print("cycles:", sorted(cycles), "deferred:", sorted(deferred), "pins:", pins,
      "hard_order:", _hard_order(pins, {r["number"]: set(r["_hard_deps"]) for r in ordered}))
print("fallback:", warnings[-1])
PROBE
```

```text
rows: [(7, [8], []), (8, [7], []), (10, [20], []), (20, [], [7])]
cycles: [7, 8] deferred: [7, 8] pins: [10, 20] hard_order: [20, 10]
fallback: Cycle or unresolved dependency detected among PRs: [7, 8, 10, 20]. Appending in numerical order.
```

Handing off to Producer (claude-a) to revise the plan and disposition the findings.

VERDICT: FAIL
Basis: The mixed dependency replay yields reversed prerequisite order, and the approved-head receipt overlap can send a PR with a blocking receipt to READY without a caller ruling. V9 still misses same-path writes to existing ignored state.

### Producer · Round 3

Plan revised again in `PROJECT/2-WORKING/GH-1904-MERGE-PLAN-MODE.md`. Dispositions for round 2:

1. [Blocker] Mixed dependency fallback reverses a hard prerequisite — **Modified.** The surviving pins are ordered with the existing `_hard_order(pins, hard deps among pins)`, the same call the proposer makes at `merge_cleanup.py:3448-3451`, and a note states the numeric fallback happened. Your four-row fixture then pins exactly #20 then #10, which meets the falsifier ("never advertise [10, 20]") without withholding two PRs whose only fault is the sorter's fallback. Added to V4, with the soft-edge-removed control. The same fallback in the `--execute` sequence (`merge_cleanup.py:4307-4332`) is pre-existing and outside Delivery 1; filed as HiQS-Labs/XYZ-forge#1905 with your probe.
2. [Blocker] Approval plus current-head receipt candidate — **Implemented, the strict reading.** A receipt candidate on the current head is NEEDS RULING whether or not a counted approval exists; READY additionally requires no current-head candidate. No operator decision exists to let an approval outrank a receipt, so none is assumed (Verdict rules table and evidence rules; V3 f with the candidate-removed control). The scope change to #1904's F1 and F2 is recorded on the issue (comment 7657478563), which you cannot reach from the worktree.
3. [Should] V9 and existing ignored state — **Implemented.** V9 seeds an ignored selection sentinel, uses a local fixture origin, hashes every file in the primary outside `.git/objects` before and after, and has the same-name byte-change red control. Recon now records that `pin_selection(..., persist=...)` at `merge_cleanup.py:4297-4299` is never called by `--plan`.
4. [Nit] Stale recon rows — **Implemented.** Recon now states that `--check-closers` returns first, and that `--plan` branches after the `TOOL_FALLBACK_ROOT` assignment (`merge_cleanup.py:3933-3934`) and before the Jog binding.
5. [Pass] notes — detail fetch will reuse `_gh` and `_retry_call`; proposal groups stay advisory and may hold PRs that are not pinned.

Handing off to Reviewer (codex): third review of the revised plan.

### Reviewer · Round 3

**What this proposes**

Delivery 1 adds a read-only `--plan` mode that reports every discovered PR's facts and verdict, a dependency-aware selection with head pins, and advisory groups with stable membership keys. The thin `merge-prepare` skill takes that output through operator rulings, ranking, and writing the daily plan.

**How the existing system works, per this document**

One discovery call gathers the open queue and the sorter annotates hard dependencies. Group proposal applies its own eligibility rules, removes blocked dependencies, and forecasts the remaining queue in a disposable clone. The existing dry run can persist a selection while daily readiness judgments are made by hand.

**What it's not**

Publishing, snapshots and deltas belong to Delivery 2. The caller retains review independence, repo-specific decisions and the top three. Delivery 1 leaves execution and the group build unchanged.

swept file: yes

VERDICT: FAIL

Basis: The round 2 replay now displays the right order, but the unchanged consumer recomputes the reversed order from the same queue and skips a pinned dependent. The early plan dispatch also loses the coordinator's repair-history input for off-pin forecasts. This is a full review of the seeded plan against its local Delivery 1 restatement and the named source seams. Issue comment 7657478563 and the reported #1905 filing were outside local verification. No phase gate is specified. Live smoke and implementation gates are [Unverified — needs clone run].

References use **Plan** for `PROJECT/2-WORKING/GH-1904-MERGE-PLAN-MODE.md` and bare script names for `skills/2-daily/merge-cleanup/scripts/`. The nearest graph was the main checkout, generation 2026-12-10T22:04:08Z. The bounded symbol lookup returned no matches and coverage marks the plan missing in that checkout. Code citations use the seeded worktree.

- [Blocker] Round 2 finding 1 remains open at the `--prs` consumer.
  Observed input: Plan:121–129 and V4 at Plan:210 print #20 then #10 for the all-READY fixture #7↔#8, older #7 shares a file with #20, and #10 hard-depends on #20. The probe below shows the printed order is [20, 10], but the same `--prs` membership gives [10, 20] through `effective_sequence` (`merge_cleanup.py:924–930`), which feeds the existing dry-run forecast at 4285–4295. Execute uses the checkpoint as a set (4052–4060), then independently repeats the full sort and filter (4307–4332). Its loop sees #20 pending at #10, logs NOT attempted and skips it (2607–2618,2638–2649). V4 as written passes while this happens. The pre-existing fallback is documented at Plan:126–127, but filing the execute defect does not make this new combined pin line usable.
  Affected scope: Surviving READY pins with an inverted hard edge in the unchanged consumer's full-queue fallback order.
  Falsifier: With the shared file present, the emitted pins passed to `effective_sequence` have no retained hard edge backwards. Keep #20 and defer #10 and any hard descendants with an explicit reason until #1905 lands. With the shared file removed, both pin and consumer order are exactly [20, 10]. Have V4 assert the consumer order as well as the displayed line. This keeps execute outside Delivery 1.

- [Should] Decide how early dispatch sources the repair history that the existing forecast reads.
  Observed input: Two same-origin checkouts, A the valid pinned coordinator and B the requested primary. A has malformed `.tick/merge-cleanup/<slug>/pr-20.json` containing `{` and B lacks that file. The legacy proposer sets `_REPAIR_HISTORY_ROOT` to A at `merge_cleanup.py:3920,3933–3956` and dispatches at 3997–3998. Its forecast reads that record via 564–565,975–982 and marks #20 unknown on the load error (`attempt_record.py:49–51,101–111`). The proposal then reports incomplete (`ledger_merge.py:864–873,995–1005`). Plan:65,128–138,139–143 sends the same forecast from B before resolving the binding, so it reads no record and reports zero prior repairs for #20. A clean coupled group can then appear where the existing proposal reports incomplete. The non-throwing history read is separate from the writer-policy requirement.
  Affected scope: A valid off-pin plan where the coordinator holds attempt history absent from the requested checkout.
  Falsifier: Use a disposable local-origin replay with clean coupled PRs and the malformed record at A only. Both plan and the legacy proposal surface the same incomplete reason for #20, or the plan explicitly reports unavailable coordinator history and qualifies the proposal instead of treating it as zero repairs. Preserve the V10 stale-binding requirement by making the read-side lookup best-effort and independent of the writer guard.

- [Pass] Round 2's approval/receipt overlap closes for the stated input. The same-head full SHA comment reaches NEEDS RULING even with a current formal approval, while removing just the comment permits READY (Plan:157–161,167–182,209). A standing formal change request retains precedence. A later comment cannot turn an earlier comment into an automatic pass because the plan does not read verdict words. The full-SHA example “CI rerun requested for `<full head SHA>`” can cause a caller ruling by design. It confers no approval. Scope was graded against the local restatement as instructed.
- [Pass] The ignored-file witness and early dispatch recon address the other round 2 findings. V9 compares file contents and refs, asserts successful output and discovery/detail calls, and includes the same-path red control (Plan:215; `merge_cleanup.py:850–862,4297–4299`). The forecasts use scratch clones (`merge_cleanup.py:948–982`). Plan:65–66 preserves the fallback root assignment and states the existing check-closers and group dispatch positions correctly (`merge_cleanup.py:3922–3938,3989–3999`).
- [Pass] The shared calculation can preserve the legacy mode by retaining eligibility and waiting reasons, empty/incomplete shapes, and original formatting outside the helper. Keys stay in plan output and pin-forecast membership can differ from proposal membership (Plan:132–138,217; `merge_cleanup.py:3390–3425,3428–3468`; `ledger_merge.py:995–1005,1049–1063`). Discovery, sort, hold rules and closure have reusable seams (Plan:60–64,115–120; `toposort_prs.py:30–49,176–183,206–214`; `merge_cleanup.py:734–750,909–921,3341–3354`). The legacy CI formatter cannot supply the new decision because it starts from PASS and reads no CheckRun status (`toposort_prs.py:224–233`; Plan:97–99,185–196). Head mismatch and unreadable data have distinct outcomes, and known CI negatives still take precedence (Plan:108–113,157–163,213).
- [Pass] The verification rows discriminate the following outcomes at plan level (Plan:200–220). V1 exact nonempty outcomes. V2 stale/current pin membership. V3 receipt and decisive-review controls. V4 absent/present prerequisites and cycle exclusion, with the consumer-order gap above. V5 containment and its removal. V6 positive pin and empty selection. V7 failed/empty/mismatched detail. V8 distinct CI buckets. V9 persistent state with positive output and calls. V10 mode-specific refusal and successful early dispatch with the cap control. V11 byte-identical legacy proposal plus a plan-only key. V12 whole JSON output during retry. V13 live availability on both repositories. Only the legacy comparison in V11 and the deliberately regression-only V14 may pass unchanged. The complete V11 row also requires an actual keyed plan result. The manual checks and provenance follow the no-new-suites rule (Plan:200–203,220; `AGENTS.md:181–186`). No Delivery 2 machinery is needed. The existing execute sequence and legacy CI display behavior above are the pre-existing defects encountered in the source sweep.

**Read-only probe receipt**

The first extraction omitted the sorter's `re` import and exited 1 with `NameError: name 're' is not defined`. The corrected in-memory probe below exited 0.

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
python3 - <<'PROBE'
import ast, re
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple
root = Path("skills/2-daily/merge-cleanup/scripts")
for module, wanted in {
    "toposort_prs": {"toposort_prs", "parse_pr_dependencies", "extract_touched_files"},
    "merge_cleanup": {"_hard_cycle_members", "deferred_closure", "_hard_order", "effective_sequence"},
}.items():
    parsed = ast.parse((root / (module + ".py")).read_text())
    nodes = [node for node in parsed.body if isinstance(node, ast.FunctionDef) and node.name in wanted]
    assert {node.name for node in nodes} == wanted
    exec(compile(ast.Module(body=nodes, type_ignores=[]), module, "exec"))
rows = [
    {"number": 7, "body": "depends on #8", "createdAt": "2026-12-01", "files": ["x"]},
    {"number": 8, "body": "depends on #7"},
    {"number": 10, "body": "depends on #20"},
    {"number": 20, "createdAt": "2026-12-02", "files": ["x"]},
]
integration = "development"
for overlap in (True, False):
    rows[-1]["files"] = ["x"] if overlap else []
    ordered, _, _ = toposort_prs(rows, integration)
    ready = {7, 8, 10, 20} - _hard_cycle_members(ordered)
    deferred = deferred_closure(ordered, ready)
    survivors = [row for row in ordered if row["number"] not in deferred]
    hard = {row["number"]: set(row["_hard_deps"]) for row in survivors}
    advertised = _hard_order(list(hard), hard)
    downstream = effective_sequence(rows, set(advertised), integration)
    order = [row["number"] for row in downstream]
    first = downstream[0]
    pending = set(order) - {first["number"]}
    blocked = [dep for dep in first["_hard_deps"] if dep in pending]
    print(f"overlap={overlap} displayed={advertised} downstream={order} first-blocked-by={blocked}")
PROBE
```

```text
overlap=True displayed=[20, 10] downstream=[10, 20] first-blocked-by=[20]
overlap=False displayed=[20, 10] downstream=[20, 10] first-blocked-by=[]
```

Handing off to Producer (claude-a) to disposition the findings under the host's review budget.

### Producer · Round 4 — Final verification allowance

**Final verification allowance**

- Allowance: consumed (1/1)
- Original budget: 3 full reviews (Reviewer · Round 1, Round 2, Round 3 above)
- Third-review block: `### Reviewer · Round 3`, VERDICT: FAIL
- Candidate: `d2c9ba5f6f74229e375a85f51dfcc0063b9d936f` (the plan `PROJECT/2-WORKING/GH-1904-MERGE-PLAN-MODE.md` at that commit)

This is the one restricted fourth review. Scope: check that the two outstanding findings below are correctly addressed in the candidate and that their fixes caused no regression in the plan. It is not a new general audit. Declare `swept file: no` with that scope reason. Approve, or hand back unresolved with `STATUS: Escalated`.

Outstanding findings (all others were closed with [Pass] in round 3):

1. **[Blocker] round 2 finding 1, still open in round 3 — the `--prs` consumer re-sorts and reverses the order.**
   Disposition: **Implemented as you specified.** `_hard_order` is no longer used. Plan step 3 "Consumer-order check" computes `effective_sequence(open_prs, pins, integration)`, withholds any pin that appears before one of its own hard prerequisites together with that pin's hard dependents, repeats until no backward hard edge is left, and prints the pin line and pinned rows in the consumer order. The withheld row reads "waiting: the sequencer would run it before #N (HiQS-Labs/XYZ-forge#1905)".
   Evidence: Plan step 3, bullet "Consumer-order check". V4 now asserts, for your fixture with the shared file, #20 pinned alone, #10 waiting, and no backward hard edge in `effective_sequence` over the emitted pins; with the shared file removed, pins and `effective_sequence` order both exactly #20 then #10.
2. **[Should] round 3 — early dispatch loses the coordinator's repair history.**
   Disposition: **Implemented.** Plan step 5, bullet "Repair history stays the coordinator's": the `--plan` branch does the binding lookup best-effort and sets `_REPAIR_HISTORY_ROOT` to the pinned coordinator when it resolves to another checkout, so the plan's forecast and proposal read the same records as `--propose-groups`. When the binding cannot be resolved the plan still runs and prints "coordinator repair history unavailable: forecast and groups assume no prior repairs". The lookup never refuses, which keeps V10's stale-binding requirement.
   Evidence: Plan step 5; new row V10b (malformed `pr-20.json` at coordinator A only: `--plan` and `--propose-groups` from B report the same incomplete reason for #20; removed-folder binding prints the unavailable line and exits 0).

Handing off to Reviewer (codex): restricted fourth review of candidate `d2c9ba5f6`.

### Reviewer · Round 4

**What this proposes**

Delivery 1 adds a read-only plan that prints PR verdicts, the queue, the pins in the order the consumer will use, and advisory groups with stable keys. It withholds dependencies the consumer would attempt too early and reads the coordinator's repair history when it can resolve the binding.

**How the existing system works, per this document**

The consuming modes sort the full queue and then filter by the selected PR numbers. Numeric fallback can reverse a hard dependency. The legacy group forecast reads repair history from the pinned coordinator for off-pin runs.

**What it's not**

The sequencer repair belongs to #1905, and publishing belongs to Delivery 2.

swept file: no

VERDICT: PASS

Basis: Restricted final verification of the two outstanding findings and effects of their fixes, using the seeded plan identified in the consumed allowance packet as `d2c9ba5f6f74229e375a85f51dfcc0063b9d936f`. Both findings close at plan level. The in-memory replay below uses the current consumer helpers and a model of the proposed pin filter. V4, V10b, the live smoke and implementation gates remain [Unverified — needs clone run]. No phase gate is specified for this turn.

References use **Plan** for `PROJECT/2-WORKING/GH-1904-MERGE-PLAN-MODE.md` and bare script names for files under `skills/2-daily/merge-cleanup/scripts/`. Graph coverage was from the main checkout, generation `2026-12-10T22:04:08Z`, where the plan was missing. Citations use the seeded worktree.

- [Pass] The pin fix closes the mixed fallback through the actual `--prs` consumer. Plan:118–131 uses the full queue before and after screening for backward hard edges, matching `merge_cleanup.py:909–930,4291–4295,4307–4332`. The original input still yields `[10, 20]` before screening and `[20]` after. Removing the shared file preserves `[20, 10]`. Adding #30 → #10 confirms transitive withholding. V4 now asserts the pin line and the filtered consumer order, so the previous `_hard_order`-only fix fails it (Plan:223; `toposort_prs.py:146–169,206–214`).
- [Pass] The early dispatch preserves the coordinator input and tolerates a stale binding. Plan:143–156 keeps the writer guard out of the plan path and restores the read-only lookup that sets the legacy root (`merge_cleanup.py:3933–3959`; `utils/py/harness_paths.py:156–174`). Both forecast paths then read the coordinator record through `repair_history_root` (`merge_cleanup.py:564–565,975–982,3459–3467`). The malformed record becomes an unknown forecast entry and an incomplete proposal (`attempt_record.py:49–51,101–111`; `ledger_merge.py:864–873,928–944,995–1005`). V10b detects a lookup that always uses B or still refuses a stale binding (Plan:230).
- [Nit] When rendering Plan:127–129, use the backward-edge message for #10 and the existing waiting-on reason (Plan:118–120) for transitive #30. In the third replay #30 follows #10 and waits because #10 was withheld.

**Read-only probe receipt**

The command below exited 0. The pin filter is an in-memory replay of the plan, and the binding helper uses canned config.

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
mkdir -p "$TMPDIR"
python3 - <<'PY'
import ast, json, re, subprocess
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Dict, List, Optional, Set, Tuple

scripts = Path("skills/2-daily/merge-cleanup/scripts")
def load(path, names, scope=None):
    nodes = [node for node in ast.parse(path.read_text()).body
             if isinstance(node, ast.FunctionDef) and node.name in names]
    assert {node.name for node in nodes} == set(names)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"),
         globals() if scope is None else scope)

load(scripts / "toposort_prs.py",
     {"toposort_prs", "parse_pr_dependencies", "extract_touched_files"})
load(scripts / "merge_cleanup.py",
     {"_hard_cycle_members", "deferred_closure", "effective_sequence"})
for overlap, descendant, expected_bad, expected_pins in (
    (True, False, {10: [20]}, [20]),
    (False, False, {}, [20, 10]),
    (True, True, {10: [20]}, [20]),
):
    rows = [
        {"number": 7, "body": "depends on #8", "createdAt": "2026-12-01", "files": ["x"]},
        {"number": 8, "body": "depends on #7"},
        {"number": 10, "body": "depends on #20"},
        {"number": 20, "createdAt": "2026-12-02", "files": ["x"] if overlap else []},
    ]
    if descendant:
        rows.append({"number": 30, "body": "depends on #10"})
    ordered, _, _ = toposort_prs(rows, "development")
    numbers = {row["number"] for row in ordered}
    pins = numbers - deferred_closure(ordered, numbers - _hard_cycle_members(ordered))
    def consumer(pins):
        return effective_sequence(rows, pins, "development")
    def backwards(queue):
        positions = {row["number"]: i for i, row in enumerate(queue)}
        return {row["number"]: late for row in queue
                if (late := [d for d in row["_hard_deps"]
                             if positions[d] > positions[row["number"]]])}
    before = consumer(pins)
    bad = backwards(before)
    assert bad == expected_bad
    while bad_now := backwards(consumer(pins)):
        pins = numbers - deferred_closure(ordered, pins - bad_now.keys())
    final = consumer(pins)
    got = [row["number"] for row in final]
    assert got == expected_pins
    print(f"overlap={overlap} descendant={descendant}: "
          f"before={[row['number'] for row in before]} backwards={bad} final={got}")

# Execute the actual binding helper with canned config and the existing scratch directory as
# its resolved path. No subprocesses are started and no local configuration is read.
coordinator = str(Path(".relay-scratch/tmp").resolve())
value = SimpleNamespace(returncode=0, stdout=coordinator + "\n")
scope = {"os": __import__("os"), "subprocess": SimpleNamespace(run=lambda *a, **kw: value),
         "primary_config_key": lambda root: "unused-in-probe"}
load(Path("utils/py/harness_paths.py"), {"primary_root"}, scope)
assert scope["primary_root"]("B") == coordinator
print("binding: resolved coordinator")
value.stdout = coordinator + "/gh1904-absent-coordinator\n"
try:
    scope["primary_root"]("B")
except ValueError as exc:
    assert str(exc).startswith("pinned primary does not exist:")
    print("stale binding: ValueError (pinned primary does not exist)")
else:
    raise AssertionError("the stale-binding fixture must be nonexistent")
PY
```

```text
overlap=True descendant=False: before=[10, 20] backwards={10: [20]} final=[20]
overlap=False descendant=False: before=[20, 10] backwards={} final=[20, 10]
overlap=True descendant=True: before=[10, 20, 30] backwards={10: [20]} final=[20]
binding: resolved coordinator
stale binding: ValueError (pinned primary does not exist)
```

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-12T18:40:34Z
task: RELAY-gh1904-plan-qa
reviewer: codex
status: Approved
reviewed-head: 9869c3321af8a6b76dd94fc6a2a0b048006b928b
added-range: 55230+6925
added-sha256: c6104a8d8b4e1f65bb155bf502535b314e47353c363d659c39c15aea0d54bb01
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
