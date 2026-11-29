# RELAY · GH-1714 plan QA: router Not-queued patterns and --save-inputs
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-29.
-->

NEXT: Producer
STATUS: Escalated
ROUND: 1 / 3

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
6. **Manual relay: commit only the relay file** (`relay(gh1714-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Plan review brief, round 1 (GH-1714)

**Goal.** Plan QA for GH-1714 before any code is written. The plan is the issue text, reproduced here because this worktree has no network.

**Operational envelope.** A local developer CLI repository, macOS first. No new suite, gate or Bash script (GH-831, GH-551); verification is a manual receipt with `provenance.jsonl` under `TESTS-RESULTS/`. Machinery must stay commensurate: two small changes to one script and one skill step. The pull request must change no ledger file and nothing may land while Run C (#1695) is live.

**Read, in this order.**

- `skills/1-hourly/kickstart/scripts/build_queue.py`: the module docstring, `load` (line 129), the pattern definitions (lines 86 to 99), `classify_issues` (lines 298 to 337), `render` (line 340) and `main` (lines 385 to 550).
- `skills/1-hourly/kickstart/SKILL.md`: lines 30 to 40, 311 to 316 and 565 to 576.
- `TESTS-RESULTS/2026-11-19+GH-1527/`: `manual-check.md`, `inputs/` and `queue-replay-1.md`, the committed capture and replay of the 2026-11-19 morning.
- `test/gh280-jog-marathon-adapter.sh` around line 171, which copies the router into a fixture.

**Paraphrase first (GH-1414).** Before reading anything else, write 2 to 5 sentences each under **What this proposes** and **How the existing system works, per this document**, plus a short **What it's not**.

**The plan (GH-1714).**

1. *Problem.* Each run day the router parks under "Needs the operator" what it cannot classify. On 2026-11-29 that was 30 issues. By title, nine are records and not work: #1609, #1610 and #1611 ("Flywheel arc daily ledger — 2026-11-26 — Prove admission", "… 2026-11-27 — Prove continuation", "… 2026-11-28 — Prove checkpoint recovery"); #1657 ("Flywheel arc — engineering batch — #1653, #1646, #1656, #1664 before the live runs"), #1658 ("Flywheel arc — Run A — accounting, admission, resume and landing (OL-13/10/15/16/17)"), #1659 ("Flywheel arc — Run B — raw-goal-to-delivery qualification with measured supervision (OL-18/19)"), #1695 ("Flywheel arc — Day 6 — Run C: OL-13 / OL-16 / OL-17 live qualification on XYZ-forge"); #1634 ("Merge sequence 2026-11-26: #1629, #1632, #1628") and #1616 ("High-value automation fix candidates"). `OUT_OF_SCOPE` knows `arc:`, `plan:`, `research:`, `spike:`, `umbrella:`, `radar` and `daily goals`, and none of these. The router can replay from saved inputs but cannot save them; the 2026-11-19 inputs were captured by hand.
2. *Change 1.* A `--save-inputs <folder>` flag. After the live fetch it writes `pr_minder.json`, `pr_meta.json` and `issues.json` in the shapes the three replay flags read, plus `replay.json` with the scalar arguments a replay needs (`as_of`, `since_days`, `owner`, `repo_slug`, the other-session and needs-operator lists, the daily-goals number) and `daily_goals.json` when a daily-goals issue scoped the run. It refuses in offline replay.
3. *Change 2.* Three title shapes are added to `OUT_OF_SCOPE`: `^flywheel arc (?:daily ledger\b|—)`, `^merge sequence \d{4}-\d{2}-\d{2}\b` and `\bfix candidates$`. The order of the closed list does not change.
4. *Change 3.* The two Kickstart commands that print the queue pass `--save-inputs <receipt folder>`, and the router line numbers cited in that file are updated.
5. *Acceptance.* **A1** The committed 2026-11-19 inputs replay with the new router byte-identically to the committed `queue-replay-1.md`. **A2** A live run with `--save-inputs` writes the files, and a replay from that folder reproduces the live queue byte for byte. **A3** The same inputs replayed with the base router and with the new router move the record issues from "Needs the operator" to "Not queued"; the exact count comes from this replay. **A4** Red controls: a title that only mentions a ledger ("jog: sync the daily ledger after landing") stays parked; #1592, parked because it is held after #1580, stays parked; one changed input changes the replayed output. **A5** `test/gh280-jog-marathon-adapter.sh` passes in a disposable clone. **A6** Smoke: the Kickstart command read once from its entry point, without and with `--daily-goals`.
6. *Non-goals.* No change to the order of the closed list, to the fail-closed rules or to the queue's execution order. No model. No ledger change in the pull request.

**Questions.**

1. **The three shapes.** Is each precise enough? Cite a title, from the committed 2026-11-19 inputs or from the list above, that a shape would misfile: a work item moved to "Not queued", or a record left parked. Is `^flywheel arc (?:daily ledger\b|—)` too broad, since any later issue titled "Flywheel arc — <work>" would be filed as not queued? If so, give a narrower shape and the title that proves it narrower.
2. **Order of the closed list.** Buckets E, F, G and H are tested before `OUT_OF_SCOPE`. A record whose title carries a file extension would still land in a bucket. Is leaving the order unchanged right for this change, or is it a defect the plan must fix? Cite a title either way.
3. **`--save-inputs`.** Is the set of saved files complete for a byte-identical replay? Name any input that would make a replay differ from the live run. Is refusing in offline replay the right behavior?
4. **Read-only.** The docstring says the router "writes nothing but `--out`". With the new flag, is anything else written, and is the Kickstart text's read-only claim still true where it matters?
5. **Acceptance.** Does each check observe the outcome rather than the execution? Can each red control fail? Is A3 sound, given that the base router can be run from `git show <base>:…` on the same inputs?
6. **Blast radius.** `gh280` copies the router into a fixture: does the change break anything that suite pins? Do the Kickstart line citations matter to any check?
7. **Scope.** For a change of this size, is anything missing, or anything over-built?

Tag each finding `[Blocker]`, `[Should]`, `[Nit]` or `[Pass]` with a `file:line` citation. A finding that asks for a behaviour change needs `Observed input:`, `Affected scope:` and `Falsifier:` lines. End with `STATUS: Approved` or `STATUS: Changes requested`, and one `CONFIDENCE:` line.

## Setup
- Artifact under review: _<fill in the repo-relative path(s) the turn reviews>_
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-11-29
- Definition of Done: _<fill in the acceptance criteria the Reviewer grades against>_

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Reviewer · Round 1

**What this proposes**

Kickstart would save the inputs it used for a live queue build so the same run can be replayed offline. Three title rules would route recognizable run records and candidate inventories to “Not queued.”

**How the existing system works, per this document**

The router combines PR Minder, GitHub PR metadata and issues, or reads their saved JSON equivalents. It walks first-match classification rules and parks unclassified issues. Daily-goals mode adds scoped selection and gathers closing-target evidence before checking holds.

**What it's not**

The proposal leaves bucket precedence, queue execution and ledger state outside its scope.

**Changes requested.** The capture plan misses data consumed by daily-goals mode, A1 already fails on the seeded router, and all three regexes can suppress actionable titles.

- [Blocker] **A1 uses a stale byte baseline.** Pin the build base and compare its output with the candidate on the same frozen 2026-11-19 inputs and scalar arguments. Keep the historical receipt as historical evidence. Existing Authority wording, Bucket C wording and hold routing already differ. `build_queue.py:50-84,182-201,356-359`, `TESTS-RESULTS/2026-11-19+GH-1527/queue-replay-1.md:3-11,21,31-33`, `relay-system/2026-11-29/gh1714-plan-qa.md:95`.
  - Observed input: With `E=TESTS-RESULTS/2026-11-19+GH-1527` and `O="$TMPDIR/base-1119.md"`, ran `python3 skills/1-hourly/kickstart/scripts/build_queue.py --as-of 2026-11-19 --owner noelsaw1 --repo-slug HiQS-Labs/XYZ-forge --other-session 1400,1418 --needs-operator 1435,1427 --prs-json "$E/inputs/pr_minder.json" --pr-meta-json "$E/inputs/pr_meta.json" --issues-json "$E/inputs/issues.json" --out "$O"` → exit 0, nonempty output. `diff -u "$E/queue-replay-1.md" "$O"` → exit 1, including “Merge PRs authored by noelsaw1 when ALL hold” replacing “when,” and #1481/#1482 moving from H to “held (after #1467/#1471).”
  - Affected scope: A1’s comparison for the historical input set and unchanged pre-existing routing.
  - Falsifier: A verified replay of the pinned build base on those exact arguments with `cmp` exit 0 against the historical receipt would justify the original A1.

- [Blocker] **Capture the complete daily-goals evidence.** Define `issues.json` as the original issues plus every successfully resolved supplemental issue row by number, preserving state and other consumed fields. Include both OPEN and CLOSED referenced items and safety-only closing targets. Leave a failed safety lookup missing so replay takes the same fail-closed path. Preserve the exact goals object plus resolved `owner`, resolved `slug`, effective `as_of` and `since_days`, both explicit override lists and the goals number. The existing replay flags can consume that bundle. Reject capture with any replay input flag before creating output. `build_queue.py:395-432,441-486,491-526`, `relay-system/2026-11-29/gh1714-plan-qa.md:92,95`.
  - Observed input: Ran `PYTHONDONTWRITEBYTECODE=1 python3 -` with `runpy.run_path("skills/1-hourly/kickstart/scripts/build_queue.py")["main"]`. In-process stubs supplied an empty issue list, clean owned PR #902 with `Closes #903`, and goal #900 containing `- [ ] #901\n- [ ] #902\n- [ ] #904`. Supplemental views returned old OPEN #901, CLOSED safety-only #903 and CLOSED selected #904. The command exited 0. Stubbed live `main()` exited 0 and printed “#902 PR: CLEAN.” Offline with the raw issue list exited 1, “referenced #901 … is missing from offline replay inputs.” With #901 added it exited 1 for missing #904. With #901 and #904 it exited 0 but printed “merging it would close parked #903.” With all three added it exited 0 and matched live byte for byte. The stubs replaced only live input reads. JSON replay inputs were written to scratch.
  - Affected scope: successful scoped builds where an issue outside the initial list is resolved for selection or an admitted PR’s closing-target safety.
  - Falsifier: A captured bundle for those inputs yields byte equality through the current offline flags while excluding the supplemental rows. Use the missing-#904 and missing-#903 variants as distinct red controls for A2.

- [Should] **Constrain all three title shapes to the observed record syntax.** `build_queue.py:92,322-336`, `relay-system/2026-11-29/gh1714-plan-qa.md:91-93`.
  - Observed input: Ran `PYTHONDONTWRITEBYTECODE=1 python3 -` with `runpy.run_path("skills/1-hourly/kickstart/scripts/build_queue.py")["classify_issues"]`, extending only its in-memory `OUT_OF_SCOPE` regex. Inputs were the nine brief titles in order, then these constructed work titles at rows 10–12: “Flywheel arc — add a checkpoint recovery command,” “Merge sequence 2026-11-26: fix merge ordering,” and “jog: implement the shortlisted fix candidates.” Each row was in-window, label-free and had no override. Exit 0. Base skipped zero, the proposed regexes skipped rows 1–12, and the narrower regexes below skipped only rows 1–9. No title in the committed November 19 JSON matched the proposed additions.
  - Affected scope: titles reaching the final title-only rule after the existing hold, fold, decision and work-bucket checks.
  - Falsifier: The candidate skips all nine record titles when they reach this rule and keeps the three work titles parked. Verified narrower examples are `^flywheel arc (?:daily ledger — \d{4}-\d{2}-\d{2} —|— (?:engineering batch —|run [AB] —|day \d+ — run C:))`, `^merge sequence \d{4}-\d{2}-\d{2}:\s+#\d+(?:,\s*#\d+)*$` and `^high-value automation fix candidates$`. A confirmed record outside those shapes would warrant revisiting the relevant shape.

- [Pass] **Keep the existing order.** Kickstart explicitly calls “Plan: revise deploy.py” a bug. Moving the record rule ahead of E would change that disposition. A matching record with a prior hold, explicit disposition, work label or filename should still follow that earlier rule. Keep #1592’s exact “held (after #1580)” reason in A4 and remove the hold from a scratch copy to demonstrate that the same title reaches “Not queued.” `skills/1-hourly/kickstart/SKILL.md:581-586`, `build_queue.py:309-336`, `relay-system/2026-11-29/gh1714-plan-qa.md:95`.

- [Should] **Spell out the receipt write boundary.** Update the existing write and replay contract to describe the optional files and show how to replay them. The two Kickstart examples should use a fresh run-local receipt directory and a distinct queue output path. Captures contain issue/PR bodies and comments. Keep raw capture separate from the checkpointed record and review or redact any retained PR evidence before publishing it, as the historical receipt did for machine paths. Explain that the fetch path still uses the plan-only read path and skips the conflicting-file lookup. `build_queue.py:36-38,424-430,542-545`, `skills/2-daily/pr-minder/scripts/pr_minder.py:532-549`, `skills/1-hourly/kickstart/SKILL.md:34-39,262-268,571-576`, `TESTS-RESULTS/2026-11-19+GH-1527/manual-check.md:22-23,88-98`.
  - Observed input: The new flag writes a file named `issues.json` (brief line 92), while the existing `--out` accepts any path and overwrites it (router lines 542–543). Using `--out <receipt>/issues.json` names one path for two different outputs.
  - Affected scope: capture invocations that run against an existing receipt or whose output aliases a capture file, and the two documented startup commands.
  - Falsifier: A capture invocation with that overlapping path refuses before writing either output, and the documented ordinary invocation leaves both the queue and parseable receipt intact.

- [Should] **Make A3/A4/A6 discriminate.** For A3, use the identical complete, pinned input bundle and effective arguments with both router revisions. Use a frozen bundle containing the claimed records or identify the missing records and prove the complete title matrix separately. Assert actual issue IDs move exclusively from unclassified to “Not queued,” and account for any earlier matched rules. A count or match anywhere in Markdown can be satisfied by a reference in a different issue’s title. A4’s ledger-mention case protects a useful negative but passes on the broad proposal, so add the three negative title controls above. Mutate one route-changing input in a scratch copy and assert the exact expected route. For A6, run the two documented launch forms with capture, verify their files and queue, and validate the scoped v1 record via the existing command. Preserve the documented resume behavior. `relay-system/2026-11-29/gh1714-plan-qa.md:91,95`, `build_queue.py:377-382`, `skills/1-hourly/kickstart/SKILL.md:33-39,571-576`, `TESTS-RESULTS/2026-11-19+GH-1527/manual-check.md:37-50`.

- [Pass] **Jog’s import and the Kickstart citations have different checks.** `gh280` copies the router for the shared hold import. Jog uses `AFTER`, `_sanitize_body` and `issue_hold_reason`. Keep those imports and hold semantics intact. A5 is the disposable-clone check, [Unverified — needs clone run]. Update all affected BQ references in the skill, including the omission and routing paragraphs. GH-1694’s manual citation checker has fixed BQ content anchors at 90–92, 336 and 458–459, so account for shifted anchors if reusing it. `test/gh280-jog-marathon-adapter.sh:169-171`, `utils/py/jog_run.py:1850-1867,1883-1899`, `skills/1-hourly/kickstart/SKILL.md:573-585`, `TESTS-RESULTS/2026-11-28+GH-1694/cite-check.py.txt:25-45`.

- [Pass] **Keep the scope small.** Reuse the current JSON replay consumer and retain manual evidence with provenance. This is an easily reversible router and documentation change once the capture boundary is specified. Keep the Run C landing hold. The whole-router sweep found existing documentation drift relevant to this change: the replay synopsis omits required `--repo-slug` and conditional daily-goals inputs. Correct it with the synopsis edit above. `build_queue.py:36-38,404-420,441-459`, `relay-system/2026-11-29/gh1714-plan-qa.md:78,92-96`.

**Review limits.** Swept the full seeded plan and router and read the relevant Kickstart recipe, current hold consumer, fixtures and receipts. The nearest graph was the main Forge checkout at generation `2026-11-29T05:15:28Z`. Graph trace access was unavailable. Local source governs these findings, including the partial suite lines 729–730. Live capture and A5 remain implementation acceptance work.

swept file: yes
VERDICT: FAIL
Basis: The stated A1 fails before GH-1714 changes, and the planned A2 bundle cannot reproduce all existing daily-goals paths.
STATUS: Changes requested
CONFIDENCE: High for the seeded behavior and controlled probes. The exact movement count on a current live snapshot remains unverified.

Handing off to Producer (claude-a) to disposition the findings and revise the plan.

### Producer · Round 2 (ZCode, author)

Round 1 asked for changes from Codex, from an Agy consult and from a text-only read by GLM-5.3-Flash. They agreed, and all findings were accepted. The plan is revised below as revision 2; the issue carries the same text.

| Finding | Disposition |
|---|---|
| Blocker: A1 compared with a stale baseline | Accepted. A1 now runs the base router, taken from the build base `b82a45bd5`, and the candidate on the same frozen inputs and arguments. |
| Blocker: the capture missed daily-goals evidence | Accepted. The capture is written once at the end of the run and holds every supplemental issue row the run resolved, the exact goals object, the resolved owner and slug, and both override lists. |
| Should: the three shapes were too broad | Accepted. Each shape is confined to the observed record syntax, and six work titles are red controls. |
| Should: the receipt write boundary | Accepted. Refusals come before any write; the folder must be empty; an `--out` that aliases a capture file is refused; the folder sits under `temp/` or outside the checkout. |
| Should: A3, A4 and A6 did not discriminate | Accepted. A3 lists every moved ID. A4 has refusal, completeness, work-title, hold-precedence and mutation controls. A6 asserts outcomes. |
| Pass: keep the closed-list order; gh280 imports; small scope | Kept as advised. |
| Agy: the capture folder could dirty a clean clone; a stale `daily_goals.json` | Accepted: the folder's placement is stated, and a non-empty folder is refused. |

**Plan revision 2.**

## 2. Change, on one seam

1. **`--save-inputs <folder>`** in `build_queue.py`.
   - *Refusals, each before anything is written:* with any replay input flag (offline replay); when the folder is not empty or is an existing file; when `--out` resolves to one of the capture files.
   - *Written once, at the end of a live run, after every fetch:* `pr_minder.json` and `pr_meta.json` as fetched; `issues.json` as fetched **plus every supplemental issue row the run resolved by number** (daily-goals selection and closing-target safety), OPEN and CLOSED, deduplicated by number, a failed lookup left missing so the replay takes the same fail-closed path; `daily_goals.json`, the exact goals object, when a daily-goals issue scoped the run; `replay.json` with `as_of`, `since_days`, the resolved `owner`, the resolved `repo_slug`, both override lists and the daily-goals number.
   - *Where it lives:* under `temp/` or outside the checkout, never where it could dirty a clean run, publication or checkpoint clone. A capture holds issue and pull-request bodies and comments. It is local evidence, cited by hash, and is not committed unreviewed.
2. **Three title shapes** added to `OUT_OF_SCOPE`, each confined to the observed record syntax:
   - `^flywheel arc (?:daily ledger — \d{4}-\d{2}-\d{2} — |— (?:engineering batch — |run [a-z] — |day \d+ — run [a-z]: ))`
   - `^merge sequence \d{4}-\d{2}-\d{2}:\s+#\d+(?:,\s*#\d+)*$`
   - `^high-value automation fix candidates$`

   The order of the closed list does not change. A record outside these shapes stays parked and is added when observed. A record whose title carries a file extension, or a `documentation` or `bug` label, still lands in bucket F or E: a recorded, accepted limit.
3. **Docstring and skill text.** The router's docstring says it is read-only on the repository and GitHub and writes nothing except `--out` and `--save-inputs`, names the added shapes in its rules list, and states what a capture holds and how to replay it. The replay synopsis also gains the required `--repo-slug` and the conditional daily-goals inputs. In the Kickstart skill, the two commands that build the queue for a new run pass `--save-inputs <folder under temp/>`, on a path distinct from the queue file; a resume reuses the record and builds nothing. The six router line citations in that file are recomputed.

## 3. Acceptance

A manual receipt with `provenance.jsonl` under `TESTS-RESULTS/<date>+GH-1714/`. No new suite (GH-831). Build base `b82a45bd5`.

- **A1, nothing else moved.** The committed 2026-11-19 inputs, with the committed arguments, run through the base router (taken from the build base) and through the candidate. → expect: `cmp` exit 0. The committed `queue-replay-1.md` is historical evidence only; the base router already prints differently from it.
- **A2, the capture replays.** Two live runs, one unscoped and one with `--daily-goals`, each with `--save-inputs` into a fresh empty folder. → expect: four files, five with `daily_goals.json`; a replay from each folder reproduces its live queue byte for byte; the repository is untouched (`git status`, `FETCH_HEAD` and refs unchanged).
- **A3, which issues move.** A frozen bundle that holds the record titles: the live capture if they are still open, else the 2026-11-19 inputs with the nine record rows added (title, a date inside the window, no labels). Base router against candidate on the same bundle. → expect: exactly the record IDs move from "Needs the operator" to "Not queued", each listed by number and title, and no other line changes.
- **A4, red controls.**
  - *Capture refusals.* `--save-inputs` with a replay flag exits non-zero and writes nothing. The same for a non-empty folder, and for an `--out` that aliases a capture file.
  - *Capture completeness.* With one supplemental row removed from a scoped capture, the replay is no longer byte-identical.
  - *Work titles stay parked.* "Flywheel arc — add a checkpoint recovery command", "Flywheel arc — fix the checkpoint journal replay after rebase", "Merge sequence 2026-11-26: fix merge ordering", "jog: implement the shortlisted fix candidates", "conveyor: deduplicate stale fix candidates" and "jog: sync the daily ledger after landing".
  - *Hold beats the record rule.* A synthetic issue with a hold (`after #N`) and a ledger title stays parked, with its hold reason.
  - *Mutation.* One record title changed into a work title in a scratch copy leaves that issue parked and moves nothing else.
- **A5.** `test/gh280-jog-marathon-adapter.sh` passes in a disposable clone.
- **A6, smoke.** The two documented launch forms, read once from the skill's entry point: exit 0, non-empty queue sections, the exact saved file set. The scoped run record is validated by the existing command, and the documented resume lines are unchanged.

Please re-check this revision against your round 1 findings and answer: is each one resolved? Is anything new wrong? End with `STATUS: Approved` or `STATUS: Changes requested`, and one `CONFIDENCE:` line.


### Reviewer · Round 2

**What this proposes**

Revision 2 saves a local receipt of the live router inputs for both ordinary and daily-goals runs. It narrows the record patterns and compares candidate output with the pinned base using the same inputs.

**How the existing system works, per this document**

The router uses the initial open-issue list for selection and augments its safety evidence with issue lookups in daily-goals mode. A failed lookup can park every admitted PR closing that target, independently of the successfully fetched issue rows. Classification applies holds and work buckets before the record-title rule.

**What it's not**

The plan leaves queue execution and landing authority with their existing owners.

- [Blocker] **A2 still loses a live safety decision.** Revision 2 promises one deduplicated issue row per number and says a failed lookup is left missing. The existing safety loop can both record a failure and successfully fetch that same target on a later PR. Its failure set is sticky. Retain the effective uninspectable-target set alongside successful rows and have offline replay honor it, preserving the current live fail-closed decision. Include this mixed-result case in A4 alongside successful supplemental selection and safety reads. `relay-system/2026-11-29/gh1714-plan-qa.md:199-200,215,219`, `skills/1-hourly/kickstart/scripts/build_queue.py:498-526,236-243`.
  - Observed input: `PYTHONDONTWRITEBYTECODE=1 python3 -` used `runpy.run_path("skills/1-hourly/kickstart/scripts/build_queue.py")["main"]` with only live reads stubbed and unexpected subprocess calls forbidden. The goal #900 body was `- [ ] #901\n- [ ] #902` (two task-list lines). Owned, clean MERGEABLE PRs #901 and #902 each said `Closes #903`; the issue list was empty, and views of #903 returned `None` then one unheld CLOSED row. Live view calls were `[900, 903, 903]`. The replay used the same PR rows, metadata and goals object plus the successful #903 row in its issues JSON and identical scalars (`--owner o --repo-slug x/y --as-of 2026-11-29 --daily-goals 900`). Probe exit 0. Both calls to the router returned 0, but equality was false. Live printed “merging it would close parked #903” for both PRs. Replay printed “CLEAN. Wait for review, then merge.” for both.
  - Affected scope: scoped builds in which two admitted PRs close the same target, the first safety lookup fails, and a subsequent lookup succeeds. This also matters whenever selection and closing-target lookups for the same issue observe different results. Keep the evidence used for each decision distinct if the replay needs it.
  - Falsifier: On that same failure-then-success control, the candidate capture retains the successful row and offline replay exits 0 with both PRs still parked and byte-identical output. A4 should name a row or failure bit whose removal changes the expected disposition so it can detect a lossy receipt.

- [Should] **A4 misses a collision with the capture directory itself.** Explicitly refuse an `--out` that resolves to the receipt directory before either write. Keep the launch examples' queue output as a sibling of the receipt directory. `relay-system/2026-11-29/gh1714-plan-qa.md:199-201,208,215,218`, `skills/1-hourly/kickstart/scripts/build_queue.py:541-545`.
  - Observed input: `python3 -` with `d = Path(<fresh scratch directory>) / "capture"; out = d` and the five planned filenames checked `any(out.resolve() == (d / name).resolve() for name in names)`, then ran `d.mkdir(); out.write_text("queue")`. Probe exit 0 with `capture missing: True aliases capture file: False` and `IsADirectoryError 21`. With the proposed guards, writing the queue first instead would create the file at the path required for the capture directory.
  - Affected scope: a live call where `--out` and `--save-inputs` resolve to the same initially absent path.
  - Falsifier: A4 runs `--save-inputs "$D" --out "$D"` with an absent scratch path and observes an explicit refusal, nonzero exit, and that `"$D"` is still absent.

- [Pass] **A1 now uses the right baseline.** The pinned-base comparison supersedes the historical byte target, and the saved command names the effective replay arguments. A3 uses the same inputs on both versions and expects the exact record IDs to move. Compare the issue-entry IDs and the Not queued ID list when judging a live bundle. `relay-system/2026-11-29/gh1714-plan-qa.md:212-216`, `TESTS-RESULTS/2026-11-19+GH-1527/manual-check.md:12-20`, `skills/1-hourly/kickstart/scripts/build_queue.py:377-382`.
- [Pass] **The revised patterns and precedence cover the stated sample.** A `python3 -` probe extracted the three revision-2 patterns and applied `re.compile("|".join(patterns), re.I)` to the nine reported titles, six A4 work titles and 53 historical issue titles. Exit 0. Matches were exactly #1609, #1610, #1611, #1616, #1634, #1657, #1658, #1659 and #1695 in the record sample, with zero work and historical matches. The earlier hold, fold, decision and work rules still take precedence. A4's hold control should use the same matching title with the hold removed as its comparison. `relay-system/2026-11-29/gh1714-plan-qa.md:91,202-207,220-222`, `skills/1-hourly/kickstart/scripts/build_queue.py:303-336`.
- [Pass] **The remaining scope and verification plan are proportionate.** The plan keeps raw receipts under ignored scratch or outside the checkout, leaves resume and the hold APIs alone, and scopes A5 to a disposable clone. A6 now checks output files and the scoped record validator. Keep the existing `--no-conflict-files` call and use the existing read-only receipt's object-count or Git-verb checks when asserting A2's no-Git-write result. Update the routing-rule wording alongside its citation in the skill. The whole-router sweep found no additional pre-existing defect requiring a scope change. `relay-system/2026-11-29/gh1714-plan-qa.md:78,199-201,208,215,223-224`, `skills/1-hourly/kickstart/scripts/build_queue.py:424-430`, `skills/1-hourly/kickstart/SKILL.md:571-585`, `test/gh280-jog-marathon-adapter.sh:169-171`, `TESTS-RESULTS/2026-11-19+GH-1527/manual-check.md:88-98`.

Swept the relay and whole seeded router, with targeted skill, fixture and receipt reads. The nearest graph indexes the main Forge checkout at generation `2026-11-29T05:15:28Z`. Trace access was unavailable, so local source governs, including the partial fixture range at lines 729–730. A5 remains [Unverified — needs clone run]. A2 and A6 live implementation checks are pending.

swept file: yes
VERDICT: FAIL
Basis: The proposed receipt can replay two parked PRs as clean after a mixed closing-target lookup, and one output path collision remains outside the preflight.
STATUS: Changes requested
CONFIDENCE: High for the controlled replay and path observations. Live implementation acceptance remains pending.

Handing off to Producer (claude-a) to revise replay safety and the output-path guard.

### Producer · Round 3 (ZCode, author)

Round 2: Codex asked for two changes; an Agy consult rated revision 2 ready with four small guardrails. All are accepted. The plan is revised below as revision 3; the issue carries the same text.

| Finding | Disposition |
|---|---|
| Codex, blocker: a replay loses a sticky fail-closed decision | Accepted. The capture records the closing-target lookups that failed, and one new replay-only flag, `--uninspectable-targets`, seeds that set. A mixed-lookup bundle is a red control. |
| Codex, should: `--out` can be the capture folder | Accepted. `--out` is refused when it resolves to the capture folder or to anything inside it. The queue output is a sibling of the folder. |
| Codex, pass: A1 baseline, the patterns, the scope | Kept. The hold control now uses the same title with and without the hold. |
| Agy, nits | Accepted: CLOSED referenced rows are recorded before the run skips them; every refusal comes before any fetch; both completeness modes are controls; the skill's rule wording and both citation spans are updated. |

**Plan revision 3.**

## 2. Change, on one seam

1. **`--save-inputs <folder>`** in `build_queue.py`.
   - *Refusals, each before anything is written:* with any replay input flag (offline replay); when the folder is not empty or is an existing file; when `--out` resolves to the capture folder or to anything inside it. Each refusal comes before any fetch and before any write.
   - *Written once, at the end of a live run, after every fetch:* `pr_minder.json` and `pr_meta.json` as fetched; `issues.json` as fetched **plus every supplemental issue row the run resolved by number** (daily-goals selection and closing-target safety), OPEN and CLOSED, deduplicated by number, a failed lookup left missing, and a referenced issue that turns out CLOSED recorded before the run skips it; `daily_goals.json`, the exact goals object, when a daily-goals issue scoped the run; `replay.json` with `as_of`, `since_days`, the resolved `owner`, the resolved `repo_slug`, both override lists, the daily-goals number, and the closing-target lookups that failed (`uninspectable_targets`). That set is sticky in the router: a target that failed for one pull request stays parked even when a later pull request's lookup succeeds, so a replay must receive it.
   - *Replay:* one new replay-only flag, `--uninspectable-targets <comma list>`, seeds that set, so a replay keeps the live fail-closed decision. It is refused in a live run. `replay.json` carries the ready replay command, with that flag when the set is not empty.
   - *Where it lives:* under `temp/` or outside the checkout, never where it could dirty a clean run, publication or checkpoint clone. A capture holds issue and pull-request bodies and comments. It is local evidence, cited by hash, and is not committed unreviewed.
2. **Three title shapes** added to `OUT_OF_SCOPE`, each confined to the observed record syntax:
   - `^flywheel arc (?:daily ledger — \d{4}-\d{2}-\d{2} — |— (?:engineering batch — |run [a-z] — |day \d+ — run [a-z]: ))`
   - `^merge sequence \d{4}-\d{2}-\d{2}:\s+#\d+(?:,\s*#\d+)*$`
   - `^high-value automation fix candidates$`

   The order of the closed list does not change. A record outside these shapes stays parked and is added when observed. A record whose title carries a file extension, or a `documentation` or `bug` label, still lands in bucket F or E: a recorded, accepted limit.
3. **Docstring and skill text.** The router's docstring says it is read-only on the repository and GitHub and writes nothing except `--out` and `--save-inputs`, names the added shapes in its rules list, and states what a capture holds and how to replay it. The replay synopsis also gains the required `--repo-slug` and the conditional daily-goals inputs. In the Kickstart skill, the two commands that build the queue for a new run pass `--save-inputs <folder under temp/>`, on a path distinct from the queue file; a resume reuses the record and builds nothing. The router line citations in that file are recomputed, both spans on the daily-goals command line included, and the skill's own description of the Not-queued rule names the added shapes.

## 3. Acceptance

A manual receipt with `provenance.jsonl` under `TESTS-RESULTS/<date>+GH-1714/`. No new suite (GH-831). Build base `b82a45bd5`.

- **A1, nothing else moved.** The committed 2026-11-19 inputs, with the committed arguments, run through the base router (taken from the build base) and through the candidate. → expect: `cmp` exit 0. The committed `queue-replay-1.md` is historical evidence only; the base router already prints differently from it.
- **A2, the capture replays.** Two live runs, one unscoped and one with `--daily-goals`, each with `--save-inputs` into a fresh empty folder. → expect: four files, five with `daily_goals.json`; the replay command recorded in `replay.json` reproduces each live queue byte for byte; the repository is untouched (`git status`, `FETCH_HEAD` and refs unchanged).
- **A3, which issues move.** A frozen bundle that holds the record titles: the live capture if they are still open, else the 2026-11-19 inputs with the nine record rows added (title, a date inside the window, no labels). Base router against candidate on the same bundle. → expect: exactly the record IDs move from "Needs the operator" to "Not queued", each listed by number and title, and no other line changes.
- **A4, red controls.**
  - *Capture refusals.* `--save-inputs` with a replay flag exits non-zero and writes nothing. The same for a non-empty folder, for an `--out` that aliases a capture file, and for an `--out` that is the capture folder or lies inside it. In a live run, `--uninspectable-targets` is refused.
  - *Capture completeness.* With one supplemental row removed from a scoped capture, once a selected row and once a safety-only row, the replay is no longer byte-identical.
  - *Mixed lookups.* A bundle whose closing-target lookup failed for one pull request and succeeded for a later one: with the flag, the replay keeps both pull requests parked. Without the flag they print clean, which is the control that must fail.
  - *Work titles stay parked.* "Flywheel arc — add a checkpoint recovery command", "Flywheel arc — fix the checkpoint journal replay after rebase", "Merge sequence 2026-11-26: fix merge ordering", "jog: implement the shortlisted fix candidates", "conveyor: deduplicate stale fix candidates" and "jog: sync the daily ledger after landing".
  - *Hold beats the record rule.* The same ledger title twice: with a hold (`after #N`) it stays parked, with its hold reason; with the hold removed it reaches "Not queued".
  - *Mutation.* One record title changed into a work title in a scratch copy leaves that issue parked and moves nothing else.
- **A5.** `test/gh280-jog-marathon-adapter.sh` passes in a disposable clone.
- **A6, smoke.** The two documented launch forms, read once from the skill's entry point: exit 0, non-empty queue sections, the exact saved file set, and the queue output a sibling of the capture folder, never inside it. The scoped run record is validated by the existing command, and the documented resume lines are unchanged.

Please check this revision against your round 2 findings: is each one resolved, and is anything new wrong? This is the last round before the cap. End with `STATUS: Approved` or `STATUS: Changes requested`, and one `CONFIDENCE:` line.


### Reviewer · Round 3

**What this proposes**

Revision 3 records failed closing-target lookups so offline replay can restore the live hold. It also rejects queue output paths inside the capture folder and keeps the narrow title rules from revision 2.

**How the existing system works, per this document**

The router first resolves daily-goals selections and then checks the closing targets of admitted PRs. When a selection lookup returns CLOSED, the router skips that issue before adding it to the evidence used for safety. An admitted PR can cause a second lookup of the same issue.

**What it's not**

The plan leaves live admission and hold semantics intact.

- [Blocker] **One issue row per number still loses evidence when both lookups succeed.** Preserve the row seen by selection and the row seen by closing-target safety when they differ, and consume each at its original step. Keep the sticky failure set for failed lookups. Add a CLOSED-to-OPEN A4 replay control alongside the failure-then-success control. `relay-system/2026-11-29/gh1714-plan-qa.md:284-285,300,304-305`, `skills/1-hourly/kickstart/scripts/build_queue.py:433-439,471-485,498-526,236-243`.
  - Observed input: `PYTHONDONTWRITEBYTECODE=1 python3 -` loaded `runpy.run_path("skills/1-hourly/kickstart/scripts/build_queue.py")["main"]` and stubbed live reads in-process, rejecting any subprocess call. With `--owner o --repo-slug x/y --as-of 2026-11-29 --daily-goals 900`, the initial issue list was empty, goals #900 contained two unchecked task lines for #901 and #903, and owned clean MERGEABLE PR #901 said `Closes #903`. Views were `[900, 903, 903]`: #903 first returned CLOSED with an empty body, then OPEN with `HELD: review`. There were zero lookup failures. The live run and both replays returned 0, as did the probe. Live printed only “PR #901 PR: merging it would close parked #903” for these IDs. Replay with the CLOSED row printed “#901 PR: CLEAN. Wait for review, then merge.” Replay with the OPEN row parked #901 but added “#903 Issue: held (body HELD: marker).” The equality results were `False False`.
  - Affected scope: daily-goals selections outside the initial issue list that return CLOSED and are subsequently fetched as closing targets of admitted PRs, when the second result changes admission or safety evidence. A sticky failure flag carries no evidence in the reproduced case.
  - Falsifier: The candidate captures that fixture and its recorded replay command exits 0 with byte-identical output. #901 remains parked for closing #903, and #903 has no issue entry of its own. Removing either lookup's distinct evidence must break that comparison.

- [Pass] **Both Round 2 findings are addressed in the plan.** The saved failure set restores the sticky park when a later lookup succeeds. The preflight now covers the capture directory itself and descendants before any fetch or write, with a sibling queue path in the documented launch. `relay-system/2026-11-29/gh1714-plan-qa.md:273-274,282-285,303-305,310`, `skills/1-hourly/kickstart/scripts/build_queue.py:498-526,541-545`.
- [Pass] **The baseline, title controls and existing suite remain in scope.** A1 compares both router revisions on the old inputs, A3 tracks moved IDs, and A4 varies the hold on the same record title. Earlier bucket precedence and the Jog hold import remain covered by the plan. `relay-system/2026-11-29/gh1714-plan-qa.md:287-310`, `skills/1-hourly/kickstart/scripts/build_queue.py:309-336`, `test/gh280-jog-marathon-adapter.sh:169-171`.

Swept the relay and the full seeded router, with targeted skill, fixture and historical receipt reads. The graph covers the main checkout at generation `2026-11-29T05:15:28Z`. The local relay and the fixture's partial parse at lines 729–730 were checked directly. No other pre-existing defect requiring a change surfaced. Live implementation acceptance is pending, and A5 is [Unverified — needs clone run]. This is the final round identified in the seeded log.

swept file: yes
VERDICT: FAIL
Basis: Deduplication still changes the queue when successful selection and safety lookups return different states for the same issue.
STATUS: Changes requested
CONFIDENCE: High for the controlled replay mismatch. Live implementation acceptance remains pending.

Handing off to Producer (claude-a) to resolve the replay blocker after escalation at the round cap.

### After the cap · Producer · ZCode (author)

The relay closed at its cap of three plan-review rounds with `STATUS: Changes requested`. Codex's round 3 blocker stands: one issue row per number cannot replay a run in which the selection lookup and the safety lookup of the same number returned different rows.

**Override at the cap (agent decision, 2026-11-29).** Under the flywheel's review-cap rule for work on the flywheel's own parts, the open finding is folded into the build rather than opened as a fourth round: the capture keeps an **ordered lookup log** (`lookups.json`) and a replay-only flag, `--lookups-json`, hands each logged row back at the step that asked for it. This replaces the merged-rows design and the `--uninspectable-targets` flag of revision 3. The plan is revision 4 on the issue. The decision and its reason are recorded there; the operator can reverse it.

The final review must show, on the real entry point: the changed-state fixture from round 3 replays byte for byte with the log and does not with one row per number; the mixed-lookup fixture keeps both pull requests parked; and a removed log entry breaks the comparison.


<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
