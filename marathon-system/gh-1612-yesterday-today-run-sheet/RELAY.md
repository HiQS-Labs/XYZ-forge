# Marathon Phase gh-1612-yesterday-today-run-sheet
STATUS: Approved
NEXT: agy (Reviewer)

<!-- marathon-drive: task=MARATHON-GH-1612-YESTERDAY-TODAY-RUN-SHEET-TURN builder=codex reviewer=agy round-cap=9 -->

## Phase Brief

# Marathon preflight packet — gh-1612-yesterday-today-run-sheet

- Generated: 2026-12-04T02:38:47Z
- Mode: gh-bundle
- Sources: /Users/noelsaw/Documents/GH Repos/XYZ-forge-flywheel-ol19-exec/PROJECT/2-WORKING/GH-1612-YESTERDAY-TODAY-RUN-SHEET.md 
- Target root: /Users/noelsaw/Documents/GH Repos/XYZ-forge-flywheel-ol19-exec (marathon/gh-1785-landing-commit-message-closers-2026-12-03 @ 9f4335f61)
- Suggested branch: `marathon/gh-1612-yesterday-today-run-sheet-2026-12-04` (branch_ready=false — carve-out: risk=1/independent zone, proceed on the current branch without asking)
- Verdict: ready
- Source issue state: OPEN.
- Gate: `bash utils/pdda/pdda.sh run`

- Artifacts: skills/2-daily/yesterday-today/SKILL.md
- Suggested turn budget: none needed — ≈ 136 LOC across 1 artifact(s) fits the 900s default. Set `turn_timeout_s:` in this phase's MARATHON.yaml entry only to raise it; marathon.sh reads that field, and nothing reads a bare RELAY_TURN_TIMEOUT_S written into a packet.


This packet is the producer's output. The orchestrator launches the run; the planner does not
(GUIDING-PRINCIPLES.md §8).

## Acceptance criteria — the build is DONE when these hold
*Inlined verbatim from `/Users/noelsaw/Documents/GH Repos/XYZ-forge-flywheel-ol19-exec/PROJECT/2-WORKING/GH-1612-YESTERDAY-TODAY-RUN-SHEET.md` (its `## Acceptance` section, 4 criterion(a)). Continuation lines included; if a
criterion here reads as a fragment, that is the source text, not a truncation.*
*NOT verified, and NOT verifiable as things stand — issue #1612 has no '## Acceptance' section — nothing to copy from. This list exists only in the capture doc; reading the issue will not confirm it, because the issue states no criteria. Establish the criteria on the issue before treating anything below as the definition of done.*
- [x] A1 The skill's step 5a carries the six columns, gate rows first, the no-deploy "add nothing" rule, the baseline link, one bullet per lesson 1-7, plus step 7's clause and step 8 item 6; 30 added lines, 136 total, steps 1-9 keep their numbers. Observation: the diff itself.
- [x] A2 One smoke run from the consumer entry point on a fictional deploy-day ledger (`smoke-deploy-day.md`): one six-column sheet first, gate rows first, every incomplete gate's missing fields asked, the rehearsal matches the timed check, nothing published.
- [x] A3 One `rg` privacy check over the skill and the evidence folder: 0 matches.
- [ ] A4 Delivery: independent review approves the final artifact. Not met: final QA escalated at the cap, and the last two fixes were not re-reviewed, so the PR stays a draft.

## Scope lock — builder, do exactly this and nothing else
- Edit ONLY: `skills/2-daily/yesterday-today/SKILL.md` (plus the relay file). Any other edit is reverted and FAILS the turn.
- Do NOT run the full gate (`bash utils/pdda/pdda.sh run`) yourself — it can create files that trip containment and discard your turn. Verify with ONLY the specific test for the file(s) you changed; the harness runs the gate after your turn.
- Do NOT analyze the roadmap, file issues, or refactor adjacent code. Implement the acceptance criteria above — nothing more.

## Suggested marathon-drive.sh invocation

```bash
XYZ_HARNESS_CONTEXT=swarm XYZ_SESSION_ID=gh-1612-yesterday-today-run-sheet RELAY_WORKTREE_ISOLATION=1 relay-automation/marathon-drive.sh \
  --phase-brief <packet>/packet.md \
  --reviewer agy \
  --builder codex \
  --artifact skills/2-daily/yesterday-today/SKILL.md \
  --pre-advance-cmd 'bash utils/pdda/pdda.sh run' \
  --require-clean
```

## Files in this packet
- `run-candidate.json` — normalized run candidate (provenance + contract + checks)
- `freshness.json` — branch state + fix-still-required probes
- `readiness.json` — remediation readiness verdict
- `lane-plan.json` — Codex / agy / orchestrator lane assignment
- `marathon-invocation.txt` — the invocation hint above
- `marathon-invocation.json` — the same invocation as structured data (`swarm-preflight/marathon-invocation@1`, GH-280); supervisors consume this, never the shell text


---

▶ TAKE YOUR TURN (codex — BUILDER role)

You are the BUILDER for this phase. Read the phase brief above and implement it.
APPEND-ONLY FILE (GH-529 attestation): add your block at the END and never delete, reorder, or rewrite any existing content — the terminal attestation refuses the approval if any byte above your block changed, even a tidy-up.
1. Implement the brief by creating/editing the artifact file(s): skills/2-daily/yesterday-today/SKILL.md
2. Append a build block to this relay file: `### Round N · Builder · codex` summarizing what you did (files touched, key decisions).
   If a verification the brief asks for could not run (e.g. your sandbox denied a local service), put it on its own line: `unverified: <what> — <why>` (GH-1428).
3. Use this exact tick binary (run it from any directory): /Users/noelsaw/Documents/GH Repos/XYZ-forge-flywheel-ol19-exec/bin/tick
   - /Users/noelsaw/Documents/GH Repos/XYZ-forge-flywheel-ol19-exec/bin/tick claim MARATHON-GH-1612-YESTERDAY-TODAY-RUN-SHEET-TURN --agent codex --paths "marathon-system/gh-1612-yesterday-today-run-sheet/RELAY.md,skills/2-daily/yesterday-today/SKILL.md"
   - /Users/noelsaw/Documents/GH Repos/XYZ-forge-flywheel-ol19-exec/bin/tick ping MARATHON-GH-1612-YESTERDAY-TODAY-RUN-SHEET-TURN --agent codex
   - /Users/noelsaw/Documents/GH Repos/XYZ-forge-flywheel-ol19-exec/bin/tick release MARATHON-GH-1612-YESTERDAY-TODAY-RUN-SHEET-TURN --agent codex --to agy
4. Edit ONLY these paths: marathon-system/gh-1612-yesterday-today-run-sheet/RELAY.md and skills/2-daily/yesterday-today/SKILL.md. Do NOT run git. Do NOT touch any other file — the harness commits for you.
5. HAND OFF EXPLICITLY (GH-268): after releasing the token, end your turn by naming who acts next —
   "handing off to agy — agy, take your turn." A turn that ends without that line
   leaves a human guessing whether the relay is waiting on them or has stalled. Do this EVERY round,
   not just the first. ALSO, you MUST update the `NEXT:` line at the top of this file to exactly: `NEXT: agy (Reviewer)`

---

▶ TAKE YOUR TURN (agy — REVIEWER role)

You are the REVIEWER for this phase. Read the latest builder block above AND review the artifact file(s) on disk: skills/2-daily/yesterday-today/SKILL.md. REVIEW THE WHOLE FILE, NOT JUST THE DIFF (GH-268): a beta test had this loop reach 'Approved' in two rounds while an independent audit of the same branch found 20 issues (1 critical, 4 high) — every one of them in the pre-existing code the change sat on, which nobody had read. Pre-existing defects in a file you are touching are IN SCOPE; say so explicitly if you find none. DECLARE IT: your review block MUST contain a literal 'swept file: yes' or 'swept file: no' line — without it a reviewer that skipped the sweep is indistinguishable in the transcript from one that did it and found nothing, which is exactly how those 20 issues stayed invisible.
APPEND-ONLY FILE (GH-529 attestation): add your block at the END and never delete, reorder, or rewrite any existing content — the terminal attestation refuses the approval if any byte above your block changed, even a tidy-up.
1. Append a review block: `### Round N · Reviewer · agy` followed by your assessment.
2. If changes needed: add `**Verdict:** Changes requested`, update the `NEXT:` line to exactly `NEXT: codex (Builder)`, then: /Users/noelsaw/Documents/GH Repos/XYZ-forge-flywheel-ol19-exec/bin/tick release MARATHON-GH-1612-YESTERDAY-TODAY-RUN-SHEET-TURN --agent agy --to codex
3. If satisfied: add `**Verdict:** Approved`, set `STATUS: Approved`, then: /Users/noelsaw/Documents/GH Repos/XYZ-forge-flywheel-ol19-exec/bin/tick done MARATHON-GH-1612-YESTERDAY-TODAY-RUN-SHEET-TURN --agent agy
3a. GATE EVIDENCE (GH-1428): this phase's gate (`bash utils/pdda/pdda.sh run`) is not a focused file-only command, so it runs only in the harness after your turn — do NOT run it. Declare a literal `gate run: no — harness gate` line in your review block.
4. Use this exact tick binary (run it from any directory) for all token operations: /Users/noelsaw/Documents/GH Repos/XYZ-forge-flywheel-ol19-exec/bin/tick
   Edit ONLY marathon-system/gh-1612-yesterday-today-run-sheet/RELAY.md (your review block + STATUS). Do NOT edit the artifact yourself — request changes instead. Do NOT run git.
4b. TO VERIFY A FINDING, WRITE PROBE FILES OUTSIDE THE REPO — under $TMPDIR, never inside the
   working tree. Creating even one scratch file in the repo is an off-lane write: containment
   reverts it and FAILS YOUR WHOLE TURN, discarding the review you just did (GH-441). Observed
   2026-08-08: a reviewer found a real latent crash, wrote two probe files in-tree to demonstrate
   it, and lost the turn for doing so — the finding survived only because RELAY.md happens to be
   on your allowlist. `cp` what you need to "$TMPDIR/probe.$$/" and work there instead. Verifying
   is wanted; verifying in-tree is what costs you the turn.
4c. A finding that asks for a behaviour change is a generalization unless you can paste the concrete
   input — a row, a value, a `file:line` — that fails under the current code (GH-681). Every
   `[Blocker]` or `[Should]` requesting a behaviour change MUST carry `Observed input:`,
   `Affected scope:` and `Falsifier:` lines. `Observed input:` accepts two strict, non-speculative forms:
   (1) Form 1 (observed failure or concrete `fileA:line` vs `fileB:line` artifact contradiction), or
   (2) Form 2 (unrunnable runtime hazard trace, permitted ONLY when verification requires an external service,
   multi-process concurrency, or browser/container runtime forbidden here: hop-by-hop `file:line` trace plus
   an exact `Clone probe:` command/script for the Builder's disposable full clone).
   Default severity for an unexecuted Form 2 hazard is `[Should]`; a `[Blocker]` must cite an observed failure
   (Form 1), and an unexecuted Form 2 hazard stays `[Should]` until a probe reproduces it. Read the probe before
   running it — refuse any probe that reaches the network, credentials, or paths outside the disposable clone
   and record the refusal as `[Unverified — clone probe failed/unavailable]` — then any Form 2 finding remains
   pending probe verification until the Builder executes safe `Clone probe:` commands (reproduced → fix +
   before/after output; falsified → `Declined — falsified by clone probe: <cmd → exit + output>`;
   errored/refused/unavailable → stays OPEN as `[Unverified — clone probe failed/unavailable]`, blocking
   `STATUS: Approved` until re-run cleanly or escalated/parked).
   A finding from an earlier round stays open, and the verdict stays failing, until new evidence closes it.
   This includes earlier [Nit] findings; only a newly raised [Nit] on an Approved verdict remains optional.
   The falsifier names the fixture or data and its expected result.
   The Builder may disposition a request lacking these as `Declined — unproven generalization`.
5. HAND OFF EXPLICITLY (GH-268): end your turn by naming who acts next — "handing off to codex —
   codex, take your turn" when requesting changes, or "relay closed, no further turn needed" when
   approving. The beta report singled this out: the Reviewer turn did not tell the user to go back to the
   Producer, so the relay looked stalled when it was simply waiting. Do this EVERY round.


### Round 1 · Builder · codex

The original run sheet is already present. Applied the two fixes from the canonical GH-1612 follow-up and its approved plan QA. Step 5a gives today's cancellation or reschedule precedence over earlier plans and drops any prior sheet when a redraft has no deploy planned today.

Focused verification: the two wording probes failed on the baseline and passed on the candidate. The comparison confined the edits to step 5a's opening, retained steps 1–9, and counted 138 lines (cap 140). A manual walkthrough covered current and prior plans, cancellation, reschedule, cancellation on reread, two deploys with one cancelled, and no deploy. The original trigger allowed stale sheets in the conflicting-plan examples. The scoped privacy scan found zero matches across the skill and GH-1612 evidence folder, and detected both planted controls. Nothing was published.

unverified: fresh consumer-entry-point smoke — this turn used a manual walkthrough of the edited instructions and read the historical deploy-day smoke.
unverified: PDDA gate and final independent review — the harness runs the gate and agy reviews the candidate after handoff.

### Round 1 · Reviewer · agy

swept file: yes
gate run: no — harness gate

- [Pass] **F1 (cancellation/reschedule precedence):** `skills/2-daily/yesterday-today/SKILL.md:68-70` reads: `"Applies when yesterday's ledger, today's ledger or a linked deploy checklist plans a deploy today and today's ledger has not cancelled or moved it to another day. Otherwise add nothing (no section, question or note)."` Verified contiguous preflight probe match with `rg -n "has not cancelled or moved it|dropping any prior sheet" skills/2-daily/yesterday-today/SKILL.md` (exit 0, line 69). Matches `PROJECT/2-WORKING/GH-1612-YESTERDAY-TODAY-RUN-SHEET.md:146,153,166,174` and handles both single-deploy cancellation/reschedule and multi-deploy partial cancellation cleanly.
- [Pass] **F2 (recompute drops prior sheet):** `skills/2-daily/yesterday-today/SKILL.md:70-71` reads: `"The sheet is the first section of today's body, built from step 7's baseline and recomputed on a redraft, dropping any prior sheet if no deploy is planned today."` Verified contiguous preflight probe match at line 71 (exit 0). Aligns with step 7's baseline/redraft guard (`SKILL.md:103,108-111`) and step 8 item 6 (`SKILL.md:126`).
- [Pass] **F3 (surgical scope, line cap, authority boundary):** Only step 5a's opening sentences changed (baseline lines 68-70 at 136 lines -> candidate lines 68-72 at 138 lines; `wc -l skills/2-daily/yesterday-today/SKILL.md` exited 0 with `138`, within the 140-line cap). Steps 1-9 and 5a retain their exact headings and numbering (`SKILL.md:25,39,43,54,60,66,96,101,115,131`). Execution authority is unchanged and slightly narrowed: `"A ledger is a plan, not an approval"` (`SKILL.md:18`), `"the one write is the body edit in step 7"` (`SKILL.md:19-20`), `"no host read here"` (`SKILL.md:84`), and `"Read-only by default. The sheet is a plan, never an approval: any later server write needs the operator's explicit approval for that action, with backups made first."` (`SKILL.md:93-94`). Step 7's `"redraft, check again, or stop"` wording (`SKILL.md:110-111`) remains parked out of scope per `PROJECT/2-WORKING/GH-1612-YESTERDAY-TODAY-RUN-SHEET.md:149` and `relay-system/2026-12-04/gh1612-plan-qa.md:120`.
- [Pass] **Original A1–A3 / whole-file sweep (lines 1–138):** Swept the entire file. YAML frontmatter parses cleanly (`yaml.safe_load`: keys `['name', 'description', 'metadata']`, `name='yesterday-today'`, `SKILL.md:1-14`). Relative link `[daily-planner](../daily-planner/SKILL.md)` (`SKILL.md:20`) resolves to an existing file and accurately reflects `daily-planner/SKILL.md:152` conventions (`Daily Work Ledger — YYYY-MM-DD`, shared ledger timezone, lowest issue number wins, `temp/planner/*` writes). All six run-sheet columns, gate-before-support ordering, and lessons 1–7 remain intact (`SKILL.md:74-94`), along with step 7's sheet-first clause (`SKILL.md:108`) and step 8 item 6 (`SKILL.md:126`). Privacy scan (`rg -n -i` over `skills/2-daily/yesterday-today/SKILL.md` and `TESTS-RESULTS/2026-11-25+GH-1612/` for home/scratch paths, private domains/IPs, emails, and token/key prefixes) exited 1 (0 matches), while the planted red control in `$TMPDIR/planted.txt` (`/Users/example/secret`, `sk-ABC1234567890`) exited 0 with both lines matched. No pre-existing defects requiring changes were found in `skills/2-daily/yesterday-today/SKILL.md`.
- [Pass] **Unverified items & delivery note (A4 / F4):** The harness runs `bash utils/pdda/pdda.sh run` after this turn (not run here per step 3a). No new smoke file was added because this follow-up is scoped strictly to the two sentences in `SKILL.md` (`RELAY.md:37`, `PROJECT/2-WORKING/GH-1612-YESTERDAY-TODAY-RUN-SHEET.md:155`); `TESTS-RESULTS/2026-11-25+GH-1612/smoke-deploy-day.md` remains the historical deploy-day receipt. Note that `PROJECT/2-WORKING/GH-1612-YESTERDAY-TODAY-RUN-SHEET.md:156` (F4) mentions Codex review while this marathon phase assigns Codex as builder and agy as independent cross-model reviewer; this review satisfies independent cross-model QA for the phase.

**Verdict:** Approved

relay closed, no further turn needed

### Attestation · relay-drive — 2026-12-04T02:44:43Z
task: MARATHON-GH-1612-YESTERDAY-TODAY-RUN-SHEET-TURN
reviewer: agy
status: Approved
reviewed-head: 6b69dd73fb6dd6fb15f970505077b0aa7710ba95
added-range: 12849+4114
added-sha256: 8a8460dec51ded0027e1c0b31e549e7ef9fc5946fb245071f485a4ae74e69c57
config-sha256: e483a7a71a294500212b49dd50e919e0a460da023e0d3861722f70ff3cdf694c
gate-run: no
