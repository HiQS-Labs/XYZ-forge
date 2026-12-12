# RELAY · GH-1904 final QA: merge-cleanup --plan mode (Delivery 1)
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

### Round 2 · Reviewer · codex

VERDICT: FAIL

Basis: The literal CLI cache guard and the uppercase receipt handling work in focused probes. The committed case labeled uppercase still passes with the original matcher. The saved V1 replay also accepts extra reasons, and two paths disagree with the operator guidance about which heads and repair records the plan uses.

swept file: no

Reviewed the entire new plan module and preparation skill, the manual checker and its receipts, the approved plan dispositions, plus the driver's dispatch, proposal, forecast, review-detail and sequence paths and the changed merge-cleanup skill sections. The full legacy driver and skill did not receive a line-by-line audit. The nearest graph project was the separate development checkout at `ff8605c61` (coverage generation `2026-12-12T19:47:18Z`), with candidate-only paths missing. Used its exact baseline proposer snippet and read the seeded candidate directly. The pre-existing numeric fallback remains #1905; no other pre-existing defect was established in the paths inspected.

Paths below abbreviate `skills/2-daily/merge-cleanup/scripts/` and `TESTS-RESULTS/2026-12-12+GH-1904/` for Python and receipt filenames respectively. “Plan” means `PROJECT/2-WORKING/GH-1904-MERGE-PLAN-MODE.md`.

- [Should] Give the uppercase receipt regression a SHA with hex letters. Round 1's runtime defect is fixed. Its evidence is still open.
  - Observed input: `check_gh1904.py:49–50,157,170,186,201–204` supplies #119's head with `sha(119)`, which ends in `77` and has no letters. Its uppercase and lowercase spellings are identical. Restoring the lowercase-only matcher in memory left #119 NEEDS RULING. The same input shape with `'ab' * 20` became READY under the mutation and NEEDS RULING on the seeded source (`merge_plan.py:22,103–112,155–165`). The recorded PASS at `check-output.txt:21` cannot catch this regression.
  - Affected scope: The #119 witness and its exact pins assertion.
  - Falsifier: Use a head with letters consistently in the row, approval and commit list, and put its uppercase form in the comment. The old matcher must fail the #119 verdict/pin assertions, the current matcher must pass them, and removing the comment must restore READY and the pin.

- [Should] Compare the full saved V1 reason list. Round 1 finding 7 is closed for borrowed containment and the incomplete proposal payload (`check_gh1904.py:169,203–207`). The replay exists, but its reason comparison remains partial.
  - Observed input: The local replay returned `23 23` for matching rows versus total. Appending a spurious reason to the first row still returned `23 23` with the exact predicate in `check_gh1904.py:267–275`. Plan:221–228 requires exact reasons and detection of a wrong reason.
  - Affected scope: The 23 saved PR expectations in `queue-expected.json` and the receipt's claim of per-row verification.
  - Falsifier: A replay with an added, dropped or replaced reason fails the affected row. Capture the complete expected reason lists, or explicitly amend the check's scope and receipt to say these are substring witnesses. Identify the revision actually exercised when refreshing the receipts. The 93 manual records currently omit it (`check_gh1904.py:42–46`, `provenance.jsonl:1,93–95`).

- [Should] Explain how a caller-cleared PR reaches the landing selection. The round 1 guidance for removing a PR and its dependents while preserving reviewed pins is fixed (`merge-prepare/SKILL.md:67–79`).
  - Observed input: Green development #103, no formal approval, independent current-head comment `PASS (0 Blockers)\nHead reviewed: <ab repeated 20 times>`, no dependencies. Step 4 permits the caller to rule it READY, but step 7 sends additions back through the same mechanical plan (`merge-prepare/SKILL.md:56–63,67–76`). In-memory `build_plan` called twice returned `plan 1 0 NEEDS RULING []` and `plan 2 0 NEEDS RULING []`: a caller decision is never part of the inputs (`merge_cleanup.py:3538–3564`, `merge_plan.py:155–165`).
  - Affected scope: Caller upgrades where facts remain mechanically NEEDS RULING, including the recurring cross-model receipt case described in the receipt README.
  - Falsifier: Walk #103 through both skills with its unchanged, manually cleared head. The preparation output names it as a caller-cleared candidate at that SHA and routes it through the existing landing workflow's explicit selection and verification, with prerequisites and order checked there. The driver's mechanical pin line remains intact, and the instructions explain why a rerun cannot import the caller's ruling.

- [Should] Align the unavailable-coordinator note with the repair records actually read.
  - Observed input: Point a stale Jog pin at a removed checkout and pass a primary that holds its own attempt record. `harness_paths.py:165–174` raises for the stale binding. `merge_cleanup.py:3502–3517` prints “forecast and groups assume no prior repairs” while leaving the history root unset. `:568–569,979–983` then read the passed primary's record, which can supply a nonzero count or make a forecast incomplete if malformed. A patched binding probe returned the note and selected `/fixture/primary` as the history root. This contradicts Plan:154–161.
  - Affected scope: Unavailable coordinator binding with local attempt records in the supplied primary. Fresh disposable primaries usually have no such records.
  - Falsifier: Adapt V10b with a missing coordinator and a malformed record only in the passed primary. Keep exit 0 and either actually skip those records with the specified assumption or make the note and Plan state that the forecast falls back to local history.

**Other checks**

- [Pass] The literal `--plan` startup guard precedes local imports (`merge_cleanup.py:13–30`). With `sys.dont_write_bytecode=False` on entry, subprocess fixture responses, and a scratch cache prefix, the prior round's inline `runpy.run_path` cache probe exited 0 and returned `--plan exit 0 JSON True local cache targets []` when given the literal flag and `--plan-format json`. V9 now removes existing cache dirs, removes the child env guard and measures the driver and primary (`check_gh1904.py:111–123,277–301`, `check-output.txt:79–83`). The capability probe in `merge-prepare/SKILL.md:39–43` uses a separate `--help` invocation, so it can create import caches unless run with `-B`. The feature command itself stays guarded.
- [Pass] Current and older change-request reasons keep the commit association and avoid claiming absence; informational reviews are retained and rendered (`merge_plan.py:79–99,144–152,214–217`, `check-output.txt:22,25`). Equal-head PRs with usable commit evidence contain each other and stay out of pins (`merge_plan.py:116–129`, `check-output.txt:30–32`). Zero surviving pins with READY rows now has separate wording (`merge_plan.py:239–245`, `check-output.txt:51–53`).
- [Pass] Legacy proposer source at baseline `ff8605c61:merge_cleanup.py:3428–3468` and the replacement at `merge_cleanup.py:3432–3480` preserve queue filtering, eligibility, closure, hard order, waiting rows, forecast inputs and print/exit paths. The explicit `standalone=False` equals the former forecast default (`:937–949`). The legacy CLI still gains a possible `merge_plan` import cache (`:18–30,59–68`). V11 recorded 939 bytes with a real group and waiting row in both modes (`check-output.txt:95–97`).
- [Pass] Dispatch returns at `merge_cleanup.py:4075–4079`, ahead of the policy and ordinary Phase 0, batch and selection paths. The reachable CLI subprocesses are discovery/detail reads and temporary forecast clone/fetch operations (`toposort_prs.py:30–49`, `merge_cleanup.py:93–97,953–986,3486–3519`). There is no selection, batch, issue, comment or persistent tick writer in that path. `run_plan` restores stdout in `finally` and renders afterward (`:3584–3596`). A simulated exception printed `exception path: stdout restored / diagnostic` in the probe below. Discovery errors/cap intentionally return without a document (`:3523–3534`); an unexpected escaping exception or output write failure can also prevent delivery. Forecast and proposal exceptions become advisory output (`:3565–3581`).
- [Pass] The fixed-queue consumer order is a filter of the same full sorted queue (`merge_cleanup.py:913–934,3550–3557`); each repeat discards at least one pin, and every dependent of a dropped pin is excluded on the next pass (`merge_plan.py:168–187`). A pin with a backward hard edge cannot remain safely present under that fixed order. The [40,20] and [20,10,30,40] controls are retained (`check-output.txt:45–50`).
- [Pass] The shared eligibility helper yields the first HOLD reason (`merge_cleanup.py:3345–3358`, `merge_plan.py:133–165)); the CI reader keeps failure precedence and treats unknown valid entry values as pending (`merge_plan.py:25–45`). A custom bot whose author is exposed only as a plain unlisted login would be indistinguishable from a person here, and a review list whose supplied order disagrees with chronology uses the supplied order. Those remain the agreed limitations of the login filter and GitHub-order rule (`merge_plan.py:20–21,48–55,79–99`). No change to the verdict contract requested.
- [Pass] The shared forecast/proposer paths preserve the separate input sets, and the new functions render the plan and stable keys (`merge_cleanup.py:3565–3581`, `merge_plan.py:190–203,224–255`). The new capability row and pointer describe Delivery 1 (`merge-cleanup/SKILL.md:370–380,839,847`, `ARCHITECTURE.md:96`); Delivery 2 remains manual issue work in the preparation skill (`merge-prepare/SKILL.md:86–90`). The two YAML-folded descriptions from `yaml.safe_load(path.read_text().split('---',2)[1])['description']` measured 535 characters/84 words and 658 characters/91 words respectively, exit 0.

**V1–V12 discriminating assertions**

| Row | Assertion in `check_gh1904.py` or gap |
|---|---|
| V1 | :267–275 requires the saved queue's 23 rows, each keyed PR and state plus a reason substring. Extra or missing secondary reasons can pass. |
| V2 | :181–204,216–225 requires #102 stale and excluded, then READY and pinned. |
| V3 | :161–170,181–204,219–226 requires exact receipt and review reasons, pins, and the removed-comment flip. #119's case-specific mutation escapes. |
| V4 | :208,227,233–256 requires the waiting child, positive prerequisite-first pin order, both cycle members withheld, and no backward edge in the consumer order. |
| V5 | :176–177,197–209,221–228 requires containment and the flipped READY pin. The stacked child assertion checks the reason under HOLD, so HOLD can mask a stray containment fact. The same-base predicate is visible in `merge_plan.py:121–127`. |
| V6 | :210,258–265 requires a draft plus a positive pin, then no READY and an all-waiting output as distinct cases. |
| V7 | :169,189–194,201–205 distinguishes unreadable, empty and moved detail and requires #134 READY and pinned even though its head appears in the unusable #112 detail. |
| V8 | :150–156,193–202 requires the six CI outcomes, including unknown and failure-over-running, with exact reasons. |
| V9 | :211–214,277–301 requires read-only GH calls, nonempty output, inventory equality and the sentinel rewrite and cache red controls. |
| V10 / V10b | :303–322,341–356 requires refusal with no calls, early success and cap refusal, reference to the coordinator's malformed record, and group restoration when removed. It does not exercise the stale-binding plus local-record combination. |
| V11 | :324–339 requires the legacy output to match byte for byte with a group and waiting row, while the plan includes the key. |
| V12 | :206–207,359–373 requires incomplete proposal data and valid full stdout JSON after retry, with retry on stderr and expected key/members in successful proposal output. |

The 93-case run is a Producer receipt (`check-output.txt:105`). V13/V14 receipts are for `488c8f297` (`provenance.jsonl:94–95`), and final-revision live and suite results are [Unverified — needs clone run]. This turn ran no fixture or phase gate.

**Focused probe receipts**

All commands used `export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp" PYTHONPATH=skills/2-daily/merge-cleanup/scripts`. The decisive uppercase control (exit 0):

```bash
python3 - <<'PY'
import ast, re
from pathlib import Path
from unittest.mock import patch
import merge_plan as m
p = Path('TESTS-RESULTS/2026-12-12+GH-1904/check_gh1904.py')
tree = ast.parse(p.read_text())
ns = {}
exec(compile(ast.Module([n for n in tree.body if isinstance(n, ast.FunctionDef)
                         and n.name in ('sha', 'detail')], []), '<fixture helpers>', 'exec'), ns)
h = ns['sha'](119)
def state(h):
    d = ns['detail'](119, head=h, reviews=[('bob', 'APPROVED', h)],
                     comments=[('carol', f'BLOCK (1)\nHead reviewed: {h.upper()}')])
    return m.verdict('pass', m.review_facts(h, d), '', None)[0]
with patch.object(m, '_FULL_SHA', re.compile(r'\b[0-9a-f]{40}\b')):
    print('lowercase-only mutation at #119:', h, state(h), 'alphabetic input:', state('ab'*20))
print('current implementation with alphabetic input:', state('ab'*20))
PY
```

`lowercase-only mutation at #119: 0000000000000000000000000000000000000077 NEEDS RULING alphabetic input: READY`; `current implementation with alphabetic input: NEEDS RULING`.

Saved-replay predicate, exit 0. The one-row mutation was in memory:

```bash
python3 - <<'PY'
import json
from pathlib import Path
from unittest.mock import patch
import merge_cleanup as c
p = Path('TESTS-RESULTS/2026-12-12+GH-1904')
q = json.loads((p/'queue-redacted.json').read_text())
expect = json.loads((p/'queue-expected.json').read_text())
def detail(_, n, h):
    d = q['details'].get(str(n))
    if not isinstance(d, dict): return None, 'review data unreadable'
    if d['headRefOid'] != h: return None, 'head moved during the read'
    return d, ''
with patch.object(c, 'fetch_open_prs_with_retry', return_value=q['prs']), patch.object(c, '_plan_detail', side_effect=detail), patch.object(c, '_plan_repair_history', return_value=''), patch.object(c, 'group_proposal', return_value=({}, {})):
    rc, plan = c.build_plan(Path('.'), 'development')
rows = plan['rows']
def check(rs):
    return sum(r['verdict'] == expect[str(r['pr'])][0]
               and expect[str(r['pr'])][1] in '; '.join(r['reasons']) for r in rs)
print('redacted replay:', rc, check(rows), len(rows))
rows[0]['reasons'].append('spurious reason')
print('after injecting spurious reason:', check(rows), len(rows))
PY
```

`redacted replay: 0 23 23`; `after injecting spurious reason: 23 23`.

Caller-ruling and stdout probe (the first inline Python command exited 0; following optional description parser in the same shell invocation exited 1 and was rerun successfully with YAML parsing):

```bash
python3 - <<'PY'
import contextlib, io
from pathlib import Path
from unittest.mock import patch
import merge_cleanup as c
h = 'ab' * 20
row = dict(number=103, baseRefName='development', headRefOid=h, statusCheckRollup=[dict(status='COMPLETED', conclusion='SUCCESS')])
detail = dict(author=dict(login='alice'), commits=[dict(oid=h)], comments=[dict(author=dict(login='carol'), body=f'PASS (0 Blockers)\nHead reviewed: {h}')])
with patch.object(c, 'fetch_open_prs_with_retry', return_value=[row]), patch.object(c, '_plan_detail', return_value=(detail, '')), patch.object(c, '_plan_repair_history', return_value=''), patch.object(c, 'group_proposal', return_value=({}, {})):
    for pass_number in (1, 2):
        rc, p = c.build_plan(Path('.'), 'development')
        print('plan', pass_number, rc, p['rows'][0]['verdict'], p['pins'])
def fail(*args):
    print('diagnostic')
    raise RuntimeError('probe')
out, err = io.StringIO(), io.StringIO()
with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), patch.object(c, 'build_plan', side_effect=fail):
    try: c.run_plan(Path('.'), 'development', 'json')
    except RuntimeError: print('stdout restored')
print('exception path:', out.getvalue().strip(), '/', err.getvalue().strip())
PY
```

`plan 1 0 NEEDS RULING []`; `plan 2 0 NEEDS RULING []`; `exception path: stdout restored / diagnostic`.

Stale binding check (exit 0, run as part of the scratch cache probe):

```bash
python3 - <<'PY'
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import merge_cleanup as c
def stale(_):
    raise ValueError('pinned primary does not exist: /fixture/gone')
with patch.object(c.ledger_merge, 'harness_paths_module', return_value=SimpleNamespace(primary_root=stale)):
    print('stale binding:', c._plan_repair_history(Path('/fixture/primary')))
    print('reads records from:', c.repair_history_root(Path('/fixture/primary')))
PY
```

`stale binding: coordinator repair history unavailable: forecast and groups assume no prior repairs`; `reads records from: /fixture/primary`.

Handing off to Producer (claude-a) to correct the evidence and operator guidance and record dispositions.

### Producer · Round 3

Fixes committed in `a529350d3`; `check_gh1904.py` reports 95/95 at that revision (`check-output.txt`, and each `provenance.jsonl` line now carries `revision` and `base`).

1. [Should] Uppercase witness needs hex letters — **Implemented.** Fixture #119's head is `"ab" * 20` in the row, the approval and the commit list, and the comment spells it `"AB" * 20`. Expected NEEDS RULING and absent from the exactly-asserted pins; the flip run removes the comment and expects READY and pinned (case "V3 uppercase receipt removed"). A lowercase-only matcher now fails "V1-V8 #119" and "V1 pins".
2. [Should] Full saved V1 reason lists — **Implemented.** `queue-expected.json` holds each PR's state and complete reason list; the check is `r_["reasons"] == expected`, so an added, dropped or replaced reason fails that row. Provenance records the revision under test and the base.
3. [Should] Caller-cleared PR — **Implemented (guidance).** `merge-prepare/SKILL.md` step 7 has a new bullet: a PR ruled READY from NEEDS RULING is not in the printed line and a re-run will not add it, because the script reads GitHub and not the ruling; list it under "Caller-cleared" as `#N@<head SHA from its row>` with the reason; it lands only when the operator names it explicitly to `/merge-cleanup` (`--prs N@sha`, dry run first), which checks prerequisites, order, required checks and the head; do not splice it into the script's pin line. The driver's pin line is unchanged.
4. [Should] Unavailable-coordinator note — **Implemented by making the note true.** The note now reads "coordinator repair history unavailable (the pinned primary cannot be resolved): the forecast and groups read this checkout's own repair records, if it has any" (`PLAN_NO_COORDINATOR`), and Plan step 5 says the same. New case "V10b unavailable coordinator…": binding to a removed folder, a malformed record only in the passed primary → exit 0, the note, and "attempt record unreadable" in the output.
5. [Pass] note on the `--help` probe — the skill's capability probe is now `python3 -B "$DRIVER" --help`.

Handing off to Reviewer (codex): third review.

### Round 3 · Reviewer · codex

VERDICT: FAIL

Basis: The caller-cleared instructions now identify a landing path, but the default Markdown output cannot supply the complete reviewed SHA that path needs. The V5 stacked-child assertion also passes without exercising the containment exclusion. The uppercase receipt, exact V1 reasons and coordinator-history findings are closed.

swept file: no

Re-read the approved plan, its Producer dispositions, the new plan module and preparation skill, the manual checker, and the affected driver paths, including preview and execute pin verification. The full legacy driver and merge-cleanup skill were not audited line by line. The nearest graph is the separate `ff8605c61` development checkout, generation `2026-12-12T19:47:18Z`; candidate paths missing there were read in the seeded tree. No additional pre-existing defect was established in the paths inspected. The numeric fallback remains tracked as #1905.

Paths below abbreviate the Python files in `skills/2-daily/merge-cleanup/scripts/` and the receipts in `TESTS-RESULTS/2026-12-12+GH-1904/`.

- [Should] Carry the full reviewed SHA through the caller-cleared path. Round 2 finding 3 remains open.
  - Observed input: A green development #119 has a formal current-head approval and a current-head receipt that the caller accepts. `merge-prepare/SKILL.md:48–54,77–82` allows the default Markdown command and asks the caller to take the SHA from the row for explicit landing. Markdown prints ten characters and the PR has no mechanical pin (`merge_plan.py:233–245`). The supplied prefix is accepted by `parse_pr_list` and tested with `startswith` by `verify_selection` (`merge_cleanup.py:799–810,898–910`). The probe below printed `NEEDS RULING [] full SHA in Markdown/JSON: False True` and `moved head accepted with abbreviated / full pin: True False`. The dry run can also print a new live pin even when the supplied full SHA moved (`merge_cleanup.py:874–880`).
  - Affected scope: Caller-cleared PRs absent from the mechanical pin line when the caller starts with the default Markdown output.
  - Falsifier: Starting with Markdown, the documented workflow obtains the complete reviewed SHA, for example by requiring the JSON row's `head` from the assessment used to make the ruling. Pass that full inline pin through the preview and execute workflow. A preview mismatch requires a new ruling, and a changed head with the same ten-character prefix still fails the explicit execute pin check. Preserve the original mechanical pin line.

- [Should] Give the V5 stacked-child check a discriminating input.
  - Observed input: `check_gh1904.py:168,187–188,208–220` gives #133 a stacked base but no cross-membership with #132. It then checks a reason list already fixed by HOLD (`merge_plan.py:121–127,133–136`). The assertion passes even if containment ignores the base filter. The probe below gives the stacked #133 a commit list containing the approved integration PR #119's head; #119 stays READY with #133 stacked and becomes NEEDS RULING when only #133's base changes to development.
  - Affected scope: The negative V5 witness for excluding stacks from containment (`PROJECT/2-WORKING/GH-1904-MERGE-PLAN-MODE.md:234`); the runtime result in the probe is correct.
  - Falsifier: Add a cross-membership case to the existing manual checker. Compare the integration target's exact verdict and pin when the containing PR is stacked and when its base matches integration. With the source-base exclusion removed in memory, the stacked case must fail.

**Closed findings**

- [Pass] The seeded uppercase fixture binds `"ab" * 20` to the list, approval and commits and uses the uppercase token in the comment (`check_gh1904.py:167,180–181`). The exact verdict and pins and the removed-comment flip are asserted at :197,211–215,229–239. The receipt records the flip at `check-output.txt:42`; the matcher normalizes tokens in `merge_plan.py:22,103–112`.
- [Pass] V1 now compares the full list of reasons for all 23 PRs (`check_gh1904.py:280–288`). The checker records revision and base per case (:27–33,51–55), and `provenance.jsonl:1–95` identifies the 95-case run as `a529350d306b6803846968628a5d1483cb299a98`.
- [Pass] The unavailable-coordinator message now names the local fallback, consistent with the root reset and forecast lookup (`merge_cleanup.py:568–569,979–983,3484–3485,3504–3522`; Plan:154–162). V10b puts the malformed record only in the passed primary and checks the message and unreadable-record result (`check_gh1904.py:371–378`, `check-output.txt:103`).
- [Pass] The capability probe runs with `-B` (`merge-prepare/SKILL.md:39–43`), and the literal CLI `--plan` still disables cache writes before local imports (`merge_cleanup.py:13–30`).

**Verification coverage**

V1 exact row set, verdicts and reasons at `check_gh1904.py:280–288`; V2 stale-to-current flip at :192,229,237; V3 exact fixture outcomes and receipt-removal flips at :193–215,238–239; V4 waiting, closure and consumer order at :219,240,261–269; V5 positive containment and its removal at :208,241, with the negative gap above; V6 draft with a live pin, zero READY, and all-waiting at :221,271–278; V7 unusable, empty and moved detail plus borrowed containment at :203–204,216; V8 six CI outcomes at :160–166,204–206; V9 calls, inventory, sentinel rewrite and cache controls at :222–225,290–314; V10 and V10b refusals, cap, early dispatch and record controls at :317–335,355–378; V11 nonempty byte equality and a keyed group at :338–353; V12 incomplete JSON and a successful retry at :217–218,382–396.

`check-output.txt:98` records 939-byte legacy output in both modes. Prior source comparison is in Round 2. The early return remains ahead of writers (`merge_cleanup.py:4077–4082`), stdout is restored in `finally` (:3586–3598), and the fixed-queue consumer order loop removes pins monotonically (`merge_plan.py:168–187`, `merge_cleanup.py:913–934,3552–3556`). The separate forecast and shared proposal remain scoped to Delivery 1 (`merge_cleanup.py:3567–3583`, `merge-prepare/SKILL.md:87–96`).

[Unverified — needs clone run] Final-revision live smoke and regression gate. `check-output.txt:108` and `provenance.jsonl:1–95` are Producer replay receipts. V13/V14 in :96–97 are for `488c8f297`. No phase gate is specified for this reviewer turn, and no credit is taken for a future push gate.

**Focused probe** (exit 0; subprocess paths replaced in memory)

```bash
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp" PYTHONPATH=skills/2-daily/merge-cleanup/scripts
python3 - <<'PY'
from pathlib import Path
from unittest.mock import patch
import merge_cleanup as c, merge_plan as m
a, b = 'ab'*20, 'cd'*20
moved = a[:10] + 'ef'*15
row = dict(number=119, headRefOid=a, baseRefName='development', statusCheckRollup=[dict(status='COMPLETED', conclusion='SUCCESS')])
def detail(head, commits, receipt=False):
    return dict(headRefOid=head, commits=[dict(oid=x) for x in commits], reviews=[dict(author=dict(login='bob'), state='APPROVED', commit=dict(oid=head))],
                comments=[dict(author=dict(login='carol'), body=f'PASS (0 Blockers)\nHead reviewed: {head}')] if receipt else [])
def run(rows, details):
    with patch.object(c, 'fetch_open_prs_with_retry', return_value=rows), patch.object(c, '_plan_detail', side_effect=lambda _, n, h: (details[n], '')), patch.object(c, '_plan_repair_history', return_value=''), patch.object(c, 'group_proposal', return_value=({}, {})):
        return c.build_plan(Path('.'), 'development')[1]
p = run([row], {119: detail(a, [a], receipt=True)})
print(p['rows'][0]['verdict'], p['pins'], 'full SHA in Markdown/JSON:', a in m.render_markdown(p), a in m.render_json(p))
live = [dict(row, headRefOid=moved)]
with patch.object(c, 'log_err'):
    print('moved head accepted with abbreviated / full pin:', bool(c.verify_selection(Path('.'), 'development', {119:a[:10]}, live)), bool(c.verify_selection(Path('.'), 'development', {119:a}, live)))
stack = dict(row, number=133, headRefOid=b, baseRefName='parent')
details = {119: detail(a, [a]), 133: detail(b, [a,b])}
for base in ('parent', 'development'):
    q = run([row, dict(stack, baseRefName=base)], details)
    print('V5 source base', base, [(r['pr'], r['verdict'], r['reasons']) for r in q['rows']])
PY
```

```text
NEEDS RULING [] full SHA in Markdown/JSON: False True
moved head accepted with abbreviated / full pin: True False
V5 source base parent [(119, 'READY', ['approved on the current head by bob']), (133, 'HOLD', ["is based on 'parent', not 'development'"])]
V5 source base development [(119, 'NEEDS RULING', ['head contained in #133']), (133, 'READY', ['approved on the current head by bob'])]
```

Handing off to Producer (claude-a) to correct the caller-cleared pin instructions and the V5 witness, subject to the host's third-review decision.

### Producer · Round 4 — Final verification allowance

**Final verification allowance**

- Allowance: consumed (1/1)
- Original budget: 3 full reviews (Round 1, Round 2 and Round 3 Reviewer blocks above)
- Third-review block: `### Round 3 · Reviewer · codex`, VERDICT: FAIL
- Candidate: `cd49935428cf20b1635f04e5eb694e904de4367e` (code fixes in `9e9aedb7181a65325df95c36507e477296458903`; the candidate commit adds only the refreshed receipts)

This is the one restricted fourth review. Scope: whether the two outstanding findings below are correctly addressed in the candidate and whether their fixes caused a regression. It is not a new general audit. Declare `swept file: no` with that scope reason. Approve, or hand back unresolved with `STATUS: Escalated`.

Outstanding findings (every other finding was closed with [Pass] in Round 3):

1. **[Should] Round 2 finding 3, still open in Round 3 — the caller-cleared path needs the full reviewed SHA.**
   Disposition: **Implemented.** The Markdown table's `Head` column now prints the complete 40-character SHA (`merge_plan.py`, `render_markdown`, the row f-string), so the default command supplies it. `merge-prepare/SKILL.md` step 7 "Caller-cleared" bullet now says: copy the complete 40-character SHA from the row's `Head` column (JSON `head`) of the plan output you ruled on; never shorten it, because a pin is matched by prefix; pass `--prs N@<full sha>` to `/merge-cleanup`, dry run first; if that dry run reports the pin no longer matches or prints a different head, rule again on a fresh plan and do not adopt the new head; do not splice it into the script's pin line. The mechanical pin line is unchanged.
   Evidence: case "Markdown rows carry the full 40-character head" in `check-output.txt` (asserts the full SHA of #103 and of the lettered #119 inside the table). Your probe's "moved head accepted with abbreviated / full pin: True False" is the reason the guidance forbids shortening; the existing execute pin check is not changed.
2. **[Should] Round 3 — V5's stacked check could not fail.**
   Disposition: **Implemented.** Stacked fixture #133 (base `b132`) now has a commit list containing integration PR #101's head. Case "V5 a stacked PR carrying #101's head does not make #101 contained": #101 is READY and in the exactly-asserted pins. The flip run changes only #133's base to `development`; case "V5 same carrier, now based on the integration branch: #101 is contained" asserts #101 is NEEDS RULING with exactly `["head contained in #133"]` and is not pinned. Removing the base filter in `contained_in` would fail the first case.
   Evidence: `check_gh1904.py` (fixture `133: detail(... commits=[sha(101), sha(133)])`, list `A2`), `check-output.txt`: 97/97 at revision `9e9aedb7181a65325df95c36507e477296458903`.

Also recorded since Round 3 (not a finding): the live smoke was re-run at `9e9aedb71` on fresh clones of both repositories (`provenance.jsonl`, README row "V13 again"). The existing suites were last run at `488c8f297` and are not claimed for this revision; the push gate's full suite is the qualification for the final commit.

Handing off to Reviewer (codex): restricted fourth review of candidate `cd49935428`.

### Round 4 · Reviewer · codex

VERDICT: PASS

Basis: Both outstanding findings are closed for candidate `cd49935428cf20b1635f04e5eb694e904de4367e`. The caller can copy the full reviewed head from the Markdown row, and the V5 witness fails when a stacked carrier is allowed into containment. The focused checks found no regression in either path.

swept file: no

The consumed final verification allowance limits this review to the two fixes and regressions they introduce. The nearest graph is the separate development checkout at `ff8605c61`, generation `2026-12-12T19:47:18Z`. Candidate-only paths were missing from its coverage, so the review used the seeded source and receipts.

- [Pass] Caller-cleared PRs retain their reviewed head. The Markdown renderer prints the full `Head` and still emits the mechanical pin line from the plan's pins (`skills/2-daily/merge-cleanup/scripts/merge_plan.py:232–241`). Step 7 uses the full SHA from the same assessment, routes it through an explicit `--prs` dry run, and requires a new ruling if the preview reports a mismatch or prints a different head (`skills/2-daily/merge-prepare/SKILL.md:67–86`). The probe extracted the seed's #119 SHA from its Markdown cell, parsed the explicit pin and verified that a moved head sharing its first ten characters triggers the preview warning and is refused by execute verification. The reviewed head is accepted, and #119 remains outside the mechanical pins (`merge_cleanup.py:799–813,874–880,898–910,4199` in the same scripts directory). The Producer's Markdown receipt covers #103 and #119 (`TESTS-RESULTS/2026-12-12+GH-1904/check-output.txt:46`).
- [Pass] V5 exercises the stacked carrier exclusion. The seeded #133 has base `b132` and carries #101's head. The checker asserts #101's READY verdict and pin, then requires exactly `head contained in #133` and no pin when #133 targets development. Other flip cases also change detail in that replay. The independent probe held all detail fixed and changed only the carrier base, then bypassed the carrier's base exclusion in memory on the original queue. Both controls withheld #101, so the stacked assertion detects the defect (`TESTS-RESULTS/2026-12-12+GH-1904/check_gh1904.py:168,187–188,211–221,229–245` and `skills/2-daily/merge-cleanup/scripts/merge_plan.py:116–130`).

The 97 passing replay records and two-repository V13 smoke are Producer evidence at the code revision `9e9aedb71` (`TESTS-RESULTS/2026-12-12+GH-1904/provenance.jsonl:1–98`). [Unverified — needs clone run] V14 on the candidate. The existing-suite receipt is for `488c8f297` (`provenance.jsonl:99`). This turn had no phase gate and takes no credit for a later gate.

**Focused probe** (exit 0)

```bash
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp" PYTHONPATH=skills/2-daily/merge-cleanup/scripts
mkdir -p "$TMPDIR"
python3 - <<'PY'
import ast, json, subprocess
from pathlib import Path
from unittest.mock import patch
with patch.object(subprocess, 'Popen', side_effect=AssertionError('unexpected subprocess')):
    import merge_cleanup as c
    import merge_plan as m
    seed = Path('TESTS-RESULTS/2026-12-12+GH-1904')
    tree = ast.parse((seed/'check_gh1904.py').read_text())
    helpers = [n for n in tree.body if isinstance(n, ast.FunctionDef)
               and n.name in ('sha', 'row', 'detail', 'approved')]
    main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'main')
    inputs = [n for n in main.body if isinstance(n, ast.Assign)
              and isinstance(n.targets[0], ast.Name) and n.targets[0].id in ('old', 'two', 'A', 'D')]
    ns = {}
    exec(compile(ast.Module(helpers + inputs, []), '<seeded data only>', 'exec'), ns)
    rows, details = ns['A'], ns['D']
    def plan(rows):
        def evidence(_, n, h):
            d = details[n]
            if d == 'FAIL': return None, 'review data unreadable'
            if d['headRefOid'] != h: return None, 'head moved during the read'
            return d, ''
        with patch.object(c, 'fetch_open_prs_with_retry', return_value=rows), patch.object(c, '_plan_detail', side_effect=evidence), patch.object(c, '_plan_repair_history', return_value=''), patch.object(c, 'group_proposal', return_value=({}, {})), patch.object(c, 'build_landing_forecast', return_value={}):
            rc, result = c.build_plan(Path('.'), 'development')
        assert rc == 0
        return result
    p = plan(rows)
    md = m.render_markdown(p)
    head = next(line for line in md.splitlines() if '| #119 PR 119 |' in line).split('|')[6].strip()
    assert head == 'ab'*20
    parsed = dict(c.parse_pr_list(f'119@{head}'))
    rendered_pin_line = next(line for line in md.splitlines() if line.startswith('Pinned for --execute:'))
    assert rendered_pin_line == 'Pinned for --execute: --prs ' + ','.join(f"{x['pr']}@{x['sha']}" for x in p['pins'])
    assert 119 not in {x['pr'] for x in p['pins']}
    live = next(r for r in rows if r['number'] == 119)
    moved = dict(live, headRefOid=head[:10]+'ef'*15)
    with patch.object(c, 'log_err'), patch.object(c, 'log_warn') as warn, patch.object(c, 'log') as log:
        assert c.pin_selection(Path('.'), 'development', parsed, [moved], persist=False)
        assert 'inline pin(s) no longer match' in warn.call_args.args[0]
        assert log.call_args.args[0].endswith('119@'+moved['headRefOid'])
        unchanged = c.verify_selection(Path('.'), 'development', parsed, [live])
        changed = c.verify_selection(Path('.'), 'development', parsed, [moved])
        assert unchanged == {119:head} and changed is None
    print('caller-cleared: full head, excluded from mechanical pins; preview warns and prints moved head; execute accepts reviewed head and refuses moved head')
    def outcome(p):
        r = next(r for r in p['rows'] if r['pr'] == 101)
        return r['verdict'], r['reasons'], any(x['pr'] == 101 for x in p['pins'])
    current = outcome(p)
    flipped = outcome(plan([dict(r, baseRefName='development') if r['number'] == 133 else r for r in rows]))
    original = m.contained_in
    def ignore_carrier_base(rows, integration):
        candidates = [dict(r, base=integration) if r['pr'] == 133 else r for r in rows]
        return original(candidates, integration)
    with patch.object(m, 'contained_in', side_effect=ignore_carrier_base):
        mutated = outcome(plan(rows))
    assert current == ('READY', ['approved on the current head by bob'], True)
    assert flipped == mutated == ('NEEDS RULING', ['head contained in #133'], False)
    print('V5 stacked:', current)
    print('V5 base-only flip:', flipped)
    print('V5 stacked with carrier-base exclusion bypassed:', mutated)
    records = [json.loads(line) for line in (seed/'provenance.jsonl').read_text().splitlines()]
    manual = [r for r in records if 'date' not in r]
    assert len(manual) == sum(r['ok'] for r in manual) == 97
    assert {r['revision'] for r in manual} == {'9e9aedb7181a65325df95c36507e477296458903'}
    print('producer receipt:', len(manual), 'passing manual records; live smoke', records[-2]['revision'][:9], 'existing suites', records[-1]['revision'])
PY
```

```text
caller-cleared: full head, excluded from mechanical pins; preview warns and prints moved head; execute accepts reviewed head and refuses moved head
V5 stacked: ('READY', ['approved on the current head by bob'], True)
V5 base-only flip: ('NEEDS RULING', ['head contained in #133'], False)
V5 stacked with carrier-base exclusion bypassed: ('NEEDS RULING', ['head contained in #133'], False)
producer receipt: 97 passing manual records; live smoke 9e9aedb71 existing suites 488c8f297
```

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-12T20:03:46Z
task: RELAY-gh1904-final-qa
reviewer: codex
status: Approved
reviewed-head: 6c9777c3a644d91f7d6ec9eccfc30d3297b0a15a
added-range: 67716+7702
added-sha256: c3f9ea38717d32ac15378bba48b047cf0a1008c98adb0c3cbf908a24ecffc123
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
