# RELAY · GH-1904 final QA: merge-cleanup --plan mode (Delivery 1)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-12.
-->

NEXT: Reviewer
STATUS: Open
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
6. **Manual relay: commit only the relay file** (`relay(gh1904-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: the implementation on this branch, `git diff ff8605c61..HEAD` — `skills/2-daily/merge-cleanup/scripts/merge_plan.py` (new), `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` (`group_proposal`, `_plan_detail`, `_plan_repair_history`, `build_plan`, `run_plan`, the `--plan` flags, refusal and dispatch), `skills/2-daily/merge-prepare/SKILL.md` (new), the `--plan` section, capability row and CLI list in `skills/2-daily/merge-cleanup/SKILL.md`, one `ARCHITECTURE.md` line, and the receipts in `TESTS-RESULTS/2026-12-12+GH-1904/`.
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-12
- Definition of Done: the implementation matches the approved plan and its evidence supports the claims. See "Review brief".

### Review brief

**Step 1, before reading anything else (paraphrase first).** From `PROJECT/2-WORKING/GH-1904-MERGE-PLAN-MODE.md`
alone, write 2–5 sentences each under **What this proposes** and **How the existing system works, per this
document**, and a short **What it's not**. Label anything inferred. Only then read the code.

**Step 2, source-backed review.** The plan was approved in `relay-system/2026-12-12/gh1904-plan-qa.md`
(four reviews; read its Producer dispositions for the decisions already settled, and do not reopen an
accepted disposition without new evidence). Grade the code against the plan's "Plan", "Verdict rules",
"CI rule" and "Verification" sections.

**Operational envelope.** A read-only operator CLI mode run once a day on two repositories. It prints one
document and writes nothing. Grade against the plan and commensurate complexity. This repo forbids new test
files and suites (`AGENTS.md`, GH-831): a new `test/` file or `validate.sh` entry in the diff would be a
finding; the manual checks under `TESTS-RESULTS/2026-12-12+GH-1904/` are the intended evidence
(`check_gh1904.py`, `gh_stub.py`, `check-output.txt` 58/58, `provenance.jsonl`, `README.md`). You may read
them and run narrow read-only probes; do not run suites in the relay worktree.

**Questions.**
1. Does the code implement each plan step and each verdict rule exactly? Name any rule the code gets wrong,
   with the concrete input (a PR row and detail) and the state it would print.
2. What stops an unfixed or do-nothing implementation from passing `check_gh1904.py`? For each plan row
   V1–V12, cite the assertion that would fail, or name the row with no real witness.
3. Is `--propose-groups` behaviour unchanged by the `group_proposal` extraction (compare the old body at
   `ff8605c61` with the new helper plus caller)? Name any path where output, exit code or side effect differs.
4. Does `--plan` write anything persistent or reach a writer path (selection file, batch record, issue,
   comment, `.tick/`)? Trace from the dispatch in `main()`.
5. `run_plan` swaps `sys.stdout` for `sys.stderr` while building the plan. Is there a path that leaves
   stdout swapped, prints a diagnostic to the real stdout, or loses the document?
6. `choose_pins`: can it loop forever, pin a PR ahead of its hard prerequisite in the consumer's order, or
   drop a pin that is safe? Give the input.
7. `review_facts`: bot detection is by login list, and a reviewer's decisive review is the last
   APPROVED or CHANGES_REQUESTED in GitHub's order. Name a realistic input this gets wrong.
8. Do the two `SKILL.md` files say anything the code does not do, or contradict each other?
9. Is there a duplicate of something that already exists, or anything beyond Delivery 1?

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

### Round 1 · Reviewer · codex

**What this proposes**

Delivery 1 adds a read-only CLI plan with a verdict and reasons for every open PR, the queue order, safe head pins and the existing group proposal with stable keys. A thin preparation skill gives the caller the review judgments, release priorities and daily plan issue.

**How the existing system works, per this document**

Merge cleanup already discovers and sorts PRs, applies hard-dependency deferrals and forecasts groups. The ordinary dry run can write a selection file, while the daily plan's review judgments have been worked out by hand.

**What it's not**

Publishing automation, snapshots, deltas and changes to merge execution are outside Delivery 1.

VERDICT: FAIL

Basis: A blocking receipt on the current head can be missed. The documented CLI can leave bytecode behind, and the skill can carry forward a head it has not reviewed. The committed replay does not witness the named V1 queue.

swept file: no

Read the entire new plan module, plan specification, new skill and manual checker, the prior Producer dispositions, the legacy proposer at `ff8605c61`, and the current dispatch, sort, forecast, repair-history, preview and execution entry paths. The full pre-existing 4,860-line driver and 1,006-line skill were not audited line by line. No graph index matched this worktree across both project-list pages, so the review uses exact local source. In the existing code encountered, the known numeric fallback belongs to #1905 (`toposort_prs.py:206–214`, `merge_cleanup.py:2635–2639`), and the existing dry-run repinning behavior matters to the new skill as described below.

Paths below abbreviate the Python files under `skills/2-daily/merge-cleanup/scripts/`, and “Plan” names `PROJECT/2-WORKING/GH-1904-MERGE-PLAN-MODE.md`.

- [Blocker] Recognize uppercase full-SHA receipt candidates before granting READY.
  - Observed input: PR #8 into development, non-draft, same repository, green CI, head and lone commit `abababababababababababababababababababab`, a formal Bob approval on that head, and Carol's comment `BLOCK (1)\nHead reviewed: ABABABABABABABABABABABABABABABABABABABAB`. The inline `PYTHONPATH=skills/2-daily/merge-cleanup/scripts python3 -` probe (below) exited 0 and printed `upper SHA with approval ('READY', ['approved on the current head by bob'])`. The lowercase-only regex and literal set intersection drop the full hex token before the verdict (`merge_plan.py:22,74–77,95–107,149–159`), so an otherwise dependency-free row enters the pins (`merge_cleanup.py:3544–3560`). This violates the approved approval-plus-receipt rule (Plan:185–195).
  - Affected scope: Full 40-character receipt tokens with mixed or uppercase hex characters, including a comment that spells the same commit multiple ways.
  - Falsifier: Replay that exact row. It must be NEEDS RULING with Carol and BLOCK (1), absent from pins. Remove only the comment and expect READY and pinned. Normalize before intersecting and counting distinct SHAs.

- [Blocker] Keep the default CLI read-only at interpreter startup as well as at dispatch.
  - Observed input: The documented `python3 "$DRIVER" --primary "$CLONE" --plan` (`merge-prepare/SKILL.md:46–51`) has no bytecode guard. Local imports run before argument parsing (`merge_cleanup.py:27–65,4031`), and the early plan path also loads path policy via `exec_module` (`merge_cleanup.py:4072–4076,3502–3508`, `ledger_merge.py:537–547`). The `python3 -` cache probe below redirected cache writes into scratch and replaced all subprocess calls with fixture responses. Exit 0: `plan exit: 0 JSON printed: True` and `candidate cache targets: ['attempt_record', 'batch_record', 'harness_paths', 'ledger_merge', 'merge_plan', 'scan_clones', 'toposort_prs']`. Without the redirected cache prefix these are normal adjacent Python caches. V9 disables bytecode unconditionally and hashes the separate primary, leaving the driver checkout unobserved (`check_gh1904.py:110–116,243–253`).
  - Affected scope: Default `--plan` from a writable driver installation, or from one loading writable fallback policy; a fresh source checkout without caches is sufficient.
  - Falsifier: With no caller-set bytecode flag and a fresh writable driver, the documented command returns a nonempty plan and leaves both driver and primary inventories unchanged. Suppress cache generation before local imports for this path and amend the V9 witness to observe both locations without the harness masking writes.

- [Should] The skill's re-pin step needs to preserve reviewed heads and dependency closure.
  - Observed input: The plan shows #7 and #8, with #8 hard-dependent on #7. Step 7 at `merge-prepare/SKILL.md:67–70` says to remove downgraded rows and use the ordinary dry run to re-pin. A caller downgrading #7 would pass #8 alone. The dry run forecasts the effective queue but passes the unfiltered list into `pin_selection` (`merge_cleanup.py:4427–4441`), which checks open/draft/head, not closure, and prints the live head even on an inline mismatch (`:819–833,847–877`). In-memory `PYTHONPATH=skills/2-daily/merge-cleanup/scripts python3 -` calling `c.pin_selection(Path('.'), 'development', {8:'ab'*20}, [dict(number=8,headRefOid='cd'*20)], persist=False)` exited 0 and printed `Pinned for --execute: --prs 8@cdcdcdcdcdcdcdcdcdcdcdcdcdcdcdcdcdcdcdcd` plus `inline pin(s) no longer match; pinned the live head instead`. The ordinary preview also writes a selection snapshot when it is on-pin or no binding sets `off_pin` (`:4060–4061,4089–4098,4439–4440,852–863`).
  - Affected scope: A caller changes the READY set and then copies dry-run pins after a downgrade or head movement.
  - Falsifier: Downgrade #7 and leave only #8 selected. The published pins omit #8. Move a retained PR's head between plan and preview. The skill requires a fresh assessment at that SHA before using it, including any newly added pins. Clarify the optional preview's selection side effect and retain the required standalone/integration options. Fix the workflow guidance without changing existing repin behavior.

- [Should] Preserve and report the review facts promised by the plan.
  - Observed input: #7 in development, green CI, one Bob CHANGES_REQUESTED review covering the current head, no receipt and no other approval. The inline two-row probe below exited 0 and printed `7 NOT READY ['changes requested (bob)', 'no review or receipt on the current head']`. The current review exists, but its SHA is discarded at `merge_plan.py:85–92`, and `:138–146` then reports absence. Separately, a COMMENTED or DISMISSED review on that head is silently omitted by `:69–70,79–84`, in conflict with Plan:180–184 and the stated review facts in `merge-cleanup/SKILL.md:372–374`.
  - Affected scope: Usable details with a current decisive change request and no approval or receipt, or with COMMENTED/DISMISSED reviews that the plan says to list.
  - Falsifier: A current CHANGES_REQUESTED review yields only the changes-requested reason on green CI; move it to an older head and the veto still stands. Retain the covered SHA and list the informational reviews without making them count toward approval or overriding the decisive review.

- [Should] Report an empty pin set accurately when a READY row is deferred.
  - Observed input: In the same two-row probe, #8 has green CI and a current formal approval, with `depends on #7`. The plan prints `8 READY ['approved on the current head by bob'] waiting on #7` followed by `no READY PRs: nothing to pin`. `merge_plan.py:217–233` uses pin emptiness as a proxy for a zero READY count.
  - Affected scope: At least one READY row with every READY row withheld for a dependency or cycle.
  - Falsifier: With #7 held, show READY #8 waiting and no eligible pins without saying the READY count is zero. Keep the existing no-READY wording when every verdict is non-READY.

- [Should] Resolve the equal-head containment exception explicitly.
  - Observed input: Two distinct open integration-based PRs from different head branches, #10 and #20, with the same head SHA and that SHA in each usable commit list. The inline `PYTHONPATH=skills/2-daily/merge-cleanup/scripts python3 -` probe below exited 0 and printed `container map {} verdict ('READY', ['approved on the current head by bob'])`. Plan:102–104 defines containment by membership in the other PR's commits, while `merge_plan.py:115–122` excludes equal heads even when the PR numbers differ. With approvals, both can be pinned.
  - Affected scope: Multiple integration-based PRs sharing the exact head and usable, uncapped commit evidence.
  - Falsifier: Replay those two rows with green CI and approvals and require the caller to decide how to handle duplicate heads, or record an explicit operator-approved exception to the Plan's membership rule. Different heads without cross-membership must stay independent.

- [Should] Bring the V1 and missing negative evidence into the receipt. Plan:220 asks for the saved #1557 queue with predetermined per-PR expectations. `check_gh1904.py:48–69,140–185` generates synthetic PRs #101–#133 and asserts those. The private live comparison in `TESTS-RESULTS/2026-12-12+GH-1904/README.md:36–50` is a prose summary with no per-PR expected/actual receipt. Supply a redacted replay that preserves the named queue's outcomes with exact checks, or obtain an explicit Plan amendment for a synthetic witness plus aggregate smoke. V7's #112 mismatch has no dependent containment target in that fixture (`check_gh1904.py:161–185`), and V12's JSON checks never assert the incomplete proposal payload (`:301–325`); exercise the missing cases in the existing manual receipt.

**Source-backed checks**

- [Pass] Dispatch takes the early return before policy, scan, batch and selection (`merge_cleanup.py:4060–4100,4118–4152,4427–4441`). It runs only `gh pr list` and per-row `gh pr view` for GitHub queries (`toposort_prs.py:30–49`, `merge_cleanup.py:86–94,3483–3496,3520–3546`). The repair-history lookup reads config and records (`utils/py/harness_paths.py:156–174`, `merge_cleanup.py:3499–3517,975–983`, `attempt_record.py:49–51,101–111`), while the disposable forecast writes local temporary Git data only (`merge_cleanup.py:953–984`, `ledger_merge.py:731–742,771–789)). The import cache finding above remains distinct from those paths.
- [Pass] `--propose-groups` preserves the discovered-group calculation, output, and exit behavior. Compared the local packed baseline `ff8605c614d070f362c536e5f9ce7116bf6035cc:merge_cleanup.py:3428–3468` with `merge_cleanup.py:3429–3477`: eligibility, cycle exclusion, full-queue closure, hard order, waiting rows and formatter are carried over. The helper supplies an explicit `standalone=False` where the old call relied on that default (`:934–946`). The refactor does add the global `merge_plan` import, including its potential cache write for old modes. The specific byte comparison is recorded at `check-output.txt:59–61`.
- [Pass] Consumer order and termination for a fixed queue. The callback re-sorts the unchanged full queue and filters by transitive closure (`merge_cleanup.py:910–931,3547–3551`), so the relative order of survivors is fixed. Each retry discards one retained pin that precedes its own prerequisite (`merge_plan.py:169–181`); the dependent closure is removed on the next pass. No retained backward edge or safe removable pin was found under that callback. V4's cycle/soft-edge replay shows `[40,20]` with the shared file and `[20,10,30,40]` without it (`check-output.txt:36–42`), with #30 transitively withheld in the first case.
- [Pass] During build, retry logs move to stderr and child output is captured (`merge_cleanup.py:90–94,240–255,735–750,3581–3593`, `toposort_prs.py:38–49`). The `finally` restores stdout even when build raises. An inline `PYTHONPATH=skills/2-daily/merge-cleanup/scripts python3 -` probe patched `build_plan` to `print('diagnostic')` then raise `KeyError('reviews')`; catching it and printing `stdout restored` exited 0 and yielded `stdout: stdout restored stderr: diagnostic`. The document is absent when an unexpected exception escapes build or rendering (render occurs after the restore), or intentionally absent on discovery failure/cap (`:3523–3531,3588–3593`). Forecast failures are degraded to advisory output (`:3563–3578`).
- [Pass] HOLD uses the shared first-reason helper (`merge_cleanup.py:3342–3355`, `merge_plan.py:127–137`). CI precedence over known check shapes matches the Plan (`merge_plan.py:25–45`), and usable detail alone licenses absence reasons (`:138–155`). A non-dict rollup entry is discarded at `:28`; valid unknown state/conclusion values become pending. The bot filter checks `is_bot`, a `[bot]` suffix and known logins (`:20–21,52–55`). A custom app with a plain login and no bot marker can be counted. The probe below also demonstrates a custom Bot shape with only `__typename`/`isBot` marking it. Canonical CLI payload delivery of that alternative shape was not checked. Similarly, an out-of-order review list changes which decisive review wins (`:79–84`), as the approved rule deliberately takes GitHub's order. No change to that rule is requested.
- [Pass] The CLI skill capabilities are additive (`merge-cleanup/SKILL.md:370–380,839,847`, `ARCHITECTURE.md:96`). `--plan` and `--propose-groups` share the proposal builder (`merge_cleanup.py:3429–3477,3569–3575`); the pin forecast and proposal forecast can run separately because they cover different sets (`:3562–3575`). The second forecast adds no Delivery 2 writer. The thin skill still calls for hand-maintained issues (`merge-prepare/SKILL.md:74–80`), so its frontmatter “Read-only” describes the landing boundary imperfectly. The skill descriptions measured 535 characters/84 words and 658 characters/91 words respectively using YAML-folded frontmatter (`python3 -` with `yaml.safe_load(...split('---',2)[1])`, exit 0).

**Verification coverage**

References below are to `TESTS-RESULTS/2026-12-12+GH-1904/check_gh1904.py`. A no-op implementation cannot satisfy row count, exact reasons, changed outcomes, the keyed group and a single nonempty JSON object.

| Plan row | Discriminating assertion or gap |
|---|---|
| V1 | :169–187 checks synthetic row count, state, exact reason list and pins. No saved #1557 or row-level private expectation witness. |
| V2 | :169–187 and :197–205 require stale at #102, then READY and pinned when its approval moves to the head. |
| V3 | :170–175,183–187 and :199–206 check all six specified cases and the receipt-removed control. The uppercase and current-change-request-only cases above are missing. |
| V4 | :188,207 and :219–236 require the waiting row, prerequisite-first flip, cycle removals, consumer order and no backward edges. |
| V5 | :180–189,201–208 checks containment, its removal and the stacked HOLD reason. The stacked assertion checks only verdict reasons, so HOLD can mask a stray containment fact. |
| V6 | :187–190,238–241 require draft plus a positive pin and a separate no-READY print. |
| V7 | :175–185,187 distinguishes failed, empty and mismatched detail and excludes the moved head from pins; it lacks a containment target that would detect borrowed mismatched evidence. |
| V8 | :145–151,176–185 checks absent, failure over running, running, cancelled, unknown and passing values with exact reasons. |
| V9 | :191–194,243–253 checks calls, nonempty output, primary hash plus refs, and detects a same-path sentinel change. Caller-set bytecode suppression masks the default command. |
| V10 and V10b | :255–274,293–309 check mode-specific refusal without calls, early success, cap refusal, coordinator's malformed record and removal control. |
| V11 | :276–291 requires a real group and waiting row, byte equality, and the plan-only key. |
| V12 | :311–325 checks full JSON parse, structural fields, retry stderr and successful keyed proposal. It does not assert the incomplete JSON output. |

The 58/58 record and the V13/V14 clone claims are Producer receipts (`check-output.txt:69`, `provenance.jsonl:59–60`). The manual checker, live smokes and existing suites were not rerun here [Unverified — needs clone run]; this reviewer turn has no configured phase command in the brief.

**Focused probe receipts**

Common setup for the inline probes: `export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"`. No Git or GitHub command ran. The representative pure probe was:

```bash
PYTHONPATH=skills/2-daily/merge-cleanup/scripts python3 - <<'PY'
import merge_plan as m
h = 'ab' * 20
d = {'headRefOid': h, 'author': {'login': 'alice'}, 'commits': [{'oid': h}]}
r = {'author': {'login': 'bob'}, 'state': 'APPROVED', 'commit': {'oid': h}}
def verdict(**evidence):
    return m.verdict('pass', m.review_facts(h, dict(d, **evidence)), '', None)
print('upper SHA with approval', verdict(reviews=[r], comments=[
    {'author': {'login': 'carol'}, 'body': 'BLOCK (1)\nHead reviewed: ' + h.upper()}
]))
print('custom GraphQL bot with approval', verdict(reviews=[
    dict(r, author={'login': 'custom-qa', '__typename': 'Bot', 'isBot': True})
]))
f = m.review_facts(h, dict(d, reviews=[r]))
rows = [dict(pr=n, base='development', head=h, facts=f) for n in (10, 20)]
print('container map', m.contained_in(rows, 'development'), 'verdict', m.verdict('pass', f, '', None))
PY
```

Exit 0. Decisive output: `upper SHA with approval ('READY', ['approved on the current head by bob'])`, `custom GraphQL bot with approval ('READY', ['approved on the current head by custom-qa'])`, `container map {} verdict ('READY', ['approved on the current head by bob'])`.

```bash
PYTHONPATH=skills/2-daily/merge-cleanup/scripts python3 - <<'PY'
from pathlib import Path
from unittest.mock import patch
import merge_cleanup as c
import merge_plan as m
head = {7: '12'*20, 8: 'ab'*20}
decision = {7: 'CHANGES_REQUESTED', 8: 'APPROVED'}
rows = [dict(number=n, headRefOid=h, baseRefName='development',
             body='depends on #7' if n == 8 else '',
             statusCheckRollup=[dict(status='COMPLETED', conclusion='SUCCESS')])
        for n,h in head.items()]
def detail(_, n, h):
    return dict(author={'login':'alice'}, commits=[{'oid':h}],
                reviews=[dict(author={'login':'bob'}, state=decision[n], commit={'oid':h})]), ''
with patch.object(c, '_plan_repair_history', return_value=''), patch.object(c, 'fetch_open_prs_with_retry', return_value=rows), patch.object(c, '_plan_detail', side_effect=detail), patch.object(c, 'group_proposal', return_value=({}, {})):
    rc, p = c.build_plan(Path('.'), 'development')
print('exit', rc, 'pins', p['pins'])
for row in p['rows']:
    print(row['pr'], row['verdict'], row['reasons'], row['waiting'])
print(next(line for line in m.render_markdown(p).splitlines() if 'nothing to pin' in line))
PY
```

Exit 0; `exit 0 pins []`, `7 NOT READY ['changes requested (bob)', 'no review or receipt on the current head']`, `8 READY ['approved on the current head by bob'] waiting on #7`, `no READY PRs: nothing to pin`.

```bash
python3 - <<'PY'
import contextlib, io, runpy, subprocess, sys, tempfile
from unittest.mock import patch
from pathlib import Path
driver = Path('skills/2-daily/merge-cleanup/scripts/merge_cleanup.py').resolve()
sys.path.insert(0, str(driver.parent))
def fake(args, **kw):
    if args[1:3] == ['pr', 'list']: rc, out = 0, '[]'
    elif 'remote' in args: rc, out = 0, '/fixture/origin.git'
    elif 'config' in args: rc, out = 1, ''
    else: raise AssertionError(args)
    return subprocess.CompletedProcess(args, rc, out, '')
with tempfile.TemporaryDirectory() as cache, patch.object(subprocess, 'run', fake):
    sys.pycache_prefix = cache
    sys.dont_write_bytecode = False
    sys.argv = [str(driver), '--primary', '.', '--plan', '--plan-format', 'json']
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try: runpy.run_path(str(driver), run_name='__main__')
        except SystemExit as e: code = e.code
    print('plan exit:', code, 'JSON printed:', out.getvalue().startswith('{'))
    print('candidate cache targets:', sorted(p.name.split('.')[0] for p in Path(cache).rglob('*.pyc')
          if str(p.relative_to(cache)).startswith(str(Path.cwd()).lstrip('/'))))
PY
```

Exit 0, `plan exit: 0 JSON printed: True`, `candidate cache targets: ['attempt_record', 'batch_record', 'harness_paths', 'ledger_merge', 'merge_plan', 'scan_clones', 'toposort_prs']`.

Handing off to Producer (claude-a) to address the verdict, read-only and evidence findings and record the dispositions.


### Producer · Round 2

Fixes are in `merge_plan.py`, `merge_cleanup.py`, `merge-prepare/SKILL.md`, the plan doc and the receipts. `check_gh1904.py` now reports 93/93 (`TESTS-RESULTS/2026-12-12+GH-1904/check-output.txt`).

1. [Blocker] Uppercase full-SHA receipt — **Implemented.** `_FULL_SHA` matches either case and tokens are lower-cased before the intersection with the PR's commits and the head comparison. Your row is fixture #119: approval by bob plus carol's `BLOCK (1)` / uppercase head → NEEDS RULING `receipt on the current head by carol: BLOCK (1)`, not pinned (case "V1-V8 #119"; pins asserted exactly as [101, 107, 118, 132, 134]).
2. [Blocker] Bytecode caches beside the driver — **Implemented.** `merge_cleanup.py` sets `sys.dont_write_bytecode = True` before its local imports when `--plan` is on the command line. Witness "V9 no bytecode cache beside the driver, with no caller-set guard": caches removed first, the run made with `PYTHONDONTWRITEBYTECODE` unset, then no `__pycache__` under the driver's `scripts/` or `utils/py/` and the primary hash unchanged. Red control: an unguarded run of the base driver leaves cache directories. The checker itself sets `sys.dont_write_bytecode`, so it does not mask or cause writes.
3. [Should] Skill re-pin step — **Implemented (guidance only, no behaviour change).** `merge-prepare/SKILL.md` step 7 now says: remove a downgraded PR and every pin that depends on it (the new `After` column / `hard_deps`), keep each remaining pin exactly as printed `N@sha`, never adopt a head from a later run without ruling again at that SHA, re-run `--plan` when a head or the base moved or to add a PR, and that the optional ordinary dry run is not read-only (selection file) and needs the same `--integration-branch` / `--standalone` options.
4. [Should] Review facts — **Implemented.** A change request keeps its covered commit ("carol on the current head" / "carol @ <sha>"); a PR with a change request no longer also reports "no review or receipt". `COMMENTED`/`DISMISSED` reviews are kept in `facts["other_reviews"]` and counted in the evidence column, never toward approval. Fixtures #120 (change request on the head, green CI → exactly that one reason) and #123 (on an older head → the veto stands).
5. [Should] Empty pins with a READY row — **Implemented.** The pin line reads "no pins: every READY PR (N) is waiting on a prerequisite; see its row" when READY rows exist; "no READY PRs" only when there are none (case "V6 a READY PR that is only waiting…").
6. [Should] Equal heads — **Implemented per the plan's membership rule.** The equal-head exclusion is removed; two integration-based PRs with one head contain each other and both are NEEDS RULING (fixtures #135, #136). Plan step 1 states it.
7. [Should] V1 and missing negatives — **Implemented.** `queue-redacted.json` is the real 23-PR queue with private text replaced, replayed with per-PR expectations in `queue-expected.json` (23 cases "V1 replay #N"); the plan's V1 row records the amendment. V7: fixture #134's head appears only in #112's unusable detail and it stays READY and pinned. V12: the JSON's incomplete-proposal payload is asserted.

Not re-run on this revision: the existing suites (recorded at `488c8f297`); the final revision is qualified by the push gate's full suite before the PR.

Handing off to Reviewer (codex): re-review the fixes.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
