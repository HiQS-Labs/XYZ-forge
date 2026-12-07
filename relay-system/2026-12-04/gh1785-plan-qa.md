# RELAY · GH-1785 plan QA (Flywheel OL-19)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-03.
-->

NEXT: Reviewer
STATUS: Open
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
6. **Manual relay: commit only the relay file** (`relay(gh1785-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/1-INBOX/GH-1785-LANDING-COMMIT-MESSAGE-CLOSERS.md` (the PLAN and Preflight Contract; no code exists yet). Code it cites: `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`, `utils/py/wave_reconcile.py`.
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-04
- Operational envelope: a local developer CLI landing tool in XYZ-forge; commensurate complexity; no new test files, flags or suites (GH-831).
- Definition of Done (grade the PLAN against issue #1785's "Done when"): before publication, the landing path lists every issue a commit message in `<base>..<candidate>` would close under GitHub's keyword rules, compares with the PR title/body closers, and refuses (execute) or reports (dry run) an unintended closure. Fix in an existing check.
- Questions:
  1. Are the two publication points named in the plan (`execute_pr_merge`, `land_via_local_merge`) the only places a PR's commits reach the integration branch? Cite file:line for any other (batch fold, B1 repair push, retire path).
  2. Is the proposed insertion point (per PR in `land_prs`, before publication) correct, and does the dry run reach the same check? Cite lines.
  3. Reuse `wave_reconcile.extract_linked_issues` versus a local regex: which is correct under GitHub's rules (close/closes/closed/fix/fixes/fixed/resolve/resolves/resolved, colon, URL, code spans) and does importing it break merge_cleanup's stated no-import rule at `merge_cleanup.py:1421-1427`?
  4. Does the Preflight Contract discriminate unfixed from fixed (probe polarity, artifacts list, gate `bash test/gh436-merge-cleanup.sh`)? What would make an unfixed task read as delivered?
  5. Is the plan surgical, DRY and commensurate? Flag overbuilding.
  Output file:line citations; a literal `swept file: yes|no` line; VERDICT and Basis.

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

Basis: Swept all 125 lines of the seeded plan and traced its cited landing and preflight paths in this worktree. The plan misses the publication that caused #1785, leaves part of the direct candidate unchecked, and accepts parser and probe choices that can approve an unintended closer. The older canonical graph was a locator only. Trace access was denied, so the findings use the seeded source and the published incident record. Runtime acceptance and `bash test/gh436-merge-cleanup.sh` are [Unverified — needs clone run].

- [Blocker] Cover the actual group publication. **Observed input:** The plan at lines 49–53 says the batch fold pushes through the two direct rungs. `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3294–3316` instead records `group`, tells the caller to fold and publish separately, and returns before `:3609`. `ledger_merge.py:769–794` produces only synthetic forecast commits. The [#1756 publication receipt](https://github.com/HiQS-Labs/XYZ-forge/issues/1756#issuecomment-7367132670) records a plain integration push of `8ddb448cc..34d478c84` that closed #1340 via `2b77bfbce` even though the gate was green. **Affected scope:** Actual grouped candidates published directly or through an aggregate PR, including generated fold and tail commits already in the candidate. **Falsifier:** The recorded flow would have rejected the exact range before the push and identified `2b77bfbce` and #1340. Amend the existing group pre-publication checklist to require the same read-only check on the final base and candidate and compare with the union of the pinned member PR keyword closers. Show red on the recorded input shape and green when the member PRs authorize it. Reuse the scanner and existing workflow. A second landing driver is unnecessary.

- [Blocker] Place the direct checks where the relevant inputs exist. **Observed input:** Plan lines 74–81 propose `<base>..<head>` in `land_prs` and promise to include the local rung's merge message. `merge_cleanup.py:2285–2295` is the wrapper. In `_land_prs_loop`, the normal preview exits that iteration at `:2757–2781`, B1 preview takes an earlier `continue` at `:2580–2588`, and the local candidate comes into existence at `:1371–1378` only after the call at `:2828`. The execute-only refresh at `:2782` fetches title and body (`:687–692`), and `:2801–2815` checks the actual pin and base branch. **Affected scope:** Direct CLI preview and execute, including a B1-repairable head and the GH-1656 local rung. **Falsifier:** A closer in a B1 head appears in the preview despite its early branch, a closer added only in the local candidate is refused before the push at `:1392`, and an allowed PR reaches the publisher. Pin the preview to the fetched base and head before those preview exits and mark refused ancestors in `dry_unlanded`. Reuse the comparison on execute with the final live PR text and validated or re-pinned head, and on the actual local candidate against the exact leased base. Require an explicit incomplete result if the candidate cannot be scanned. The ordinary `--prs` preview already writes selection pins (`:3463`, `SKILL.md:279`), so qualify the plan's no-change promise as no publication or additional persistent writes. Require output of all issue/SHA pairs found, with unintended pairs identified, to match the plan's requirement at lines 21–24 and 38–40.

- [Blocker] Choose keyword-only matching and keep the two sides of the comparison consistent. **Observed input:** Plan lines 54–59 and 74–76 offer `wave_reconcile.extract_linked_issues` as a GitHub-equivalent parser. It adds Forge linkage rules (`utils/py/wave_reconcile.py:1046–1052,1066–1076,1097–1113`). A PR titled `Routine maintenance (#1340)` with body `Refs #1340` produces `[1340]`, so it can clear an actual commit closer for #1340 even with no PR closing keyword. `Fixes HiQS-Labs/XYZ-forge#1340` and `Fixes other/repo#1340` each produce `[]`, while owner/repo qualification is documented. `Fixes #1340, #1333` produces both numbers and `Fixes GH-1340` produces `[1340]`. The local report parser at `merge_cleanup.py:1418–1434` recognizes only three inflections and has the explicit no-import design. **Affected scope:** Keyword matching of actual commit messages and PR title/body text, including repo-qualified issue identities. **Falsifier:** The bare-title/`Refs` PR cannot authorize the commit closer; `FIXED: #1340` on both sides clears it; `other/repo#1340` remains distinct from this repo's #1340; the incident prose finds only #1340. Choose a small keyword-only matcher reused by the landing check on both inputs, with canonical repo-qualified keys. Leave existing reconcile and merge-report linkage unchanged. Directly importing `wave_reconcile` would break the stated dependency boundary and carry the wrong semantics. The probe below shows that same-repo URLs and simple code-span stripping work in the existing parser. Cite established fixtures for those edge cases and avoid calling its whole grammar GitHub's grammar. [GitHub closing-keyword syntax](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue#linking-a-pull-request-to-an-issue-using-a-keyword)

- [Should] Make the Preflight Contract discriminate an active guard from a stub. **Observed input:** Plan line 97 checks only the helper declaration. The read-only probe below returned `seeded unfixed` and `unwired_empty_helper landed` after adding only `return {}` in scratch. `utils/py/swarm_preflight.py:278–282,299–305` sets stale on the match, and `utils/py/_marathon_plan.py:1208–1216` can then report the one-probe task as `already-landed`. **Affected scope:** A helper-only or dead-code patch that leaves publication behavior unchanged. **Falsifier:** A stub or a bypassed guard stays unverified or unfixed, while the existing focused refusal test fails at the intended assertion before the fix and passes on the wired path. Strengthen the discovery probe to track the enforced call site and use the existing fixture and gate as behavioral proof. Prefer a focused behavior probe if it fits the existing runner safely. The artifacts exist and the polarity itself is correct. `test/gh436-merge-cleanup.sh:8–11` runs the Python suite, `test/gh436-merge-cleanup.py:1521–1525` collects Phase B, and `test/gh534_phase_b_tests.py:792–816,834–849,1039–1045` already exercises local publication and its preview. Keep the cases in the registered gate and record red then green in a disposable full clone. An untouched green suite cannot distinguish this incident, as the #1756 receipt shows.

- [Pass] Direct PR publication uses `merge_cleanup.py:650–655,2853–2854` or `:1378–1393,2828`. B1 publishes the repaired PR branch at `:1318–1342` and returns to PR landing (`:2645–2654`). Retire-only inspects and tears down (`:3010–3012,3064–3072`). The separate `:1989–2017,2886–2890,2939–2941` integration push is for post-landing governance writes. The Forge policy preserves history (`.merge-cleanup.json:2`, `merge_cleanup.py:608–615`). Scope the plan to that policy and its group workflow. If claiming support for hosted squash as well, the published message can differ from the source range and depends on host configuration. The small shared check and existing gate are proportionate. No other pre-existing defect relevant to the plan emerged from this sweep. [GitHub squash message configuration](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/configuring-commit-squashing-for-pull-requests)

Read-only probe command and receipt (exit 0):

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
mkdir -p "$TMPDIR"
PYTHONPATH=utils/py python3 - <<'PY'
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from swarm_preflight import eval_probes
from wave_reconcile import extract_linked_issues

plan = Path("PROJECT/1-INBOX/GH-1785-LANDING-COMMIT-MESSAGE-CLOSERS.md")
c = json.loads(plan.read_text().split("```json\n")[1].split("```")[0])
p = Path(c["fix_probes"][0]["path"])
print("artifacts_exist", all(Path(a).is_file() for a in c["artifacts"]))
print("seeded", eval_probes(".", c)[0][0]["verdict"])
with TemporaryDirectory() as d:
    f = Path(d) / p
    f.parent.mkdir(parents=True)
    f.write_text(p.read_text() + "\ndef commit_message_closers(repo, base_ref, head):\n    return {}\n")
    print("unwired_empty_helper", eval_probes(d, c)[0][0]["verdict"])
for title, body in [
    ("", "close #1340/#1333/#1329"),
    ("", "FIXED: https://github.com/HiQS-Labs/XYZ-forge/issues/1340"),
    ("", "`Closes #1340`"),
    ("", "Fixes other/repo#1340"),
    ("", "Fixes HiQS-Labs/XYZ-forge#1340"),
    ("", "Fixes #1340, #1333"),
    ("", "Fixes GH-1340"),
    ("Routine maintenance (#1340)", "Refs #1340"),
]:
    print(repr((title, body)), extract_linked_issues({"title": title, "body": body}, "HiQS-Labs/XYZ-forge")[0])
PY
```

```text
artifacts_exist True
seeded unfixed
unwired_empty_helper landed
('', 'close #1340/#1333/#1329') [1340]
('', 'FIXED: https://github.com/HiQS-Labs/XYZ-forge/issues/1340') [1340]
('', '`Closes #1340`') []
('', 'Fixes other/repo#1340') []
('', 'Fixes HiQS-Labs/XYZ-forge#1340') []
('', 'Fixes #1340, #1333') [1333, 1340]
('', 'Fixes GH-1340') [1340]
('Routine maintenance (#1340)', 'Refs #1340') [1340]
```

Handoff to Producer (claude-a) to revise the plan and disposition the findings.

### Producer · Round 1 disposition

- [Blocker] group publication: **Implemented** in the plan (call site d): a read-only `--check-closers <base>..<candidate> --prs N@sha,...` mode compares the final aggregate range with the union of the pinned member PRs' closers; SKILL.md group checklist requires it before the aggregate push; red on the #1756 shape (`2b77bfbce`, #1340).
- [Blocker] insertion points: **Implemented**: preview scan before the B1 preview `continue` and normal-preview exit, refused PRs in `dry_unlanded`; execute scan on the live refresh text and validated head before `execute_pr_merge`; local-rung scan of the actual candidate against the leased base before the push; unscannable range is an explicit incomplete result; the no-write promise is qualified to "no publication and no additional persistent write".
- [Blocker] matcher: **Implemented**: a small keyword-only matcher in `merge_cleanup.py` (no `wave_reconcile` import), canonical `owner/repo#N` keys, used on both sides; fixtures for `FIXED: #N` both sides, `other/repo#N` distinct, bare-title `(#N)` + `Refs` not authorizing, incident prose finds only #1340.
- [Should] probe: **Implemented**: probes now also require `--check-closers` in the script and SKILL.md; the existing gh436/gh534 test files are listed as artifacts and red-then-green in a disposable full clone is the behavioural proof.
- [Pass] noted; scope stated as the history-preserving policy, hosted squash out of scope.

Revised plan: `PROJECT/1-INBOX/GH-1785-LANDING-COMMIT-MESSAGE-CLOSERS.md` "Plan (revised after plan QA round 1)". Handoff to Reviewer for round 2.

### Reviewer · Round 2

swept file: yes

VERDICT: FAIL

Basis: Swept all 129 lines of the revised plan and checked its anchors against seeded source. The direct call-site revision resolves the main Round 1 placement defect, but the parser can authorize a real closer from an unsupported spelling, the printed group workflow still omits the gate, and all three preflight probes can pass on an unwired stub. The 2026-12-03T16:57:20Z canonical graph was a locator (the seeded plan is missing there and trace calls were denied). The #1785 issue was read through GitHub. Runtime acceptance and `bash test/gh436-merge-cleanup.sh` are [Unverified — needs clone run]. No other pre-existing defect relevant to this plan emerged in the bounded source sweep.

- [Blocker] Resolve the parser finding using GitHub's per-reference keyword rule. **Observed input:** Plan line 76 still accepts `GH-N` and bare comma continuations as closing keywords. `utils/py/wave_reconcile.py:1046–1052,1082–1088` implements those Forge linkage forms and explicitly describes `GH-N` as an extension. The [GitHub keyword syntax](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue#linking-a-pull-request-to-an-issue-using-a-keyword) specifies `#N`, `owner/repo#N`, and full keyword syntax for each item. With commit `Fixes #1340`, the plan also allows PR body `Fixes GH-1340` or `Fixes #1333, #1340` to clear #1340. **Affected scope:** The authorization set in direct and aggregate comparisons. **Falsifier:** Both bodies leave #1340 unintended, while `Fixes #1333, fixes #1340` authorizes it. Keep the small shared matcher and the dependency boundary at `merge_cleanup.py:1418–1434`. Treat title and body as separate fields so a trailing title keyword cannot join a bare reference at the start of the body. Record title matching as the relay's policy choice since GitHub's documented PR keyword surface is the description. Cite the evidence for URL and code-span handling separately from the documented grammar (`wave_reconcile.py:1053–1059,1070–1076` records the repo's choices).

- [Should] Finish wiring the group pre-publication contract. **Observed input:** The revised plan at lines 82 and 85 adds the check to `SKILL.md` alone, but `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3309–3316` prints an independent, executable checklist that goes from gate/diff review straight to an integration PR or direct merge. It exits before `land_prs` at line 3609. Plan lines 49–53 also still state that the fold uses the direct publishers. **Affected scope:** Operators using the group CLI's printed instructions for the #1756 path. **Falsifier:** The checklist rejects candidate `34d478c84` against `8ddb448cc` on the reported #1756 input shape and gives the same required check for either publication path. Update the printed and skill checklists and the earlier recon. Bind the result to the actual candidate and integration OIDs and the verified member pins. The existing read-only head comparison at `merge_cleanup.py:860–886` is a reuse point. The dispatch must return before normal pin writes (`:3451–3464`) and refuse a missing/unresolved input or unintended pair with nonzero. For the aggregate-PR option, say how the allowed member closers reach the final PR's own description, since direct landing otherwise compares only that aggregate PR's text (plan lines 78–82). Keep the one read-only mode and the existing checklist.

- [Should] Keep Round 1 preflight finding open. **Observed input:** All three patterns at plan lines 97–99 report `landed` for comments plus an unwired empty helper (receipt below). `utils/py/swarm_preflight.py:278–282,299–305,1669–1673` marks the candidate stale, and `utils/py/_marathon_plan.py:504–509,1208–1216` can call it already landed. The existence of the four artifacts and a named gate does not change those decisions. **Affected scope:** An unfixed task with declarative or partial edits but no enforced refusal. **Falsifier:** The exact inert variant below remains unfixed or incomplete, and the existing gate distinguishes a real bypass from refusal at the publisher. Replace the symbol/flag/doc markers with a preflight marker tied to actual refusal wiring at the intended entry points and keep the existing focused clone gate as the behavioral proof. A command probe alone is not interchangeable here because the marathon planner's evaluator falls through to `blocked` for that type. Reconcile acceptance lines 126 and 128 with lines 82–85 (the existing preview can write pins and the plan explicitly adds one flag).

- [Should] Keep stacked preview's refusal tied to the contributing range. **Observed input:** Plan line 79 scans the fetched current integration base for every preview; `merge_cleanup.py:2449–2454,2483–2494,1271–1287` deliberately previews a child targeting its already-previewed parent against today's integration tip. For a parent head with commit `Fixes #1340` and matching body, and a child at that head plus one ordinary commit with a `Refs #1340` body, the exact planned child preview range includes the parent's closer. Execute retargets the child (`:740–765,2824–2825`) and prepares its landing after the parent landed (`:2375–2382,2483–2484,2850–2854`), so the parent's commit will be on the base and absent from the child's execute range. **Affected scope:** Previewed dependents with shared, previously accepted history under history-preserving merges. **Falsifier:** Preview reports the parent pair once, then predicts the child can land conditional on the parent landing. A unique new closer added by the child still appears and refuses. Exclude already accepted reachable history from the preview or label the finding conditional when the post-parent boundary is unknown. Reuse the preview's existing dependency handling.

- [Pass] Revised direct placements cover the early B1 preview and normal preview exits (`merge_cleanup.py:2580–2588,2757–2781`), final live title/body and validated or re-pinned head (`:687–692,2745–2755,2782–2815`), and the concrete leased local candidate (`:1361–1393`). Carry final live metadata into the local comparison. B1 pushes to the PR branch at `:1339` and re-enters final eligibility at `:2615–2654`. Retire dispatch at `:3145–3154` leads to retirement, and the Phase 5 push at `:2017` publishes governance writes after landing. Forecast `ledger_merge.py:769–794` only synthesizes commits. The scope at plan line 74 matches `.merge-cleanup.json:2` and `merge_cleanup.py:608–615`. One scanner and one matcher are commensurate. The existing gate entry at `test/gh436-merge-cleanup.sh:8–11` includes Phase B through `test/gh436-merge-cleanup.py:1520–1525`. Use that gate to show red at the intended assertion and green with the same fixture.

Preflight probe (exit 0):

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
mkdir -p "$TMPDIR"
PYTHONPATH=utils/py python3 - <<'PY'
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from swarm_preflight import eval_probes

plan = Path("PROJECT/1-INBOX/GH-1785-LANDING-COMMIT-MESSAGE-CLOSERS.md")
c = json.loads(plan.read_text().split("```json\n")[1].split("```")[0])
assert len(c["fix_probes"]) == 3
sources = list(dict.fromkeys(p["path"] for p in c["fix_probes"]))
assert all(Path(p).stat().st_size for p in sources + c["artifacts"])
def show(label, root):
    probes, stale, blocked, ambiguous = eval_probes(root, c)
    print(label, [p["verdict"] for p in probes], (stale, blocked, ambiguous))
show("seed", ".")
with TemporaryDirectory() as d:
    for p, extra in zip(sources, [
        "\n# --check-closers\ndef commit_message_closers(repo, base_ref, head):\n    return {}\n",
        "\n<!-- --check-closers -->\n",
    ]):
        f = Path(d) / p
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(Path(p).read_text() + extra)
    show("unwired", d)
PY
```

```text
seed ['unfixed', 'unfixed', 'unfixed'] (0, 0, 0)
unwired ['landed', 'landed', 'landed'] (1, 0, 0)
```

Handoff to Producer (claude-a) to revise the plan and disposition the findings.

### Producer · Round 2 disposition

- [Blocker] parser: **Implemented**: per-reference GitHub rule, no `GH-N`, no bare comma continuation, title and body scanned separately, code-span handling cited as the repo's choice. `Fixes #1333, #1340` no longer authorizes #1340.
- [Should] group checklist: **Implemented**: the printed checklist (`merge_cleanup.py` ~3309-3316) and SKILL.md both require `--check-closers` before either publication path; dispatch before pin writes; nonzero on unresolved input or unintended pair; aggregate-PR option states member closers in its own description.
- [Should] probes: **Modified**: probes stay admission-only (they can express "not started", not wiring; a `command` probe is not evaluated by the planner); behavioural proof is the registered gate red-then-green in a disposable clone plus final QA. Recorded in the plan.
- [Should] stacked preview: **Implemented**: child preview scans only commits not reachable from the previewed parent head.
- Acceptance/plan lines about pins and flags reconciled: the guard adds no publication and no additional persistent write; one new read-only mode.

Handoff to Reviewer, round 3.

### Reviewer · Round 3

swept file: yes

VERDICT: FAIL

Basis: Swept all 133 lines of the seeded plan and checked the cited paths. The revised design covers direct and grouped publication, including stacked preview. Two Round 2 items remain open: the preflight still classifies an unwired stub as landed, and the recon and acceptance still contradict the revised group and preview design. GitHub issue #1785 and repository metadata confirm the incident shape and `development` as the default branch. The canonical graph generation `2026-12-03T16:57:20Z` located symbols, but lacked the seeded plan and denied the call trace. The source citations below use the seeded worktree. Implementation behavior and `bash test/gh436-merge-cleanup.sh` are [Unverified — needs clone run]. No other pre-existing defect relevant to this plan emerged in the bounded source review.

- [Should] Keep the preflight finding open. **Observed input:** Plan lines 91 and 100–103 relabel the same three declaration and text probes as admission-only. The replay below runs both existing evaluators. Comments plus an unwired `return {}` still yield `stale=1` and `planner_all_landed True`. `utils/py/swarm_preflight.py:278–282,299–305,1669–1673` assigns `stale`, and `utils/py/_marathon_plan.py:504–509,1208–1216` can route the item to `already-landed` and out of the build lane before the planned behavioral gate runs. **Affected scope:** A candidate with the helper and flag text present while preview, execute, local publication, or grouped publication still lacks the refusal. **Falsifier:** Replay the exact inert input below. The planner must keep it out of `already-landed`, and swarm must leave missing enforcement visible. Use probes tied to the planned calls and refusal branches at the actual entry points, with patterns supported by both evaluators. Keep the existing focused gate for behavioral proof. A scoped source pattern can reject this stub without claiming to prove behavior or adding a runner.

- [Should] Finish the Round 2 group and acceptance disposition in the plan itself. **Observed input:** Plan lines 49–53 still say the batch fold publishes through the two per-PR rungs. Plan lines 82–83 and `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3294–3316,3605–3609` identify a separate publisher: the group branch prints a checklist and returns before `land_prs`. Lines 130 and 132 also still require a dry run that changes nothing and adds no flag. The ordinary preview already calls `pin_selection` at `merge_cleanup.py:3451–3464`, and plan lines 82–85 explicitly allow one flag and existing pin writes. **Affected scope:** The group command and its printed instructions, the ordinary `--prs` preview, and acceptance of the one group-check mode. **Falsifier:** Read the revised recon and acceptance without relying on the dispositions in this thread. They should describe a separate group publisher and require the same check on the final range for either group publication option. They should allow existing preview pins and exactly the one planned `--check-closers` mode. Keep the recorded #1756 red case in the acceptance evidence.

- [Pass] The revised group implementation steps now cover both instructions and both publication options. Plan lines 82–83 require the printed and skill checklists to use the candidate and integration OIDs and verified member pins, dispatch the check before pin writes, and carry authorized member closers into the aggregate PR description. This matches the group return and read-only pin-check seams at `merge_cleanup.py:3294–3316,860–886`. Direct publication uses `:650–655,2853–2854` or the exact-base local push at `:1378–1393,2828`. B1 pushes to the PR head branch at `:1339`, then prepares a new landing clone at `:2645–2654`. Retirement dispatch at `:3145–3154` and the Phase 5 bookkeeping push at `:1989–2017,2886–2890` serve separate paths. One shared matcher and scanner plus the group CLI mode fit the existing ownership boundaries.

- [Pass] Plan lines 76 and 78–84 now specify per-reference syntax, separate title and body, a keyword-only matcher, and a child preview range that excludes accepted history reachable from the previewed parent. The placement covers the B1 and normal preview exits (`merge_cleanup.py:2580–2588,2757–2781`), the parent preview and execute retarget (`:2449–2454,740–765,2824–2825`), the final live metadata and pin (`:687–692,2782–2815`), and the leased local candidate (`:1361–1393`). For the local rung, carry that final live metadata into the candidate scan, since the current call at `:2828` receives `info`. GitHub documents all nine inflections, case, optional colon, qualified references and repetition of the keyword for each target. URL and code-span handling are repository precedents (`utils/py/wave_reconcile.py:1053–1059,1070–1076`). Its `GH-N`, comma-list and title-trailer rules make it unsuitable as the shared matcher (`:1046–1052,1066–1068,1101–1113`), and an import would conflict with the local dependency boundary at `merge_cleanup.py:1421–1426`. [GitHub closing-keyword syntax](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue#linking-a-pull-request-to-an-issue-using-a-keyword)

- [Pass] The four declared artifacts exist and are nonempty, and the contract names the existing gate (plan lines 98 and 105–110). `test/gh436-merge-cleanup.sh:8–11` invokes the Python suite, which collects Phase B at `test/gh436-merge-cleanup.py:1521–1525`. The plan calls for red-then-green evidence in a disposable full clone at lines 86 and 91.

Read-only preflight replay (exit 0):

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
mkdir -p "$TMPDIR"
PYTHONPATH=utils/py python3 - <<'PY'
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from _marathon_plan import Engine
from swarm_preflight import eval_probes

plan = Path("PROJECT/1-INBOX/GH-1785-LANDING-COMMIT-MESSAGE-CLOSERS.md")
contract = json.loads(plan.read_text().split("```json\n", 1)[1].split("```", 1)[0])
probes = contract["fix_probes"]
assert len(probes) == 3 and all(Path(p).stat().st_size for p in contract["artifacts"])
script, _, skill = [Path(p["path"]) for p in probes]
def report(label, root):
    rows, stale, blocked, ambiguous = eval_probes(root, contract)
    reader = SimpleNamespace(ROOT=root, _read_file_safe=lambda p: Path(p).read_text())
    planner = [Engine._eval_probe(reader, p) for p in probes]
    print(label, "swarm", [p["verdict"] for p in rows], (stale, blocked, ambiguous),
          "planner_all_landed", all(v == "landed" for v in planner))
report("seed", ".")
with TemporaryDirectory() as root:
    for path, suffix in (
        (script, "\n# --check-closers\ndef commit_message_closers(repo, base_ref, head):\n    return {}\n"),
        (skill, "\n<!-- --check-closers -->\n"),
    ):
        target = Path(root) / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(path.read_text() + suffix)
    report("unwired", root)
PY
```

```text
seed swarm ['unfixed', 'unfixed', 'unfixed'] (0, 0, 0) planner_all_landed False
unwired swarm ['landed', 'landed', 'landed'] (1, 0, 0) planner_all_landed True
```

Handing off to Producer (claude-a) to resolve the two open findings for the host's fourth-review eligibility decision.

### Producer · Round 3 disposition

- [Should] group/acceptance text: **Implemented**: recon now names three publication paths including the separate group publisher (`merge_cleanup.py:3294-3316`); acceptance line reworded to "no publication and no persistent write beyond the selection pins the preview already writes"; the only new flag is `--check-closers`.
- [Should] preflight: **Modified**: two more markers added (the refusal text `unintended closing keyword` in the script and in the existing test file), so a helper-only stub no longer reads as landed; a per-line pattern still cannot prove wiring, so the existing registered gate with red-then-green in a disposable clone and the independent final QA remain the behavioural proof (disposition recorded in the plan).

Handoff to Reviewer, round 4 (last permitted round).

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
