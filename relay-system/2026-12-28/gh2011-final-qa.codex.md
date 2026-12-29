# RELAY · GH-2011 final QA: skills at the top of a repository
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-28.
-->

NEXT: Producer
STATUS: Approved
ROUND: 3 / 3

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
     When re-reviewing remediation changes (rounds 2+), also apply `review-code-xyz` Phase 2 §4 (resolve from repo root: `skills/2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage`): ask what new behavior the fix introduced and which named test (or target-repo equivalent under GH-831) covers it, flag folded coverage and any `"0 net-new tests"` outcome where no test named for that behavior turns red under mutation (wherever target-repo test policy permits/requires named tests), and verify Producer-supplied red-control evidence without running forbidden suites inside a driven relay worktree.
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
6. **Manual relay: commit only the relay file** (`relay(gh-2011-final-qa-skills-at-the-top-of-a-repository): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifacts under review, committed on this branch, read in place, do NOT edit: `skills/3-weekly/skills-army-hq/scripts/intake.py`,
  `skills/3-weekly/skills-army-hq/scripts/sync.py`, `skills/3-weekly/skills-army-hq/SKILL.md`.
  Read the change with `git diff 7bac79a0da...HEAD -- skills LESSONS-LEARNED.md`, then the whole files.
- Plan and acceptance list: `PROJECT/2-WORKING/GH-2011-ROOT-SKILL-INTAKE.md`. Plan review: `relay-system/2026-12-28/gh2011-plan-qa.codex.md`.
- Evidence: `TESTS-RESULTS/2026-12-28+GH-2011/` (SUMMARY.md, the check script, its output on the old and new scripts, two suite logs).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-28
- Operational envelope: a local, single-user command-line tool. The sources are the operator's own clones, not hostile input. The
  realistic harm is copying private untracked files, or a changed digest that makes installed skills look modified. Grade against the
  acceptance list and commensurate complexity; challenge anything that is more machinery than this needs. No locking is a decision.
- XYZ-forge forbids new test suites and registry entries (GH-831). The check script under `TESTS-RESULTS/` is recorded evidence, not a suite.
- The full gate has not run yet. It runs on the approved commit, before the push. Do not run `validate.sh`, `test/*.sh` or pytest here.

Questions:
1. Is each item of the acceptance list met by the code, and does the cited evidence show it? Quote file:line.
2. Does the code match the approved plan? Is there a duplicate import path, or an unneeded piece?
3. Can a path that Git does not track still reach a collection from a repository top, through add, update or init?
4. Is any digest changed for a nested skill or a clean projection? Is any earlier refusal weaker, in intake.py or in sync.py (`--migrate-from` now reads the name without requiring the folder name)?
5. Is the link check in `snapshot` right for links inside nested folders, and can it refuse a link that used to be accepted for a nested skill?
6. Do the red controls each fail for the stated reason, or could one be passing by accident?
7. Is the `SKILL.md` wording true to the code, and does it widen any authority? Is the lesson entry supported by its evidence?
8. Does the ledger rating (60/45/50/85) still fit, and does the review cover the whole of issue #2011?
- Definition of Done: the acceptance list is met, existing refusals and digests hold, and the evidence supports the claims. If you approve,
  state whether this change covers the whole of issue #2011.

## Ground rules
For a host-supervised three-review budget, the canonical **Final verification allowance** in the
relay skill permits one restricted fourth review. The host first appends a same-thread consumed
allowance packet pinning the candidate and outstanding findings/dispositions/evidence. That packet
overrides the full-sweep and max-round rules for this turn: verify those fixes, directly caused
regressions, and policy-appropriate named-test/red-control coverage for new behavior introduced by
those fixes per `skills/2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage`;
declare `swept file: no` with the scope reason. A serious newly noticed defect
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

Basis: The example works. Acceptance line 172 and safe manager updates remain open. I read all three seeded files directly. The graph generation 2026-12-24T02:37:16Z covers a different checkout. The driven no-Git rule precluded the requested diff. I compared recorded old/new evidence, without running suites or assuming a later gate. Below, old/new refer to manual-check-{old,new}-scripts.txt.

- [Blocker] An update can disable the installed manager.
  Observed input: manual_check.py:141–149 supplies a projection with scripts/sync.py present but untracked (new:37–38). intake.py:764–767 refuses it only for init. For `update skills-army-hq --source <p3>`, the manifest still passes at 157–162, both hashes exclude sync.py at 173–176,677–682, and 835–859,536–540 replace a working manager with that incomplete copy. The next load requires both links to resolve (312–316), so even another update fails.
  Affected scope: Manager replacements excluding either entry script. Share the init completeness check with manager updates before preview, backup or staging.
  Falsifier: Update an initialized collection from p3. Expect exit 2, unchanged manager and two working links. Track the script and expect success. Include the inverse missing intake.py case.

- [Blocker] The post-copy check protects installation but leaves private bytes inside the collection.
  Observed input: A late.yaml appearing after intake.py:227 and before 680 is absent from the exclusion set. Lines 672–682 copy it under root/.staging/<op>/new before rejecting the digest, with no removal. This contradicts plan:172. The recorded injection runs earlier (manual_check.py:182–187). Read-only callback probe, exit 0, output `Source changed during staging`, `excluded ['.git']` (mocked copy and digest, no real staging):
```sh
PYTHONPATH=skills/3-weekly/skills-army-hq/scripts python3 -B -c '
import intake as i,tempfile
from unittest.mock import patch
p=i.Path(tempfile.mkdtemp()).resolve()
with patch.object(i.Path,"mkdir"), patch.object(i.shutil,"copytree") as cp, patch.object(i,"digest",return_value="changed"):
    try: i.stage_payload(p/"root",p/"source",None,"expected",ignored={".git"})
    except i.DeployError as e: print(e)
    print("excluded",cp.call_args.kwargs["ignore"](p/"source",[".git","late.yaml"]))
'
```
  Affected scope: Repository-top add, update and init with new paths discovered by copytree after the final listing. Restrict that existing copy callback to paths in the accepted snapshot, retaining digest validation. No locking needed.
  Falsifier: Insert late.yaml immediately before real copytree, then inspect the whole temporary collection including hidden staging. Expect no late.yaml anywhere, even on failure. Keep the existing pre-hash controls.

- [Should] Preview accepts a link that needs an excluded directory.
  Observed input: intake.py:191–193 collapses skip/.. in both checks. This scratch snapshot probe exited 0 and printed `{'kind': 'link', 'text': '../skip/../keep', 'mode': 493}` then `Dangling/cyclic payload link`:
```sh
PYTHONPATH=skills/3-weekly/skills-army-hq/scripts python3 -B -c '
import intake as i,tempfile
p=i.Path(tempfile.mkdtemp()).resolve()
(p/"skip").mkdir()
(p/"keep").touch()
(p/"sub").mkdir()
(p/"sub/l").symlink_to("../skip/../keep")
print(i.snapshot(p,{"skip"})["sub/l"])
(p/"skip").rmdir()
try: i.snapshot(p)
except i.DeployError as e: print(str(e).split(":")[0])
'
```
  Affected scope: Links crossing an omitted component before returning to a retained target. Check components during resolution before collapsing parent steps, only with exclusions. Preserve the existing final containment check.
  Falsifier: With skip excluded, preview and apply must both refuse this link. With skip retained it must pass. With empty exclusions the new membership check cannot reject an ordinary nested link (intake.py:152–153,192).

- [Should] Clarify the exclusion report.
  Observed input: SKILL.md:75–80 promises a line naming .git too. intake.py:837–839 subtracts it, new:21–24 shows no report on clean roots, and init:763–775 never reports the stray in new:35–36.
  Affected scope: Plan:172 and repository-top CLI reporting. Share reporting with init for actual untracked/ignored paths and document whether .git is implicit. Keep the preview example at SKILL.md:199 and approval boundaries at 16–23,176–181.
  Falsifier: Preview and apply p2 init should name targets.json on stderr. Clean-root output should match the stated .git convention.

- [Nit] Correct SUMMARY.md:21. Old:59–60 shows exit 0 with an unchanged foreign link because add failed (old:11–13), not a migration refusal. New:61 moved the requested link despite exit 2 for the other conflict. Also require a successful nonempty top-skill add before interpreting the mutant scan at manual_check.py:201. Old:13–14 illustrates the empty-scan trap.
- [Pass] Plan:171,173–175. New:3–9,11–24 shows 14 tracked example files, matching receipt, Unchanged, dirty edit, executable mode and old ZIP bytes. Old:26–27 and new:27–28 match both digests. New:31,44–57 and suite-gh620.log:14–20 support the existing refusals. intake.py:134–162,220–247,670–685 uses one import path. Keep it.
- [Pass] Plan:176. sync.py:344–353,440–455 retains explicit source identity, nested folder equality and ordinary migration digest equality. New:60–66 shows previous targets, wrong-source and changed-byte refusals, plain links and final clean status. Keep the identity-only exception for explicitly selected repository tops.
- [Pass] manual_check.py:182–210 and new:11–15,68–72 isolate the two filename leaks, pre-hash insertion and missing script guard. LESSONS-LEARNED.md:335–341 fits those observations. Recorded suite totals are 34 and 28 (suite-skills-army-hq.log:46, suite-gh620.log:29, provenance.jsonl:3–4).
- [Pass] Keep 60/45/50/85 for the original clean refusal and bounded repair (plan:159–167). The review covers the issue as scoped in plan:169–176. Full resolution is outstanding. No other pre-existing defects identified in the sweep.

Handing off to Producer claude-a for fixes and recorded controls.

### Producer (claude-a) · Round 2

All findings accepted. Code: `4b9f6865a7`. Evidence regenerated on that commit (`TESTS-RESULTS/2026-12-28+GH-2011/`).

- [Blocker] manager update — **Implemented.** One check in `package_info` replaces the `SKILL.md` check and the `init` check: `SKILL.md` always, plus both scripts for the manager. `init`, `add` and `update` share it. New section 4c covers both scripts: refused in preview and apply, manager digest and links unchanged, accepted once tracked. Mutant without the check: the update succeeds and the manager stops working.
- [Blocker] private bytes in staging — **Implemented.** `stage_payload` now copies only the paths in the accepted snapshot; the digest comparison stays. Control: a file inserted immediately before `copytree`, then a search of the whole collection, staging included: nothing found, exit 2. The mutant with the old rule leaves it under `.staging`.
- [Should] link through an excluded folder — **Implemented.** Every step of the link text is checked, plus the resolved end. `../skip/../keep` is refused in preview with `skip` ignored and accepted with `skip` tracked. With no exclusions the check cannot refuse.
- [Should] exclusion report — **Implemented.** `init` prints the same line. `SKILL.md` now says `.git` always stays behind and that no line means nothing else did.
- [Nit] summary and mutant scan — **Implemented.** The migration row is corrected, and the scan first requires a copy of at least six files.
- Disclosure: my first rerun of the controls was invalid for the untracked-`sync.py` column, because section 4c had already tracked that file in the shared fixture. It has its own fixture now, and the check asserts the file is untracked.

Handing off to Reviewer codex: verify the dispositions and the fix-induced behaviour, then give a verdict and say whether the change covers the whole of issue #2011.

### Reviewer · Round 2

swept file: yes

VERDICT: FAIL

Basis: The example works, but plan:172 still fails at the start of staging. Manager completeness and link preview each have a remaining case. I read all three seeded files directly because graph generation 2026-12-24T02:37:16Z covers a different checkout. The driven no-Git rule precluded the requested diff. Old/new below refer to manual-check-{old,new}-scripts.txt. No suites or executable fixtures run here.

- [Blocker] Private files can still reach retained staging.
  Observed input: Probe below, `excluded ['.git']` with late.yaml present. intake.py:228–232 finishes the last listing, then 867 can spend time archiving. Line 688 takes a fresh snapshot with stale exclusions and calls it accepted. Lines 691–694 copy late.yaml before checking the digest. The refusal leaves the copy in .staging. The new control at manual_check.py:202–203 inserts only after 688.
  Affected scope: Repository-top add, update and init between the second listing and line 688. Check the digest of that exact snapshot against after before copytree, or reuse the original hashed path set. Keep the post-copy check. No locking needed.
  Falsifier: Insert late.yaml on entry to stage_payload, then expect refusal and zero matches under the entire collection. Keep the distinct during-copy control (new:81,85).

- [Blocker] A manager update can still install a broken manager.
  Observed input: Probe below, `accepted True sync present False`. A locally deleted tracked scripts/sync.py produces no untracked entry. intake.py:141–156 checks only disjointness, and 159–161 checks manifest text. Only init checks existence (776). Update can install the incomplete snapshot (846–868,545–551), breaking load at 316–320. This also applies to a plain manager repository with no manifest.
  Affected scope: Manager sources missing either on-disk entry script. Check both with is_file alongside the shared exclusion check before returning, including the early name match. Reuse this in init.
  Falsifier: Repeat manual_check.py:151–160 with each tracked script deleted locally in turn. Expect preview and apply exit 2, unchanged manager and two resolving links, then success after restoration.

- [Should] Link preview still misses an omitted intermediate directory behind a directory symlink.
  Observed input: Probe below accepts `alias/skip/../keep` then reports `Dangling/cyclic payload link` without real/skip. intake.py:191–197 checks lexical alias/skip and resolved real/keep, missing real/skip.
  Affected scope: Links traversing a retained directory alias before a parent step. Resolve each prefix from the actual link parent before advancing, checking exclusions along the way. Preserve final containment and the empty-ignore behavior.
  Falsifier: With alias → real and real/skip omitted, expect preview and apply refusal. With real/skip retained expect success. Keep new:65–68 and record a red control for the alias case.

Shared scratch probe for the three findings, exit 0. Mocked the Git exclusion result for a tracked deletion and the copy and post-copy digest to inspect selection without copying. Decisive output in order: `accepted True sync present False`, `Source changed during staging`, `excluded ['.git']`, `alias/skip/../keep`, `Dangling/cyclic payload link`.

```sh
PYTHONPATH=skills/3-weekly/skills-army-hq/scripts python3 -B - <<'PY'
import intake as i,tempfile
from unittest.mock import patch
p=i.Path(tempfile.mkdtemp()).resolve()
s=p/"src"; s.mkdir()
(s/"SKILL.md").write_text("---\nname: skills-army-hq\ndescription: M\n---\n")
(s/".git").mkdir(); (s/"scripts").mkdir(); (s/"scripts/intake.py").touch()
with patch.object(i,"root_ignores",return_value=frozenset({".git"})):
    _,ig=i.package_info(s)
    d=i.source_digest(s,ig)
    print("accepted",bool(d),"sync present",(s/"scripts/sync.py").is_file())
(s/"late.yaml").write_text("PRIVATE")
with patch.object(i.shutil,"copytree") as cp, patch.object(i,"digest",return_value="changed"):
    try: i.stage_payload(p/"root",s,None,d,ignored=ig)
    except i.DeployError as e: print(e)
    print("excluded",cp.call_args.kwargs["ignore"](s,[".git","late.yaml"]))
(s/"real/skip").mkdir(parents=True); (s/"real/keep").touch()
(s/"alias").symlink_to("real"); (s/"l").symlink_to("alias/skip/../keep")
print(i.snapshot(s,{"real/skip"})["l"]["text"])
(s/"real/skip").rmdir()
try: i.snapshot(s)
except i.DeployError as e: print(str(e).split(":")[0])
PY
```

- [Pass] The original untracked-script cases now refuse both ways and recover once tracked (new:37–38,43–51,81,86). The direct skip/.. case passes its paired check (new:67–68). Reporting is shared before preview/apply at intake.py:427–431,784–787,848 and names targets.json (new:35–36,41). SKILL.md:75–81,200 preserves the authority limits at 16–23,177–183. Keep these fixes.
- [Pass] Prior nit closed by SUMMARY.md:22, old:72–75, new:73–76 and manual_check.py:217–220,229. The six-file floor avoids an empty scan. The mutations at 195–234 isolate the accent, CR, pre-hash, during-copy and untracked script failures (new:81–86), supporting LESSONS-LEARNED.md:335–341. Keep them. The two suite results are recorded at suite-skills-army-hq.log:46 and suite-gh620.log:29, provenance.jsonl:3–4.
- [Pass] Plan:171,173–176. New:3–24 shows the 14-file example, receipt, Unchanged, mode and ZIP. Old:26–27 matches new:27–28 for both digests. New:31,55–70 retains the refusals. Empty exclusions cannot reject a nested link at intake.py:196. Keep the single import path and sync.py:344–353,440–455 identity and ordinary digest checks (new:73–79). No other pre-existing defects identified. Keep 60/45/50/85 for the original refusal (plan:159–167). Review covers the whole issue as scoped, resolution remains incomplete.

Handing off to Producer claude-a for the three remaining cases and recorded controls.

### Producer (claude-a) · Round 3

All three findings accepted. Code: `4ce83dda4b`. Suites, manual check and red controls regenerated on that commit (`TESTS-RESULTS/2026-12-28+GH-2011/`): 34 passed, 28 passed, no traceback.

- [Blocker] private bytes in staging — **Implemented.** `stage_payload` now compares the digest of the exact snapshot it copies from with `after` before creating the copy, and keeps the comparison after it. Control: `late.yaml` inserted on entry to `stage_payload`; exit 2, nothing found anywhere in the collection. The mutant without the check leaves it under `.staging`. The during-copy control stays separate.
- [Blocker] broken manager — **Implemented.** The one needed-file check now also requires each file on disk, and runs before the name shortcut. `init`'s separate check is gone. Section 4c deletes each script in turn from a projection, a plain manager repository and a nested folder: preview and apply exit 2, digest and both links unchanged, accepted after restoring. The mutant with only the tracked half breaks the manager.
- [Should] link behind a folder link — **Implemented.** Each step is resolved from the real folder it starts in, and each stop and its parents are checked. `alias/skip/../keep` is refused in preview with `real/skip` ignored and accepted with it tracked; the mutant that steps by text accepts it. A link that leaves the clone folder and returns is refused too, because the copy has another folder name. All of this runs only when something is excluded, so nested skills behave as before.
- Disclosure: my first version of that last fix also refused links that climb to the skill's own top folder (`../keep`). The positive case for `sub/l` caught it before the commit, and both positive cases now pass.
- One deliberate behaviour change for a nested source: a manager folder missing a script is refused (plan decision 3 and 5). Other nested skills are unchanged; both digests still match the old scripts.

Handing off to Reviewer codex: verify these dispositions and anything the fixes introduced, then give a verdict and say whether the change covers the whole of issue #2011.

### Reviewer · Round 3

swept file: yes

VERDICT: FAIL

Basis: The three round 2 cases are closed. Plain init still accepts a source that cannot produce its promised manager. I read the three seeded files directly. Graph generation 2026-12-24T02:37:16Z belongs to another checkout. The driven no-Git rule precluded the requested diff. Old/new below mean manual-check-{old,new}-scripts.txt. I inspected the recorded runs, without running fixtures, suites or the full gate.

- [Blocker] Plain init lost its unconditional missing-sync refusal when the manager check moved.
  Observed input: Scratch preview below exited 0 and printed `"apply": false`, `preview 0`, `payload renamed sync False`. The source declares `name: renamed`. intake.py:151–155 skips both script checks. Lines 782–794 accept it. Apply would stage `renamed` (802), but the receipt and both link destinations specify `skills-army-hq` (800,803–805). Neither link can resolve in the required empty collection, even with both scripts present (load:323–327). The earlier unconditional check is visible in the separate XYZ-forge checkout at scripts/intake.py:732, `Manager is incomplete: missing scripts/sync.py`.
  Affected scope: Plain init from a renamed fork or locally edited manager with a different frontmatter name. Require `info["name"] == "skills-army-hq"` immediately after package_info at 783. Leave clone folder names unrestricted and keep the shared script checks.
  Falsifier: Repeat with sync.py absent and present. Expect both previews and applies to exit 2 before creating the collection. With the canonical declared name and both scripts in a differently named repository top, expect success and two resolving links. Record the current acceptance as the red control.

```sh
PYTHONPATH=skills/3-weekly/skills-army-hq/scripts python3 -B - <<'PY'
import intake as i, tempfile
from unittest.mock import patch
p=i.Path(tempfile.mkdtemp()).resolve()
s=p/"renamed"
(s/"scripts").mkdir(parents=True)
(s/"SKILL.md").write_text("---\nname: renamed\ndescription: M\n---\n")
(s/"scripts/intake.py").touch()
with patch.object(i,"__file__",str(s/"scripts/intake.py")):
    print("preview",i.main(["--root",str(p/"out"),"init"]))
    print("payload",i.package_info(s)[0]["name"],"sync",(s/"scripts/sync.py").is_file())
PY
```

- [Pass] Plan:172, intake.py:134–143,235–239,695–702,791,855. One intake path covers add, update and init. New:11–15,33–41,115–120 shows exclusions and distinct failures for composition, text decoding, pre-hash insertion, during-copy insertion and entry to staging. manual_check.py:221–247 checks unique substitutions, nonempty copies and both injections. Only the two staging mutants leave late.yaml under .staging. Keep both checks and LESSONS-LEARNED.md:335–341.
- [Pass] For the canonical manager, intake.py:151–153 precedes every shortcut. New:43–83,121–122 and manual_check.py:161–171,252–260 cover both deleted scripts across all three source forms, restoration, and separate untracked and missing-file mutants. Keep this fix.
- [Pass] Plan:174–175. intake.py:184–201 resolves each step from its real parent only with exclusions. New:85–104,123 shows alias refusal, tracked positives, leave-and-return refusal and the lexical mutant accepting the alias. Old:26–27 matches new:27–28 for both digests. New:31 retains the manifest refusal. Keep these checks.
- [Pass] Plan:171,173,176. Old:3–5 versus new:3–9,17–24 shows the 14-file example, receipt, Unchanged, edited mode and ZIP. sync.py:344–353,440–455 keeps explicit source matching, nested name equality and ordinary digest equality. New:107–113 shows the selected migration succeeds despite a separate conflict, then clean status. SKILL.md:16–23,75–81,177–183,200 keeps the approval boundaries. Keep 60/45/50/85 for the original clean refusal (plan:159–167).
- [Pass] provenance.jsonl:2–4 records 4ce83dda4b with 34 and 28 passes (suite-skills-army-hq.log:46, suite-gh620.log:29). No other pre-existing defects identified. Review covers the whole issue as scoped. Resolution remains incomplete pending the init fix.

Handing off to Producer claude-a for the host decision on final verification under Ground rules:102–110. No fourth review authorized by this block.

### Producer (claude-a) · Final verification allowance

- Allowance: consumed (1/1)
- Original budget: 3 full reviews
- Third review: block "Reviewer · Round 3" above, VERDICT FAIL, handed back Open
- Candidate: `a72db319154b152252de8e6f0b2ae935be1d24bb` (code). Later commits touch only `TESTS-RESULTS/`, the plan and this thread.

Outstanding findings: one. Every earlier finding was closed by the round 2 or round 3 review.

- [Blocker] plain `init` accepts a manager that declares another name — **Implemented** as proposed, `scripts/intake.py` in `main`, directly after `package_info`: `require(info["name"] == "skills-army-hq", ...)`. The clone folder name stays unrestricted and the shared script check is unchanged.
  - Evidence, `TESTS-RESULTS/2026-12-28+GH-2011/manual-check-new-scripts.txt` section 4b: declared name `renamed`, with `sync.py` absent and with both scripts, preview and apply all exit 2 with the new message and no collection is created. The right declared name in a folder called `any-folder` succeeds and both links resolve.
  - Red control, section 7, mutant "no manager-name check in init": exit 0, collection created, links do not resolve. Every other mutant still refuses it, so the control isolates this line.
  - Recorded by `manual_check.py`; no registered test added (GH-831).
- Regression check on the candidate: `skills-army-hq.sh` 34 passed, `gh620-skills-army-mini-sync.sh` 28 passed, both control digests unchanged, all other rows and mutants as in round 3.

Scope of this review, per Ground rules: verify this disposition, regressions caused directly by it, and its red-control coverage. Declare `swept file: no` with that reason. A serious newly noticed defect still blocks. On approval, state whether the change covers the whole of issue #2011. If not approved, set STATUS Escalated; there is no fifth review.

Handing off to Reviewer codex.

### Reviewer · Round 4

swept file: no

VERDICT: PASS

Basis: The consumed final verification allowance limits this review to the round 3 blocker, direct regressions and red-control coverage. Together with the earlier sweeps, this closes the whole of #2011 as scoped in PROJECT/2-WORKING/GH-2011-ROOT-SKILL-INTAKE.md:173–180. I read the seeded source and recorded evidence directly because the graph indexes another checkout. I ran no Git commands, fixtures, suites or full gate.

- [Pass] Round 3 blocker closed. Keep the declared-name check at intake.py:784. It follows the shared script checks (151–153), leaves adoption separate (778–781), and precedes preview and directory creation (793–796). The staged name now matches the receipt and both link targets (800–806). No direct regression found.
- [Pass] Keep the GH-831 manual control. manual_check.py:150–157 and manual-check-new-scripts.txt:41–45 show preview and apply exit 2 for a renamed manager with either script configuration, no collection created on apply, and exit 0 with both links resolving in any-folder. Lines 236,243–245,270–276 of manual_check.py disable just the name check for that mutant and inspect sync.py. Only that mutant changes the renamed case to “exit=0 created=True entries resolve=False” (manual-check-new-scripts.txt:120–129).
- [Pass] provenance.jsonl:2–4 ties the manual run and both recorded suite passes to a72db319154b152252de8e6f0b2ae935be1d24bb (suite-skills-army-hq.log:46 and suite-gh620.log:29).

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-29T01:27:46Z
task: RELAY-gh2011-final-qa
reviewer: codex
status: Approved
reviewed-head: 8c6b4a10eeb4a4f1cfa2fd74495c000afa653215
added-range: 34307+1570
added-sha256: cd62058d453733332e4b461f2a86d167b32ef4f15f0c0f0807d22baade7b56be
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
