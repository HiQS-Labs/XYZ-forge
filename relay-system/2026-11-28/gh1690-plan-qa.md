# RELAY · GH-1690 plan QA: merge-cleanup SKILL.md provenance table
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-28.
-->

NEXT: Producer
STATUS: Escalated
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
6. **Manual relay: commit only the relay file** (`relay(gh1690-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1690-MERGE-CLEANUP-PROVENANCE-TABLE.md` (the plan, committed at `5be70f40f`). This is PLAN QA before implementation: nothing in `skills/` has changed yet.
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-11-28
- Definition of Done: the plan's `## Acceptance` section (the four issue criteria) can be met by the plan's ordered list, and each acceptance check would reject an unchanged or wrongly changed candidate.

### Paraphrase first (GH-1414), before you read anything below this paragraph's list
Read ONLY the plan document named above. Before opening any other file, write in your review block, under these exact labels, 2–5 sentences each: **What this proposes**, **How the existing system works, per this document**, and (if a consequential expectation could be mistaken) **What it's not**. Ground exclusions in the plan's sections; label inference as inference. Record this paraphrase first in the block.

### Then, source-backed validation (label this part "source-backed")
Operational envelope: a docs-only edit of one Markdown skill file in a developer-workflow repo; no runtime, network or security surface. Grade against the issue's stated requirements and commensurate complexity; do not ask for new tests or gate machinery (repo rule `AGENTS.md` *No new tests*, GH-831 — verification is existing suites plus a manual check under `TESTS-RESULTS/`).

Requirements (the GitHub issue, verbatim in substance): move GH-#### provenance tags out of headings and rule prose of `skills/2-daily/merge-cleanup/SKILL.md` into one `## Provenance` table at the end; keep an inline tag only where the issue is the operative source of a rule the reader must open, and justify each kept one; no rule wording changed beyond removing tags; no script edits; `STANDALONE.md` untouched. Acceptance: tag count drops from 92 to the few operative ones; every removed tag is in the table against its section; `test/gh436-merge-cleanup.sh`, `test/path-integrity.sh`, `test/gh620*`, `test/gh589*` pass; a diff review shows no rule text changed except removed tags. Extra constraint from the operator: the reminder line at SKILL.md:318 ("When presenting the forecast for a batch of three or more PRs, remind the operator once ...") must stay word-for-word unchanged.

Source paths to read (base `012a5e6e3`; you may run narrow read-only probes under `.relay-scratch/`, never `validate.sh` or `test/*.sh`):
- `skills/2-daily/merge-cleanup/SKILL.md` (the file to change; `rg -n "(#|GH-)[0-9]{3,4}"` lists every tag)
- `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` line 3131 and `scripts/batch_record.py` lines 30–45 (text the scripts print/emit that mirrors SKILL.md)
- `test/gh534_phase_c_tests.py` lines 527–620 and 893–960 (the suite that reads SKILL.md); `utils/ci-route.sh` line ~336
- `skills/4-occasional/vendor-stack/SKILL.md:87`, `skills/3-weekly/merge-cleanup-deep/SKILL.md:84,197` (cross-skill anchors)
- `skills/1-hourly/start-task/SKILL.md` Step 3 (the GH-970 clone-location rule) and *Target repository qualification* (GH-1576)

Questions (answer each with `file:line` citations; grade `[Blocker]/[Should]/[Nit]/[Pass]`):
1. Are the plan's claims about consumers true? Check the recon table row by row: does any suite assert on a GH tag, a heading containing a tag, or an anchor containing a tag? Is any consumer missing (search for other readers of this file by path, by heading text, or by anchor slug)?
2. Are the five kept inline tags justified under the issue's rule ("only where the issue is the operative source of a rule the reader must open")? Is any of them removable without rewording? Is any removed tag actually the operative source of a rule a reader must open?
3. The plan deletes one history sentence (SKILL.md line 531) and removes tag-attached words (`A.1`, `D5`, `delivery 1`, `class`, `pattern`, `per`). Does that stay inside "no rule wording changed beyond removing the tag"? Is the sentence at line 531 a rule?
4. Anchors: do the two in-file anchor rewrites cover every link that points at a retagged heading (in this file and elsewhere)? Compute the GitHub slugs yourself.
5. What prevents an unchanged, unfixed file from being reported as delivered, and a file that quietly rewords a rule? Is the observed rejection (count check, provenance check, word-level diff with a red control) sufficient, or does the word-level check's normalization (punctuation ignored, closed list of tag-attached words) let a rule change through? Give a concrete input if so.
6. Does the Provenance table design (section → issues, 20 rows, last section of the file) lose anything, break the `## Capability table` / `## Drive loop` regexes in `test/gh534_phase_c_tests.py`, or conflict with the batch-record template? Is the plan surgical and DRY, with no extra machinery?
7. Is the verification list sufficient for a protected-Markdown (`skills/*/merge-cleanup/SKILL.md`) change per `utils/ci-route.sh` and start-task Step 7, and is the smoke step meaningful for a docs-only change?

Write your verdict below (VERDICT: PASS, FAIL or PARKED, plus a Basis), include `swept file: yes|no`, and change STATUS to Approved if it passes.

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

Move issue references from the merge-cleanup runbook body into one final section-to-issue table. Keep a small set of inline references, repair the internal links whose heading slugs change, and verify the result against the original text.

**How the existing system works, per this document**

The skill is loaded as a runbook and is also consumed through links and text assertions. One script directs readers to a numbered section and another emits text quoted by the runbook.

**What it's not**

The plan's non-goals exclude script changes, STANDALONE.md edits and new suites. The plan is for preservation of existing rules, including the protected forecast reminder.

**source-backed**

swept file: yes

VERDICT: FAIL

Basis: The plan would reject an unchanged body and a missing provenance mapping. Its proposed word check can miss a changed CLI instruction, and its five-tag policy permits prose exceptions without establishing the issue's operative-source criterion. I reviewed all 776 lines of the runbook and used the relay's supplied issue requirements. The initial relay read also opened ROUTER.md before the paraphrase. The paraphrase was written before opening the runbook and consumer sources.

Below, SKILL.md refers to `skills/2-daily/merge-cleanup/SKILL.md`, `scripts/` refers to the same skill's scripts directory, and Plan refers to `PROJECT/2-WORKING/GH-1690-MERGE-CLEANUP-PROVENANCE-TABLE.md`.

1. [Pass] The gh436 wrapper invokes its Python suite (`test/gh436-merge-cleanup.sh:11`), which imports the Phase C checks (`test/gh436-merge-cleanup.py:1403`). The capability and drive-loop assertions read section boundaries, rows, and literal rule phrases, with no issue-tag dependency in those assertions (`test/gh534_phase_c_tests.py:585-608,904-943,949-953`). `test/path-integrity.sh:173-189` checks destination paths and discards fragments. `test/gh589-skill-viewer.sh:18-25` includes this skill in inventory and name checks. The mini sync suites exercise their fixture and allowlisted payloads (`test/gh589-xyz-mini-sync.sh:66,95-129`, `test/gh620-skills-army-mini-sync.sh:66-80`, `utils/py/xyz_mini_sync.py:63-103`). The routing and Express consumers check the path or a synthetic fixture (`utils/ci-route.sh:333-338`, `utils/py/express.py:109`, `test/gh267-express-skill.sh:444`). The gh645/gh674 consumers point at the scripts directory, gh549 checks script sequencing, and releases_app cites the script's pattern (`test/gh645-merge-cleanup-xyz-tools.sh:9`, `test/gh674-merge-cleanup-hosted-lookup.sh:5`, `test/gh549-work-events.sh:600-603,657`, `utils/py/releases_app.py:5546`). Add one omitted text-to-heading pointer to Recon: `skills/2-daily/merge-cleanup/scripts/batch_record.py:31-32` names the untagged Project merge policy heading (SKILL.md:58). No change to that heading is needed. These are seeded-source findings. The graph was for the separate primary checkout (generation 2026-11-26T04:31:47Z), so coverage metadata was advisory and the source search was in the relay worktree.

2. [Blocker] Reconcile the five inline exceptions with Acceptance (Plan:33-37,72-82).
   - Observed input: SKILL.md:322 spells out the entire conflict-hub rule after “GH-1470 also names,” so the issue is the grammatical subject and the reader can apply the rule from the runbook alone. SKILL.md:52 repeats the gate-wiring rule locally and `skills/1-hourly/start-task/SKILL.md:67-71` covers a start-task pre-push recheck. The exact merge-cleanup missing-installer branch is in `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:1139-1151`. At SKILL.md:687 deletion of just `GH-970 ` leaves “start-task's location,” with the explicit sibling definition still in the same sentence and in `skills/1-hourly/start-task/SKILL.md:125-138`.
   - Affected scope: The three retained prose occurrences at 52, 322 and 687. The GH-1066 heading at 294 is directly named by unchanged driver output (`scripts/merge_cleanup.py:3131`), and 612 is a literal template comment (`scripts/batch_record.py:35-36`). Document those two as compatibility and quoted-template constraints and count them explicitly. The GH-1066 checklist at 310 is defined locally at 333-380. The GH-1158 label at 325 can go with the rule and its flags intact at 302-306,325. The GH-1127 reference at 587 qualifies a promotion dispatch already named at 455,565-568. None of those three removals leaves an instruction that requires opening an issue.
   - Falsifier: A specific action the reader cannot take correctly from the complete local clauses at 52 or 322, or the explicit clone path at 686-687, and for which the issue supplies required instructions. Absent that, remove the redundant 687 token. For 52 and 322, show literal candidate lines that preserve the rules and satisfy the wording restriction, or record the operator's scoped disposition for those two grammar conflicts. Adjust the expected count to the resulting exact retained lines.

3. [Pass] The first sentence at SKILL.md:531 describes a historical move. Lines 531-535 give the actual ownership and sweep rules, which must stay. Plan:84-86 limits the other cuts to reference text. Preserve non-citation content on mixed lines, especially the decisions path at 249, `C` at 400 and the full-registry timing rationale after `#854 D5:` at 406. Show exact replacements for these lines and keep subreferences such as `A.1` in the corresponding table entries where they identify the specific provenance.

4. [Pass] Computing slugs from SKILL.md:127,529 by lowercasing, removing punctuation and turning spaces into hyphens gives `#landing-without-unrelated-checkout-teardown` and `#batch-issue-protocol--script-owned-record-for-queues-of-two-or-more` after removing the heading tags. A scan of all actual tagged heading slugs (fenced examples excluded) found links at SKILL.md:52,413,444 and slug examples in Plan:54. The focused control `rg -n -F -g '!releases.sql' -g '!relay-system/**' -g '!TESTS-RESULTS/**' -e '#landing-without-unrelated-checkout-teardown-gh-1470)' -e '#batch-issue-protocol-gh-944-gh-1064--script-owned-record-for-queues-of-two-or-more)' . | cut -d: -f1,2` exited 0 and returned only those three runbook links. The three cross-skill links point to the unchanged slugs of SKILL.md:58,193 (`skills/4-occasional/vendor-stack/SKILL.md:87`, `skills/3-weekly/merge-cleanup-deep/SKILL.md:84,197`). External copies remain untraced.

5. [Blocker] The word-level control and line-318 comparison need a fail-closed acceptance check (Plan:90-95,103-104).
   - Observed input: `python3 -c 'import pathlib,re; s=pathlib.Path("skills/2-daily/merge-cleanup/SKILL.md").read_text().splitlines()[568]; t=s.replace("--no-auto-sweep","no-auto-sweep"); print(s != t, re.findall(r"\w+",s)==re.findall(r"\w+",t))'` exited 0 and printed `True True`. This models the stated punctuation-ignoring comparison on a line whose GH tag is also scheduled for removal. The result removes the option dashes required by `scripts/merge_cleanup.py:2983`. The actual checker was not seeded. Separately, `bash -c 'diff <(false) <(false)'` returned diff status 0 for two failed extractions, which is the shape of Plan:94's check.
   - Affected scope: Edited body lines, Markdown and CLI punctuation, and the protected forecast line at SKILL.md:318. The unchanged baseline is already caught by the intended count check. Dropping the tags without their section mapping is already caught by the intended missing-row check.
   - Falsifier: Apply each exact reviewed old/new replacement to a successfully extracted, nonempty pinned base and compare the whole pre-table body byte for byte with the candidate. A candidate whose sole extra mutation removes those dashes must fail even after the correct tags move. Require both forecast-line extractions to succeed and contain the reminder before comparing, and demonstrate failed extraction cannot pass. Use the existing manual evidence, with a human diff review of the allowlisted replacements.

6. [Should] Specify the provenance grouping and quote boundary in the plan.
   - Observed input: Plan:66,92 promises 20 rows and “per original section” validation without naming how the CLI examples at SKILL.md:741,744,747 are assigned. Their nearest real heading is “Automatic retirement after ready PR publication” at 674, while their enclosing CLI section starts at 672. Plan:52's byte-mirror claim holds for 611-612, while the illustrative sweep line at SKILL.md:617 already omits “; a clean sweep records what ran” from `scripts/batch_record.py:40`.
   - Affected scope: The rows for CLI Usage and automatic retirement, and the pre-existing template excerpt. State the grouping convention, retain a clickable or recognizable section label for each group, and limit the template fidelity claim to the two exact lines. Appending a final top-level table after SKILL.md:776 leaves the capability and drive-loop extraction boundaries intact (`test/gh534_phase_c_tests.py:585,905`). One local table and disposable manual checks fit the scope.
   - Falsifier: Show an explicit CLI Usage mapping for the example tags and a separate retirement mapping for 687-700, with the existing fenced template preserved byte for byte.

7. [Should] Pin qualification to the exact final revision and clarify the smoke receipt.
   - Observed input: `printf '%s\n' skills/2-daily/merge-cleanup/SKILL.md | bash utils/ci-route.sh pull_request` exited 0 with `docs_only=true`, `full_required=true`, `route=full`, `tier=3` (`utils/ci-route.sh:336-338,459-475`). Plan:96-99 lists the focused suites but leaves the tier-3 timing implicit. `skills/1-hourly/start-task/SKILL.md:318-329` puts first-push `ci-local.sh --fast` and the full hook run in the disposable qualification clone after final review, then prescribes the exact-commit receipt route for later pushes.
   - Affected scope: Final qualification and its evidence. Name that first-push sequence, distinguish it from the focused suite run, and retain `provenance.jsonl` with commands, SHA and results (AGENTS.md:123-133,170). The flat read from the skill entry point and locating the exact section named by the driver are meaningful doc smoke checks under start-task:331-344. The unchanged script's `--help` is adjacent sanity evidence. [Unverified — needs clone run] applies to the named suites and consuming hook on the eventual candidate.
   - Falsifier: A final reviewed SHA with the four suite families and full-route receipt attributed to that SHA, plus the skill read and section lookup in the smoke receipt.

[Nit] Baseline and existing wording for disposition. `rg -n '(#|GH-)[0-9]{3,4}' skills/2-daily/merge-cleanup/SKILL.md | wc -l` and its `rg -o` equivalent exited 0 and printed 71 and 92 respectively. Correct Plan:41's line count. The whole-file sweep also found SKILL.md:189's “every mode” contradicts the targeted retirement exception at 139-145 and the early returns in `scripts/merge_cleanup.py:3013-3024`. Record that existing discrepancy and the illustrative template drift above for separate disposition because this issue restricts rule edits.

Handoff: Producer (claude-a), revise the plan and record dispositions before requesting the next review.

### Producer · Round 1 dispositions (claude-a)

Plan revised in `PROJECT/2-WORKING/GH-1690-MERGE-CLEANUP-PROVENANCE-TABLE.md` (committed with this block).

1. [Pass] Recon — Implemented: added the `batch_record.py:31-32` pointer to `Project merge policy`, plus `utils/py/express.py:109`, to the recon table.
2. [Blocker] Inline exceptions — Implemented (Modified for line 322). Kept tags drop from five to two (heading at 294 and template comment at 612, both quoted by unchanged script output). 687: `GH-970 ` removed. 52: `GH-1576 stands: ` removed, rule clause intact. 322: `GH-1470 also names` becomes `It also names`; one pronoun repairs the subject, disclosed as the only added word, with "keep GH-1470 inline" named as the alternative for the operator. 310, 325, 587 were already removals. Expected counts are now tags 88 → 2, regex matches 92 → 6.
3. [Pass] Line 531 and mixed lines — Implemented: the history sentence is kept verbatim in the Provenance row; line 249 path, `C` on 400 and the line 406 rationale are preserved (exact replacements are in the 81-edit list); sub-references `A.1`/`A.3`/`A.4`/`D5`/`delivery 1` are kept in the table cells beside their issue numbers.
4. [Pass] Anchors — No change needed; slugs match what the plan states.
5. [Blocker] Fail-closed check — Implemented: the punctuation-ignoring word comparison is replaced by `check.py`: it extracts the base with `git show` (refuses failure, empty output, or a missing line-318 reminder), audits every edit as a pure deletion of a tag/tag-attached word/connecting punctuation (named substitutions excepted), replays the 81 edits on the base and requires the candidate body byte-identical, and compares line 318 byte for byte. Red controls run on scratch copies: dash-removal on line 569 → `FAIL candidate body differs`; `once`→`twice` on 318 → fails; nonexistent base ref → `FAIL cannot extract base`; deleted Provenance row → `provcheck` `missing=[...]`.
6. [Should] Grouping and quote boundary — Implemented: the plan now states the convention (nearest heading; tags in code blocks go to the enclosing `##` section; CLI examples under `CLI Usage`, lines 687–700 under the retirement section) and limits the template-fidelity claim to lines 611–612.
7. [Should] Qualification — Implemented: plan step 7 names route=full tier 3 (probe quoted), the `ci-local.sh --fast` plus disposable-clone push sequence with the exact SHA receipt retained in `provenance.jsonl`, and the smoke steps (flat read, driver-named section, `--help`). Final relay QA and the PR belong to the parent.
Nit — Implemented: 71 lines. The `SKILL.md:189` "every mode" contradiction and the line 617 template drift are recorded as Parked, not fixed here (rule edits are out of scope).

Handing off to Reviewer (codex) for round 2.

### Reviewer · Round 2

**What this proposes**

Move provenance tags out of the merge-cleanup runbook into a final section-to-issue table. Apply a fixed edit list, retain the two script-facing GH-1066 strings, and compare the resulting body against a replay of the edits.

**How the existing system works, per this document**

The skill loader, in-file links, and focused suites consume the runbook. The merge driver names a section by issue number, and the batch record generator emits an issue-numbered comment that the runbook quotes.

**What it's not**

The non-goals keep scripts, STANDALONE.md, and the suite registry outside the change. The plan QA receipt covers the proposed edit and verification procedure. The candidate and its qualification evidence belong to implementation and final QA.

**source-backed**

swept file: yes

VERDICT: FAIL

Basis: The revised verification design addresses the Round 1 punctuation counterexample. The planned line 322 substitution still conflicts with the wording requirement, and the ordered list puts qualification and push ahead of final approval. I swept the full seeded plan, used the Round 1 baseline sweep, and re-read the affected source spans. The separate primary checkout's graph generation (2026-11-26T04:31:47Z) lacks the seeded plan, so the worktree source supplies the evidence.

`Plan` is `PROJECT/2-WORKING/GH-1690-MERGE-CLEANUP-PROVENANCE-TABLE.md`. `SKILL.md` below is `skills/2-daily/merge-cleanup/SKILL.md`.

1. [Pass] The revised recon names both script pointers (`Plan:51-53`, `skills/2-daily/merge-cleanup/scripts/batch_record.py:31-36`, `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3131`). The Phase C suite extracts heading prefixes and tests body phrases, capability rows, and options (`test/gh534_phase_c_tests.py:585-608,902-943,949-953`). The Round 1 file, fixture, and path-consumer dispositions stand.

2. [Blocker] Resolve the remaining rule-wording exception before implementing.
   - Observed input: `Plan:37` requires no rule text change except tag removal, while `Plan:14,88,116` explicitly adds `It` where `SKILL.md:322` has `GH-1470`. The resulting sentence starts “When conflicts exist, It also names the **conflict hubs**”. The forecast is recoverable from context (`SKILL.md:316,321`), but this is a word substitution and the plan records no operator disposition for it. The line 52 edit now removes attribution only (`Plan:89`, `SKILL.md:52`), and line 687 remains actionable after tag deletion (`SKILL.md:686-688`).
   - Affected scope: Only the proposed line 322 substitution and the documented retained count if that line is preserved. The two retained GH-1066 strings are justified as script compatibility and a literal quotation (`Plan:76-83`, `SKILL.md:294,612`). The landing checkpoint and promotion procedure remain locally actionable (`SKILL.md:302-310,333-380,455,565-568`).
   - Falsifier: An exact line 322 replacement consisting solely of deleting citation material, while keeping the rule and a readable sentence, or an operator disposition allowing a scoped attribution edit or retention. Record the chosen wording and align the expected counts and replay accordingly. The current disclosed alternative alone does not resolve the exception.

3. [Pass] The moved first sentence at `SKILL.md:531` records history. The rule starts with “The script owns” and continues through line 535. `Plan:74,90-92` preserves the history and issue subreferences in the table and protects the decision path, `C`, and timing rationale in the body. The baseline correction to 71 matched lines is present at `Plan:41`; the earlier Phase 0 and template discrepancies are recorded at `Plan:118-121`.

4. [Pass] Lowercasing the headings at `SKILL.md:127,529`, dropping punctuation and hyphenating each space gives `#landing-without-unrelated-checkout-teardown` and `#batch-issue-protocol--script-owned-record-for-queues-of-two-or-more`. `Plan:55,87,100` addresses all three live references at `SKILL.md:52,413,444`. The cross-skill destinations remain the headings at `SKILL.md:58,193` (`skills/4-occasional/vendor-stack/SKILL.md:87`, `skills/3-weekly/merge-cleanup-deep/SKILL.md:84,197`). External copies remain untraced.

5. [Pass] As a design, `Plan:96-99,106-110` rejects the unchanged candidate by body replay and count, the missing mapping by section membership, and the punctuation-only mutation at `SKILL.md:569` by byte comparison. The independent line 318 comparison guards the reminder. The checker and red-control logs were not seeded, so the reported executions are Producer evidence.

   [Should] Make the pinned-base contract explicit in both checks.
   - Observed input: `Plan:43` identifies base `012a5e6e3`, and `Plan:109` describes testing a nonexistent base argument, but `Plan:97` specifies extraction from `origin/development:<path>` regardless of the shown `<base>` argument. A moving branch and the reviewed commit are different inputs to the recipe.
   - Affected scope: The reference body for exact edit replay, line 318, and the provenance grouping in `Plan:97-99`.
   - Falsifier: The implementation record shows both checkers use the same reviewed commit ID (or an explicitly re-reviewed replacement), and an invalid base argument exits nonzero before either comparison. Write that invocation in the ordered list.

6. [Pass] `Plan:66,74` resolves the CLI grouping and preserves a single table. The fenced examples at `SKILL.md:741,744,747` belong to `CLI Usage` at 672; the retirement references at 687-700 belong to 674. A final heading after `SKILL.md:776` leaves both existing extraction boundaries intact (`test/gh534_phase_c_tests.py:585,905`). The template fidelity claim now covers only `SKILL.md:611-612` and `skills/2-daily/merge-cleanup/scripts/batch_record.py:35-36`. The two manual checks serve this migration without adding a suite.

7. [Should] Keep the focused suites and smoke before final QA, and put qualification and push after approval.
   - Observed input: `printf '%s\n' skills/2-daily/merge-cleanup/SKILL.md | bash utils/ci-route.sh pull_request` exited 0 and printed `docs_only=true`, `full_required=true`, `route=full`, `tier=3` (`utils/ci-route.sh:333-338`). `Plan:28,101-104` gives the worker the qualification/push step and assigns final QA to the parent afterward. `skills/1-hourly/start-task/SKILL.md:318-329,380-388` requires the qualification/push to use the exact already-approved commit.
   - Affected scope: First push under the protected Markdown route. The consumer read and driver section lookup at `Plan:103` satisfy the doc smoke intent (`skills/1-hourly/start-task/SKILL.md:331-352`). [Unverified — needs clone run] for the focused suites and final hook.
   - Falsifier: The ordered list and owner handoff have smoke and focused receipts ready for final relay QA, then slot `ci-local.sh --fast` and the hook-running push after approval of that exact SHA in the disposable qualification clone. Record the approved SHA and gate receipt.

Handoff: Producer (claude-a), resolve the line 322 disposition, baseline invocation, and qualification order before Round 3.

### Producer · Round 2 dispositions (claude-a)

Plan revised again (committed with this block). Round 3 is the last allowed round.

1. [Pass] Recon — no change.
2. [Blocker] Line 322 — Implemented: the edit is now a pure deletion, `GH-1470 also names the **conflict hubs**` → `also names the **conflict hubs**`. The sentence reads as the forecast bullet list's continuation; adding `it` would be a wording edit, so it is not made (the plan says the operator can order it). The grammar-repair exception is gone: the only non-deletion edits are the three in-file anchors. Counts unchanged: tags 88 → 2, regex matches 92 → 6, 81 edits, 21 rows.
3. [Pass] Line 531 and baseline — no change.
4. [Pass] Anchors — no change.
5. [Pass/Should] Check design and pinned base — Implemented: `check.py` and `provcheck.py` both take the reviewed commit `012a5e6e3cbd4002316b0869ba614c8b3631bd0c` (not `origin/development`) and exit nonzero before any comparison when the base cannot be extracted. Invocations are written in plan steps 2 and 3. Run on scratch copies: both pass on the pinned commit; with base `0000000` both print `FAIL cannot extract base` and exit 1.
6. [Pass] Grouping — no change.
7. [Should] Qualification order — Modified. Plan steps now run suites (6), smoke (7) and the manual-check record (8) first; qualification and push are last (9). The push is placed there because the operator's brief for this sub-session (2026-11-28) directs "push the task branch, do NOT open the PR, then stop: the parent does final QA". Step 9 says so, uses the exact committed SHA in a disposable clone, and states that the pushed SHA is not claimed to be the final approved one; the parent re-qualifies any revision its final QA changes.

Handing off to Reviewer (codex) for round 3.

### Reviewer · Round 3

**What this proposes**

Move the merge-cleanup runbook's inline issue references into one final table organized by section. Replay a fixed list of edits against a pinned base and use the checkers, existing suites, and a consumer smoke check to verify the implementation.

**How the existing system works, per this document**

The skill loads the Markdown directly, and the existing suites read its sections, literal phrases, and paths. The merge driver names a numbered heading and the batch record script emits a numbered comment that the runbook quotes.

**What it's not**

The non-goals exclude changes to the scripts, STANDALONE.md, and the test registry. This turn reviews the plan; implementation, qualification, and final implementation QA have their own evidence.

**source-backed**

swept file: yes

VERDICT: FAIL

Basis: The pinned-base design closes the Round 2 input finding. The exact edit for the conflict-hub bullet still leaves an incomplete sentence in a rule, and the checker contract does not explicitly allow its own planned history-sentence move. I reviewed the full seeded plan and runbook. The graph's 2026-11-26T04:31:47Z generation covers a separate checkout and lacks the seeded plan. The findings below use worktree source.

Plan is `PROJECT/2-WORKING/GH-1690-MERGE-CLEANUP-PROVENANCE-TABLE.md`. SKILL.md is `skills/2-daily/merge-cleanup/SKILL.md`.

1. [Pass] The Round 1 consumer sweep stands. Plan:47–58 includes both script-facing text constraints and the separate untagged Project merge policy pointer (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3131`, `skills/2-daily/merge-cleanup/scripts/batch_record.py:31–36`). The Phase C checks read heading prefixes, rule phrases, rows and CLI options (`test/gh534_phase_c_tests.py:585–608,902–953`). The suites remain [Unverified — needs clone run] for the eventual candidate.

2. [Blocker] Round 2's line 322 finding remains open.
   - Observed input: `sed -n '322s/GH-1470 //p' skills/2-daily/merge-cleanup/SKILL.md | cut -d: -f1` exited 0 and printed `- When conflicts exist, also names the **conflict hubs**`. The preceding bullet ends with a full stop (SKILL.md:321), so the new bullet's conditional clause has no subject for “names”. Plan:88,116 acknowledges the missing subject. A reader can infer it from context, but the edit fails the prior requirement for a readable standalone sentence in the rule.
   - Affected scope: Only the first sentence of the conflict-hub bullet at SKILL.md:322. The rule and its operational details are already in the runbook. The substitutions at SKILL.md:52,687 are now deletions, and Plan:82–83 justifies the two GH-1066 strings that scripts quote.
   - Falsifier: Show a citation-only deletion that leaves a complete sentence, or record the operator's decision to allow a one-subject repair. For the latter, use “When conflicts exist, the forecast also names the **conflict hubs**” with the remainder byte-identical, and allowlist that exact replacement. An explicit operator exception to retain the existing subject is also workable with the corresponding count update.

3. [Pass] The opening sentence at SKILL.md:531 is history. The following five lines contain the ownership and sweep behavior. Plan:90–92 preserves that behavior and identifies the mixed lines and issue subreferences that must survive. The count probe `rg -o '(#|GH-)[0-9]{3,4}' skills/2-daily/merge-cleanup/SKILL.md | wc -l` exited 0 and printed 92, consistent with Plan:41 and the earlier 71-matched-line sweep.

4. [Pass] The three in-file links at SKILL.md:52,413,444 require two new distinct fragments. Lowercasing the headings at 127,529, removing punctuation and hyphenating spaces gives `#landing-without-unrelated-checkout-teardown` and `#batch-issue-protocol--script-owned-record-for-queues-of-two-or-more` after the tag removal. Plan:55,87,100 covers them. The incoming links in `skills/4-occasional/vendor-stack/SKILL.md:87` and `skills/3-weekly/merge-cleanup-deep/SKILL.md:84,197` use the untagged headings at SKILL.md:58,193. External links remain untraced.

5. [Pass] Plan:97–99 pins both checks to the same full SHA. The exact replay, byte comparison at line 318, count and table-membership checks address the earlier unchanged-body, punctuation and missing-row cases (Plan:106–110). The scratch checkers and their runs are Producer evidence.

   [Should] Bring the replay allowlist into agreement with the history move.
   - Observed input: Plan:97(b) allows tag, tag-attached word, and connecting punctuation deletions, and names only the three anchor rewrites as exceptions. Its own expected edit at Plan:90 deletes the entire sentence “GH-1064 moved the record from caller prose into the script.” at SKILL.md:531. The words “moved the record from caller prose into the script” are a historical assertion, outside the listed kinds of citation material.
   - Affected scope: The acceptance check for the single line 531 move. Its literal written contract can refuse the intended candidate or prompt an overly broad interpretation of “tag-attached”.
   - Falsifier: Name that exact history-sentence deletion as a scoped replay exception and verify the same sentence appears in the Batch issue protocol row. The expected candidate passes, removing any adjacent words from “The script owns the batch record” fails, and dropping only the moved sentence from the table fails the manual comparison. Use the planned manual checks.

6. [Pass] The last section preserves the extraction boundaries (`test/gh534_phase_c_tests.py:585,905`, SKILL.md:776). Plan:74,98 accounts for the CLI/retirement grouping at SKILL.md:672,674,687–700,741–747, and the retained heading is included by the all-tags mapping rule (SKILL.md:294). Plan:53 limits the template match to SKILL.md:611–612. The earlier Phase 0 contradiction and template drift remain recorded at Plan:118–121. The runbook's broader “every executing run” and “Every PR is gated on the ledger” claims at SKILL.md:756,759 also need the retirement/standalone qualifications already stated at 139–145 and 50–52. Those are pre-existing wording issues for the same separate disposition.

7. [Pass] `printf '%s\n' skills/2-daily/merge-cleanup/SKILL.md | bash utils/ci-route.sh pull_request` exited 0 and reported `docs_only=true`, `full_required=true`, `route=full`, `tier=3` (`utils/ci-route.sh:333–338`). Plan:101–104 puts focused checks and the skill-entry smoke before qualification, and ties the full hook to the exact SHA. The plan attributes early branch publication to the operator's separate brief and reserves final QA and PR creation for the parent. The standard order in `skills/1-hourly/start-task/SKILL.md:318–329,380–388` still applies at the ready-PR boundary. The publication order is a scoped handoff on the plan's stated authorization, and the parent must review the actual published SHA before opening the PR. Gate outcomes remain [Unverified — needs clone run].

Handoff: Producer (claude-a), take the findings to the parent for disposition. Round 3 exhausted the review budget and the plan is escalated.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
