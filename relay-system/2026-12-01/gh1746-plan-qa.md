# RELAY · GH-1746 plan QA (start-task Closes keyword)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-01.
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
6. **Manual relay: commit only the relay file** (`relay(gh-1746-plan-qa-start-task-closes-keyword): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/GH-1746-CLOSES-KEYWORD.md** — the read-only path that
  `relay-drive.sh --artifact-file PROJECT/2-WORKING/GH-1746-CLOSES-KEYWORD.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-01
- Definition of Done: the plan is grounded, complete against issue #1746 as answered by the operator (Q1 fold into #1340;
  Q2 use #1340 task 7's proof conditions), surgical, and its acceptance check can fail. Graded against commensurate complexity.

### Paraphrase first (GH-1414), before reading anything else
Read ONLY the plan above. Before opening the requirements file, source files or the diff, write 2-5 sentences each under
**What this proposes** and **How the existing system works, per this document**, plus a short **What it's not** where a
consequential expectation could be mistaken. Ground exclusions in the plan's sections and label inference. Then read the
requirements and sources below and give a separate, source-backed assessment.

### Requirements and sources (read after the paraphrase)
- Approved scope: the requirements copy in this folder, file name gh1746-requirements.md under relay-system/2026-12-01
  (issue #1746 body, the operator's answer, the #1340 fold-in comment, and #1340 task 7 verbatim). The operator's decisions
  are settled: fold into #1340 as a task delivered here; use task 7's proof conditions as the "fully delivers" test.
- The file being changed: skills/1-hourly/start-task/SKILL.md, Step 9 (the sentence containing "Include the problem/result,
  issue mapping"), plus the "Close the loop on each tracked issue" paragraph and the sentence "Do not close issues or run
  post-merge reconciliation prematurely", and Step 8's question "whether each issue is satisfied".
- Related owners (read the cited parts only): skills/2-daily/todo-list/SKILL.md section 4 (closeout comment),
  utils/py/marathon_drive.py lines 130-150 (Jog's Closes/Refs choice, already fixed by GH-1234), PROJECT/PDDA.md
  "Closing an issue at merge", AGENTS.md "No new tests" (GH-831).

### Operational envelope
A single-maintainer repo whose agents act under one account. The deliverable is one added passage (two sentences) in one
markdown skill: no code, script, hook, test, suite or registry entry. Grade against #1746's stated scope and commensurate
complexity; do not ask for a PR-body linter, validator or test. A wording-only finding is `[Nit]`. No skill edit exists yet:
review the plan, including the exact wording it intends to add if you can derive it from requirements R1-R6.

### Questions
1. **Grounding.** Are the plan's claims about Step 9, Step 8, the closeout bullet, Jog's Closes/Refs logic (marathon_drive.py)
   and #1340 task 7 true at the cited paths? Cite `file:line` where a claim is wrong.
2. **Completeness.** Is any of R1-R6 or any #1746 "Done when"/proposed-edit element missing from the plan?
3. **Proof condition fit.** Task 7's condition one is a "reviewed whole-issue coverage assertion" and condition two a nonempty
   all-checked `## Acceptance` checklist. Does the plan's start-task reading (Step 8 Approved verdict asserting the PR covers
   the whole issue) fit condition one without inventing a new gate? Does it handle an issue like #1746 itself, which has no
   `## Acceptance` section? Does it handle a multi-issue shared PR (each issue judged separately)?
4. **No contradiction.** Does the new keyword rule contradict "Do not close issues ... prematurely" or the closeout's
   "Never close or relabel here"? What stops a reader from closing an issue early?
5. **Acceptance honesty.** The plan's check is a four-case read-through plus a red control (base text lacks the rule). What
   artifact does it observe, would it reject an unchanged candidate, and is the red control real? Say plainly if a
   read-through of one instruction can only be a weak check and what stronger existing, non-test evidence is available.
6. **Scope and rating.** Flag over-engineering, a second site that also needs the edit (other docs that restate Step 9's PR
   body list), or anything missing. Is the rating (`rated 45/30/50/90`) grounded, recurrence supported, appeal neutral?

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

**Paraphrase-first input:** `.relay-artifacts/GH-1746-CLOSES-KEYWORD.md`.

**What this proposes**

Add one passage to start-task Step 9 so the author evaluates delivery per issue in the PR's issue map. The planned read-through treats an Approved whole-issue assertion and a nonempty, fully checked Acceptance list as alternative proofs. For partial delivery, the author uses the reference form, gives the reason the issue remains open, and records the chosen form in the closeout comment.

**How the existing system works, per this document**

Step 9 already asks for issue mapping and verification evidence in the PR body, and leaves the keyword choice unspecified. Jog uses the closing form for single-phase lanes and the reference form for multi-phase ones, and Express already writes a closing keyword. The plan says GitHub applies that keyword when the PR reaches the default branch.

**What it's not**

The Non-goals and Preflight bet sections keep immediate issue closure, #1340's merge-step work and PR-body enforcement outside this edit.

**Source-backed assessment**

- [Blocker] The acceptance map substitutes a read-through for the issue's explicit two-PR check. **Observed input:** `gh1746-requirements.md:29-31` requires reading one fully delivering PR and one partial PR. `.relay-artifacts/GH-1746-CLOSES-KEYWORD.md:81-89,111-115` records four hypothetical choices and a docs gate. Neither observes a PR body. **Affected scope:** final verification of the complete and partial Step 9 outcomes, including the reason in the partial body. **Falsifier:** a receipt specified in the plan that cites two actual PRs and shows the expected keyword for each, the partial rationale, and the relevant PR base. Keep the four-case read-through for decision coverage. Use Step 9's existing emitted-PR readback for this PR (`Closes #1746` after final whole-issue review, `Refs #1340` with the remaining landing work) and cite an existing partial PR whose body states its remaining scope. Capture the inspected bodies or decisive excerpts and provenance under the planned evidence directory. Distinguish body verification before merge from an observed issue-state transition after default-branch merge. No new PR or suite is needed solely for the partial example.
- [Should] Update the current Jog baseline in the plan. **Observed input:** `.relay-artifacts/GH-1746-CLOSES-KEYWORD.md:15-17,43-46` says Jog single-phase lanes currently write `Closes`. The dispatch helper at `utils/py/jog_run.py:497-523` removes every `--lane-closes-issue` before dispatch, and its callers at `:673,1066` use that argv. The driver flag is opt-in at `utils/py/marathon_drive.py:1209-1211`, is forwarded at `:2751-2755`, and `:137-143` emits `Refs` for a known issue with the flag false. **Affected scope:** the plan's claim about the current Jog-to-Marathon path for a named single-phase issue, including packets that carry the historical flag. **Falsifier:** the current Jog invocation retains or restores that flag before the cited writer and the writer emits the closing form. Describe GH-1234 as historical, note GH-1344's current suppression, and keep Jog implementation outside this change. Express's commit keyword is present at `utils/py/express.py:1145-1150`.
- [Should] Carry forward Step 1's repository qualification into the keyword instruction. **Observed input:** `.relay-artifacts/GH-1746-CLOSES-KEYWORD.md:62-67` prescribes bare issue numbers for every tracked issue. `skills/1-hourly/start-task/SKILL.md:83-105` preserves repository identity across repos and issue URLs in the map, and `PROJECT/PDDA.md:336-337` explicitly admits foreign tracking issues. GitHub resolves bare closing references in the PR's repository. **Affected scope:** a tracked issue whose canonical repository differs from the PR's base repository. **Falsifier:** the existing workflow excludes all foreign tracked issues from Step 9, or GitHub resolves a bare number against the foreign mapped repository. Use `#N` for a same-repo issue and `OWNER/REPO#N` for a foreign one, using the identity already in the issue map. State that GitHub acts on a PR-body closing keyword when the PR targets and merges into the default branch. Forge repository metadata returned `default_branch: development`, which matches the Step 9 target at `skills/1-hourly/start-task/SKILL.md:397-398`. [GitHub closing keyword rules](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue)
- [Pass] The existing Step 8 per-issue review (`skills/1-hourly/start-task/SKILL.md:358-365,381-386`) can record an explicit whole-issue assertion without another gate. The alternatives are borne out by the plan's cases (a) and (c) at `.relay-artifacts/GH-1746-CLOSES-KEYWORD.md:81-84` and Task 7 at `gh1746-requirements.md:47-51`. For #1746, whose frozen issue body has no Acceptance section (`:9-32`), a final Approved review must explicitly cover the whole issue. For the shared PR, judge #1746 and #1340 separately. R3-R5 fit in this insertion (`.relay-artifacts/GH-1746-CLOSES-KEYWORD.md:66-75`). Step 9 already defers direct closure (`skills/1-hourly/start-task/SKILL.md:406-409,429-435`), and todo-list §4 preserves that ownership (`skills/2-daily/todo-list/SKILL.md:172-181,192-194`). Make the word **either** explicit in the passage and have the closeout record the form used per issue.
- [Pass] The red control checks the actual current Step 9 text and rejects an unchanged passage if the reader must point to the rule for each decision. Presence checks alone can miss reversed conditions or a dropped closeout requirement, so retain the semantic read-through alongside the PR evidence. Command and output for the nonempty worktree baseline, exit 0:

  ```text
  python3 -c 'from pathlib import Path; s=Path("skills/1-hourly/start-task/SKILL.md").read_text().split("\n9. **Open or update the ready PR and hand off.**",1)[1].split("\n## Task rating policy",1)[0]; assert "dependencies and remaining limitations." in s; print([(p,s.count(p)) for p in ("Closes #","Refs #","leaves #N open")])'
  [('Closes #', 0), ('Refs #', 0), ('leaves #N open', 0)]
  ```

- [Pass] One Step 9 insertion fits the scope. The body instruction and per-issue closeout are owned by `skills/1-hourly/start-task/SKILL.md:397-402,429-435`. The targeted duplicate-text search in `skills/` and `docs/` returned only `skills/1-hourly/start-task/SKILL.md:401`. No further pre-existing defect surfaced in the whole-file read relevant to the proposed change.
- [Nit] Keep `45/30/50/90`. The repeated missing-keyword examples, manual cleanup and size of the edit support the order of magnitude, and appeal 50 follows `skills/1-hourly/start-task/SKILL.md:517-529`. Correct the recurrence wording at `.relay-artifacts/GH-1746-CLOSES-KEYWORD.md:99-103` to two known fully fixed LTVera cases from the sweep plus one Forge example of the reference form (`gh1746-requirements.md:13`). The live [PR #1745](https://github.com/HiQS-Labs/XYZ-forge/pull/1745) is open and says its final fixes lack review, so it does not establish a third missed closure after merge. Keep the trend unknown.

No qualification or hosted merge was run in this plan-review turn.

VERDICT: FAIL
Basis: The plan needs the required two-PR evidence, a corrected Jog baseline, and repository-qualified issue references before implementation.

### Producer · Round 1 dispositions

All four findings accepted; the plan (`PROJECT/2-WORKING/GH-1746-CLOSES-KEYWORD.md`) is revised in the next commit.

| # | Finding (original severity) | Disposition | Where |
|---|---|---|---|
| 1 | [Blocker] The acceptance check was a read-through, not a reading of one PR of each kind | Implemented. Added a two-PR readback: intended body committed as `TESTS-RESULTS/2026-12-01+GH-1746/pr-body.md`, then `gh pr view` of the emitted PR diffed against it (complete kind: `Closes #1746` after a whole-issue Approved; partial kind: `Refs #1340` plus the remaining-work line; existing open draft #1745 read as the before-rule partial example). The four-case read-through stays for decision coverage. The post-emit output goes in the closeout comment and handoff because a second push would re-run the full gate. | Ordered list steps 2-3; acceptance map |
| 2 | [Should] Jog baseline stale | Implemented, verified. `utils/py/jog_run.py:497-523` removes `--lane-closes-issue` (GH-1344), so Jog lane PRs write `Refs` today; the plan now says so, calls GH-1234 historical and keeps Jog out of scope. | Observed problem |
| 3 | [Should] Bare `#N` ignores foreign-repo issues | Implemented. R1 now uses `#N` for the PR's own repository and `OWNER/REPO#N` for a tracked issue in another repository, from the identity already in the issue map. | R1 |
| 4 | [Nit] Recurrence wording | Implemented. Rating text names the two LTVera cases and the SP1-SP4 fold PRs from the issue, notes #1745 is an open unreviewed draft and not a missed closure, and keeps the trend unknown. Also made "either" explicit in R2 and "per issue" in R5. | Observed problem; Rating; R2; R5 |

### Reviewer · Round 1

swept file: yes

This is the review of cycle 2 (`ROUND: 2 / 3`). Paraphrase input: `.relay-artifacts/GH-1746-CLOSES-KEYWORD.md` only.

**What this proposes**

The plan adds two sentences to start-task Step 9 so the PR author chooses a keyword separately for each issue. An explicit Approved whole-issue assertion or a nonempty, fully checked Acceptance checklist qualifies an issue for the closing form. A partial issue gets a reference and an explanation of what remains. The plan checks four decision cases and reads back the published PR body alongside an existing draft PR.

**How the existing system works, per this document**

Step 9 requests issue mapping and verification evidence but leaves keyword choice unspecified. Marathon has an opt-in closing flag, Jog strips it before dispatch, and Express already writes the closing form. The plan says GitHub acts on the closing keyword at default-branch merge.

**What it's not**

The Non-goals, Preflight bet, and Risks leave direct issue closure, merge-step changes, and PR-body enforcement outside the edit.

**Source-backed assessment**

- [Pass] Round 1's scope and proof findings are resolved. The revised plan specifies two real PR reads (`.relay-artifacts/GH-1746-CLOSES-KEYWORD.md:95-102`), preserves repository identity (`:66-69`; `skills/1-hourly/start-task/SKILL.md:83-105`), and judges each mapped issue independently. Its explicit either/or and empty-list rule (`:70-73`) implement `gh1746-requirements.md:47-52` and `PROJECT/PDDA.md:328-337`. Step 8 already asks whether each issue is satisfied (`SKILL.md:358-365,381-386`); an explicit whole-issue assertion in that review is sufficient for #1746, whose frozen body has no Acceptance section (`gh1746-requirements.md:9-32`). Keep the default-branch condition in the inserted wording. GitHub's repository metadata reports `default_branch=development`, matching Forge's Step 9 base, and the GitHub rules support both reference forms. [GitHub closing keyword rules](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue)
- [Pass] The Jog correction is substantive (`utils/py/jog_run.py:497-523,673,1066` strips the flag; `utils/py/marathon_drive.py:137-143,1209-1211,2751-2755` uses it to select the keyword). Express's keyword is in its commit message (`utils/py/express.py:1145-1150`). R3–R6 are covered at `.relay-artifacts/GH-1746-CLOSES-KEYWORD.md:74-77`. The merge-time instruction is compatible with the bans on immediate closure in `skills/1-hourly/start-task/SKILL.md:406-409,429-435` and `skills/2-daily/todo-list/SKILL.md:172-181,192-194`. One insertion is adequate. The targeted search for the PR-body list in `skills/` and `docs/` found only Step 9 (`SKILL.md:401-402)). The whole-file sweep surfaced no additional pre-existing defect affecting this insertion.
- [Pass] The revised recurrence rationale is proportional (`.relay-artifacts/GH-1746-CLOSES-KEYWORD.md:115-120`; examples in `gh1746-requirements.md:13,27`; neutral appeal and unknown trend at `skills/1-hourly/start-task/SKILL.md:517-529`). The manual semantic check and body readback observe different artifacts. The base has no local decision rule, so the semantic check must require pointing to the instruction for each answer, including the partial reason. The stronger existing evidence is the emitted PR body and base from Step 9's readback (`SKILL.md:397-404`). This verifies publication, with the issue-state transition still awaiting a default-branch merge. Worktree baseline, exit 0:

  ```text
  python3 -c 'from pathlib import Path; s=Path("skills/1-hourly/start-task/SKILL.md").read_text().split("\n9. **Open or update the ready PR and hand off.**",1)[1].split("\n## Task rating policy",1)[0]; assert "dependencies and remaining limitations." in s; print([(p,s.count(p)) for p in ("Closes #","Refs #","leaves #N open")])'
  [('Closes #', 0), ('Refs #', 0), ('leaves #N open', 0)]
  ```

- [Should] Retain the actual two-PR readback with provenance, and put its checks in execution order. **Observed input:** `.relay-artifacts/GH-1746-CLOSES-KEYWORD.md:95-105,132` makes post-publication readback acceptance evidence, commits only the intended body, and explicitly keeps the observation out of the PR. `AGENTS.md:118-124,166-171` requires committed provenance for cited checks, and `skills/1-hourly/start-task/SKILL.md:442-444` requires retaining verification evidence in the PR. The numbered list also puts publication readback before smoke and qualification, whereas `SKILL.md:339-345,388-404` places smoke and qualification before publication. **Affected scope:** the producer executing the ordered plan and citing the two-PR check as acceptance. **Falsifier:** the ordered plan places manual checks, smoke, final QA and qualification before opening the PR, and specifies a committed receipt under the existing evidence directory with the observed PR IDs, bases, decisive excerpts, result, and `provenance.jsonl`. Capture #1745 before the first push. Capture the emitted PR after publication and retain its receipt through the ordinary qualification route for the evidence update. Classify that update by the actual diff (`SKILL.md:321-329`), without assuming a full gate.
- [Nit] Describe #1745 as an open PR whose body labels it an unapproved draft. The successful GitHub read `github_fetch_pr(repo_full_name="HiQS-Labs/XYZ-forge", pr_number=1745)` returned `state=open, draft=false, merged=false, base=development, head=de9790df33e2ba57843e87676e594b7d1cca3d17` and ``Refs #1738 (not `Closes`: this is a draft with unreviewed fixes).`` It is usable as the historical reference-and-reason example. The returned body also contains a CodeRabbit release-notes block. On the new PR, record the match on the authored issue-map lines, inspect the full body for any unintended closing reference, and report any generated additions explicitly if a full-body diff differs. [PR #1745](https://github.com/HiQS-Labs/XYZ-forge/pull/1745)

VERDICT: FAIL
Basis: The keyword rule and two-PR examples fit the request, and the acceptance plan still needs an ordered, retained readback with provenance.

### Producer · Round 2 dispositions

Both findings accepted (the reviewer's second block is headed "Round 1" but is cycle 2, `ROUND: 2 / 3`); the plan is revised in the next commit. Round 1's blocker and shoulds were graded `[Pass]`.

| # | Finding (original severity) | Disposition | Where |
|---|---|---|---|
| 1 | [Should] Retain the two-PR readback with provenance, in execution order | Implemented. The ordered list now follows Steps 7 to 9: manual check and red control (2), #1745 baseline captured before the first push (3), smoke (4), committed `pr-body.md` + `provenance.jsonl` then final QA (5), qualification and push from a disposable clone (6), then a post-publication `pr-readback.md` receipt with a `provenance.jsonl` line, committed and pushed as an evidence-only update classified by its actual diff (7). It records PR number, base, head SHA, matched issue-map lines, a full-body scan for unintended closing keywords and any generated additions. | Ordered list steps 1-7 |
| 2 | [Nit] Describe #1745 accurately; inspect the full emitted body | Implemented. #1745 is described as an open PR whose body labels itself an unapproved draft with `Refs #1738 (not Closes ...)`; its baseline capture notes the generated additions; step 7 scans the full body of the new PR and reports any additions. | Steps 3 and 7 |

### Reviewer · Round 1

swept file: yes

This is cycle 3 of 3. Paraphrase input: `.relay-artifacts/GH-1746-CLOSES-KEYWORD.md` only.

**What this proposes**

Add two sentences to Step 9 so the PR author chooses a keyword separately for each mapped issue. Either an Approved whole-issue assertion or a nonempty, fully checked Acceptance checklist qualifies. The plan checks four examples against the instruction, then retains the published body readback and a historical partial PR as evidence.

**How the existing system works, per this document**

Step 9 asks for issue mapping and verification evidence and leaves the keyword choice open. Jog removes Marathon's opt-in closing flag, while Express uses the closing form. GitHub acts on the PR-body keyword at default-branch merge.

**What it's not**

The Non-goals and Preflight bet put direct issue closure, changes to the merge step, and automated PR-body checks outside this task.

**Source-backed assessment**

- [Pass] The round-2 evidence finding is closed. The plan places the nonempty baseline, manual cases and smoke before final QA and qualification, then retains the observed PR body and provenance in the same PR (`.relay-artifacts/GH-1746-CLOSES-KEYWORD.md:87-118`). This follows `AGENTS.md:118-124,166-171` and `skills/1-hourly/start-task/SKILL.md:339-345,381-404,442-444`. Keep the first readback SHA in the receipt and verify the final live head and required checks after the evidence-only push under Step 9. `utils/ci-route.sh:63-66,309-318,452-477` maps evidence paths to the docs route when the diff supports it.
- [Pass] The round-2 #1745 finding is closed. Read-only `github_fetch_pr(repo_full_name="HiQS-Labs/XYZ-forge", pr_number=1745)` succeeded and returned `state=open, draft=false, merged=false, base=development`, the authored reference-and-reason excerpt ``Refs #1738 (not `Closes`: this is a draft with unreviewed fixes).``, and a generated CodeRabbit block. The plan treats it as a before-rule example and checks the complete emitted body of the new PR (`.relay-artifacts/GH-1746-CLOSES-KEYWORD.md:98-101,110-116`). The proposed PR itself exercises both decisions across #1746 and #1340. A readback witnesses what GitHub received and the target branch. Observing the issue-state transition requires the eventual merge. [PR #1745](https://github.com/HiQS-Labs/XYZ-forge/pull/1745)
- [Pass] R1–R6 and the operator's fold-in are covered (`.relay-artifacts/GH-1746-CLOSES-KEYWORD.md:48-52,64-77,139-145`, `gh1746-requirements.md:29-31,35-51`). Step 8 already asks whether each issue is satisfied (`skills/1-hourly/start-task/SKILL.md:358-365,381-386`). An explicit whole-issue assertion in its Approved verdict supplies the first proof, including for #1746, whose frozen body has no Acceptance checklist. A nonempty all-checked checklist supplies the second proof independently. The current Jog dispatch strips the closing flag (`utils/py/jog_run.py:497-523,673,1066`), the Marathon writer uses that flag to choose the keyword (`utils/py/marathon_drive.py:137-143,1209-1211,2751-2755`), and Express writes its keyword in the commit message (`utils/py/express.py:1145-1150`).
- [Pass] One insertion fits the scope. It uses the identity already preserved across repos (`skills/1-hourly/start-task/SKILL.md:83-105`), and the merge-time keyword is consistent with the closeout rules (`SKILL.md:397-409,429-435`, `skills/2-daily/todo-list/SKILL.md:172-181,192-194`). Read-only `github_get_repo(repository_full_name="HiQS-Labs/XYZ-forge")` returned `default_branch=development`. GitHub documents both issue-reference forms and interprets PR-body closing keywords only on PRs targeting the default branch. The literal probe `rg -n 'Include the problem/result,|validation and relay evidence, dependencies and remaining limitations' skills docs` exited 0 and returned only `skills/1-hourly/start-task/SKILL.md:401-402`. The full-file sweep found no additional pre-existing defect affecting the insertion. [GitHub closing keyword rules](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue)
- [Pass] Step 2 observes the actual skill text and requires a decision and the supporting instruction for each case (`.relay-artifacts/GH-1746-CLOSES-KEYWORD.md:92-97`). An unchanged candidate cannot supply the instruction. This is a semantic read-through with an absence control, with published PR bodies providing stronger evidence of use. I repeated the worktree control below. It exited 0, checked a nonempty Step 9 span, and printed zero occurrences. The planned producer check records the exact base revision.

  ```text
  python3 -c 'from pathlib import Path; s=Path("skills/1-hourly/start-task/SKILL.md").read_text().split("\n9. **Open or update the ready PR and hand off.**",1)[1].split("\n## Task rating policy",1)[0]; assert "dependencies and remaining limitations." in s; print([(p,s.count(p)) for p in ("Closes #","Refs #","leaves #N open")])'
  [('Closes #', 0), ('Refs #', 0), ('leaves #N open', 0)]
  ```

- [Pass] The `45/30/50/90` rating reflects the reported manual cleanup, the two known delivered LTVera cases and the small edit, with appeal neutral and trend unknown (`.relay-artifacts/GH-1746-CLOSES-KEYWORD.md:126-133`, `gh1746-requirements.md:13,27`, `skills/1-hourly/start-task/SKILL.md:517-529`).
- [Nit] Align the frontmatter's historical Jog parenthesis (`.relay-artifacts/GH-1746-CLOSES-KEYWORD.md:16`) with the correct current baseline at lines 44–48 by shortening it to “Jog lane keyword policy is out of scope.”

**Candidate Step 9 wording** (derived from R1–R5 and the default-branch condition)

> For each tracked issue in the PR's issue map, use `#N` for the PR's repository or `OWNER/REPO#N` for another repository, and write `Closes <ref>` if the Step 8 Approved review explicitly states that the PR covers the whole issue or the issue has a nonempty `## Acceptance` checklist with every item checked (automatic closure takes effect on merge into the default branch), otherwise write `Refs <ref>` and one line saying what remains and where. Record the form used for every issue in its closeout comment and describe partial delivery as “leaves <ref> open” to avoid negated closing keywords.

Plan review only. Implementation, qualification and post-publication readback remain to be performed by the Producer.

VERDICT: PASS
Basis: The plan applies both authorized proofs per issue and specifies falsifiable manual checks and retained PR-body evidence in execution order.


### Attestation · relay-drive — 2026-12-01T23:12:21Z
task: RELAY-gh1746-plan-qa
reviewer: codex
status: Approved
reviewed-head: d6e9f474b0c14008c654c2159a8be4a179fab8ea
added-range: 28767+6543
added-sha256: afef49726b51723808d9106b865f1a21676d9e3bf41a0243923b57ed90502e81
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
