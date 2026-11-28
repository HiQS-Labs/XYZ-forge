# RELAY · GH-1690 plan QA: merge-cleanup SKILL.md provenance table
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-28.
-->

NEXT: Reviewer
STATUS: Open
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

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
