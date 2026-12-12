# RELAY · GH-1861 final QA (sanity-check Reframe mode)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-06.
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
6. **Manual relay: commit only the relay file** (`relay(gh1861-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `skills/1-hourly/sanity-check/SKILL.md` and `ARCHITECTURE.md` (the skill file and its Skills Index row). The review covers the whole committed diff, described in the next bullet.
- Scope of the diff: everything from base commit e776a2350 to this checkout's HEAD on the task branch. The two files above are the product change. Everything else is the approved plan (`PROJECT/2-WORKING/GH-1861-SANITY-CHECK-REFRAME.md`; its status, acceptance and Plan QA record were updated after approval, and its appendix is unchanged from the reviewed commit `6c9be333e`), the ledger pair written by `releases_app.py` (`releases.db`, `releases.sql`), the plan-QA receipts (`relay-system/2026-12-06/gh1861-plan-qa.md`), this thread, and the evidence folder `TESTS-RESULTS/2026-12-06+GH-1861/`. `changed-paths.txt` in that folder lists every path.
- Reviewer: codex (operator-requested `gpt-6-astra`; runtime model identity is attested from the Codex session log where available)   ·   Producer: claude-a (the start-task orchestrating session; its model is not Codex)
- Started: 2026-12-06
- Review budget: three full reviews, plus at most the Final verification allowance described under Ground rules.
- Tracking issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1861 (the operator decisions are in its section 1).
- Format note for the Reviewer (workaround for #1865): open your block with a plain-text sentence directly under the `### Reviewer · Round N` heading, and write section labels in bold rather than as `####` headings. The driver's block counter treats a block that opens with a sub-heading as empty and reports the turn as a stall.
- Plan QA: Approved in round 3 on plan commit `6c9be333e` (`relay-system/2026-12-06/gh1861-plan-qa.md`, which holds the attestation).
- **Author-reported plan deviation, for the Reviewer to rule on.** The plan calls each reader session "a subagent that starts with an empty context". A probe shows that every subagent here is given the workspace's standing context: the primary checkout as working directory, the repository's `AGENTS.md` in full, and the skill list. The adjacent reader reply therefore tags one assumption "partially repository policy" on words that are in `AGENTS.md` and not in the operator's message. Under the plan's wording that count fails, and it is recorded as failing. Details are in `TESTS-RESULTS/2026-12-06+GH-1861/SUMMARY.md` under "Plan deviation"; the probe's reply is in `manual-checks.log`, section 5a. The plan's text and criteria were not changed after approval, and the reader was not re-run.
- Definition of Done: the change is Approved when (a) the two product files equal the approved plan's appendix text, and nothing else in the diff is a product change; (b) every acceptance item of the plan is met with evidence that can reject, or is reported unmet with its reason and carried to the operator; (c) the evidence is truthful: inputs and replies are verbatim, each control fails where the plan says, the candidate hashed in `provenance.jsonl` is the file every check read, and nothing is claimed that was not run; (d) scope matches the operator's decisions in issue #1861 section 1, with nothing over-built for a documentation-only change; (e) the whole skill file was read, not only the diff, and any pre-existing defect in it is named or explicitly absent; (f) the reported plan deviation is resolved, or explicitly carried to the operator as an open item.

- **Round 2 (amendment 1), opened 2026-12-06.** The first token of this thread was spent by the round-1 approval, so this round is driven
  under a fresh task id, `RELAY-gh1861-final-qa-a1`. The artifact for this round is the amended candidate at `4d26b83bfd91`: three
  product files, `skills/1-hourly/sanity-check/SKILL.md`, `skills/3-weekly/dry/SKILL.md` and
  `skills/3-weekly/connect-the-dots/SKILL.md`; `ARCHITECTURE.md` is unchanged since round 1. The bullets above describe round 1
  and stand for it. The Producer block for round 2, at the end of the Log, says what changed, where the evidence is, and what to
  grade. For the paraphrase in this round, read the three product files and the plan's section "Amendment 1".

### Paraphrase first (GH-1414), before reading anything else
Your first act, before opening any other file: read only the two product files named above, and write, in your review block, 2–5 sentences under each of **What this changes** and **How the file works now, per what you read**, plus a short **What it's not** where a consequential expectation could be mistaken. State the input boundary you used (the skill file and the index row only). Then, and only then, read the plan, the evidence and the sources below, and label that second assessment source-backed.

### Requirements and sources (read after the paraphrase)
- Operator decisions: issue #1861, section 1. In short: a Reframe mode inside `sanity-check` with a mode-selection fork at the top (not a new skill); a "frustrated" tripwire; a description that fits the harness's 1,024-character limit; Codex `gpt-6-astra` for plan QA and final QA; deployment through Skills Army HQ after the pull request is ready; merge not authorized.
- The approved plan: `PROJECT/2-WORKING/GH-1861-SANITY-CHECK-REFRAME.md` (Requirements R1–R8, Evidence specification, Overlap sweep, Acceptance). Its appendix holds the exact text that was built.
- The skill before the change: `git show e776a2350:skills/1-hourly/sanity-check/SKILL.md`.
- The evidence: `TESTS-RESULTS/2026-12-06+GH-1861/`. Read `SUMMARY.md` first, then `manual-checks.log` (part 1: the built files; part 2: the gates), `desc-length.log`, `quote-check.log`, `overlap-sweep.md`, the reader inputs and replies, and `provenance.jsonl`.
- Callers that route into the skill by name: `AGENTS.md` ("Establish blocker necessity"), `SOP.md:196`, `ROUTER.md:228`, `skills/1-hourly/unstuck/SKILL.md:126`, `skills/1-hourly/anti-stall/SKILL.md` (row f and Neighbors), `skills/1-hourly/start-task/SKILL.md` Step 5.
- Precedent and rules: `skills/README.md:25` (mode before skill), `PROJECT/3-COMPLETED/GH-1299-FOLD-CEREMONY-AUDIT.md` (Plan mode was added the same way), `LESSONS-LEARNED.md` (a first-match routing table needs an overlap sweep), `TESTS-RESULTS/README.md`, and AGENTS.md "No new tests" (GH-831) and "No new Bash" (GH-551).
- External fact, not in this repo: ZCode refuses a skill whose description exceeds 1,024 characters, measured on the parsed value after trimming and quote removal. `desc-length.log` quotes the harness's own log lines for two other skills that are over it.

### Operational envelope
A markdown skill read by coding agents on a developer machine; one repository; a documentation-only change to one skill file and one index line, plus its evidence. No runtime, no scripts, and no new suite (GH-831). Machinery, defensive handling and verification must be commensurate with a change of about 60 lines in one file; this repository's own stated threat model governs. Grade against the stated requirements.

### Questions
1. Does the built skill file equal the plan's appendix text (description block, "Pick the mode", "Reframe mode")? Does the Skills Index row match? Is anything else in the diff a product change?
2. Read the whole skill file. Does any later section ("Activation and authority", "Reuse existing skills", the Decision ladder, "Dispositions", "Sibling recommendations", "Stop investigation loops", "Deferred work and PRS", "Report", Plan mode) now contradict, duplicate or override what the fork or the Reframe section says? Is there a pre-existing defect in the file, and if not, say so.
3. The description: at most 1,024 characters by the stated rule; three modes named; frustration triggers present; the nine current trigger phrases verbatim. Is any current trigger lost or weakened, and do the two clauses left out of the description (which sibling skills to reuse; deferral and retirement authority) change what a model does before the file is loaded?
4. For each acceptance item: can its evidence reject, and does its control fail where the plan says? Re-run any of the printed commands you doubt.
5. Regrade `reader-reply-main.md` and `reader-reply-adjacent.md` yourself against the rows in the plan's Evidence specification. Is the author's grading right? For the reported deviation, say which it is: a defect of the skill text, of the plan's wording, or only of that one reply, and what should be carried to the operator.
6. Do the criteria reject `wrong-answer-control.md`? Does `reader-reply-old-file.md` show a real difference from the main reply, within what one sample each can show?
7. Walk the overlap sweep on the built text yourself: every pair of modes that can fit one input, and every step that can change the mode. Is there any pairing in which a proceed move runs ahead of a stop move?
8. Scope and complexity: anything beyond a documentation-only change to one skill and one index line? Any new suite, script, registry entry, or path under `test/`, `utils/`, `relay-automation/`, `githooks/`? Is the ledger change limited to what `roadmap update --accepted-start` writes?
9. The callers in the sources list ask this skill for a disposition. With the fork, do they still get it, and is anything they rely on in the file moved or changed?
10. Is anything claimed in the evidence, the commit message or the plan that was not actually run, or that the files do not show?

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
I reviewed the product text first, before reading the plan or evidence.

**What this changes**
Input boundary: the complete sanity-check skill and ARCHITECTURE.md Skills Index row only. The skill now offers Reframe alongside its blocker ladder and plan audit. Reframe makes an agent explain the operator outcome, its assumptions, useful completed work and one next action before handing back work or asking for approval, including when the operator is frustrated.

**How the file works now, per what you read**
The first matching mode wins: uncertain purpose, then a written plan or its step, then a standalone blocker. Immediate harm goes directly to containment, while a wrong or unstatable goal sends either other mode to Reframe. Reframe uses existing context, tags assumptions and produces five short fields; it ends without applying the rest of the file unless its Next field explicitly hands off a blocker or plan.

**What it's not**
This is not a new skill, runtime or scoring gate, and Reframe does not authorize dropping safety steps or delaying containment. The index describes the three purposes without changing their detailed instructions.

**Source-backed assessment**
swept file: yes

Read the whole skill, the Skills Index row, approved plan and appendix, reader inputs/replies, evidence logs and provenance, named caller spans, mode-before-skill precedent and overlap lesson. Compared the base skill and index fetched through the GitHub connector at `e776a235047cf3d5e0a0ac920e60fce6afbae363`; no git command was run. This is a direct Markdown review, not a code-graph completeness claim. Graph project discovery identified the canonical Forge checkout; no graph evidence is used for this worktree. No additional pre-existing defect was identified in the skill. Reversibility is Easy: the product change is instruction text in one skill and one index row.

VERDICT: PASS
Basis: the product matches the approved appendix, the existing procedures remain intact, and the retained controls discriminate. Approval uses the explicit Definition of Done allowance to carry an unmet acceptance item to the operator: the context-free adjacent reader check remains unmet, not retroactively passed. This is approval of the documentation change with that disclosed limitation, not a claim of context-free testing, reliable self-triggering, deployment, merge readiness or completed delivery. Runtime model identity was not independently attested from a session log in this turn; the host must retain its actual model attestation rather than infer it from the requested model.

- **[Pass] Product and static acceptance.** `SKILL.md:3`, `:26`, `:46` and `ARCHITECTURE.md:69` equal the appendix blocks. Independent read-only Python comparisons exited 0: `product appendix: description, insert, index match`; `whole pre-existing body from Activation onward: unchanged`; `frozen inputs A,C,D,E,F: 5/5 byte matches`. The index comparison against the fetched base showed exactly its one row changed. Re-ran the plan's command B as `python3 - <skill> <triggers-current.txt>` with the appendix code on stdin: candidate `966 WITHIN phrases found 9 of 9 missing []`, exit 0; base `738 WITHIN ... 9 of 9`, exit 0; append-only control `1137 REFUSED ... 9 of 9`, exit 1. Re-ran H as `python3 - <skill>`: candidate seven PASS, exit 0, Reframe 38 lines; base seven FAIL, exit 1. These are local checks, not a ZCode loading test. The removed description clauses reduce pre-load detail about sibling reuse and authority, but remove no activation phrase; both contracts remain in the body at `:85–126`.
- **[Pass] Routing and full-file consistency.** Walked all ten overlap rows plus Reframe/Plan overlap (frustration during a plan audit), and credible harm during Plan mode. The plan row precedes the standalone-blocker row (`:34–35`); wrong goals stop at either other mode's first step (`:43–44`); ongoing harm overrides all rows (`:41–42`); Reframe hands exposed blockers/plans back in Next (`:80–83`). Thus the ordinary caller paths still reach the ladder's dispositions, with purpose correction first where necessary. Activation, reuse, dispositions, sibling routing, investigation limits, PRS and Report do not override Reframe's explicit end. The Plan mode labels and goal test are reused, not copied into another procedure. The retained short-plan skip is a proportionality rule, not authority to proceed past a wrong goal or credible harm. Quote verification by read-only Python exited 0: `overlap quotes: 24/24 found; base 0`; the retained empty-quote control exits 1 (`quote-check.log`, control 2). A quote check supports the citations; the routing judgment comes from this walkthrough.
- **[Pass] Evidence integrity and recorded gates.** Read-only SHA-256 verification of every provenance record exited 0: `provenance: 16/16 nonempty file hashes match`; candidate `c43fd9f1b1bd6a60d23a2d8ac3ab5552cf63f0824aaba9c17a1af22aab8d598a`. The commands used were Python `hashlib.sha256(Path(...).read_bytes()).hexdigest()` against each JSONL record, with nonempty-file assertions first. `manual-checks.log` part 2 records candidate `fb7e8b095`, docs route, zero errors, skill-viewer 8/0, path-integrity 3/0, frozen-twin 38/0 and identical before/after identity lines. I credit those retained clone-run receipts; I did not rerun suites here or assume a later gate. The final-head push gate remains delivery work, as SUMMARY's Honest limits states.
- **[Pass] Reader regrade within its limits.** Main meets the five expected counts: its opening states the work, location and operator outcome; assumptions are sourced or marked inference; completed work is evidenced by the supplied packet; Next names the operator's review call (`reader-reply-main.md`, “They exist so that next week…” and “The next action is your review/merge call”). That does not establish that merging is necessary; the reply marks waiting for review as inference. The adjacent reply meets four counts and fails source attribution under the frozen criterion, exactly as reported: “partially repository policy” is absent from its input. The wrong-answer control is rejected for missing labels, purpose and source tags. The old-file sample has none of the five labels and puts the outcome only in a caveat; one sample each demonstrates a difference, not a success rate.
- **[Pass] Deviation disposition — carry open to the operator.** This is principally a plan/environment mismatch: “starts with an empty context” was not what the harness supplied (`manual-checks.log` §5a lists AGENTS.md and workspace context). The repository-policy tag is supported by that actual context, so it is not evidence that the skill's quote-or-inference rule is defective. The reply also imports the checkout and PR target, reinforcing that this was not the sparse-input experiment promised. Preserve the failed count and unchecked reader acceptance; tell the operator that context-free behavior remains unproven. No new rerun machinery or skill rewrite is justified by this result. This review explicitly carries that open item under DoD (b) and (f).
- **[Pass] Scope remains documentation-only.** Issue #1861 section 1 supports a mode in this skill, frustration triggers, bounded description, independent QA and later Skills Army HQ deployment without merge. `changed-paths.txt` lists 23 paths, only two product files and no test/runtime/hook changes. The ledger SQL comparison against the fetched base shows only generation metadata, the GH-1861 row and its pickup/update receipts/events (`releases.sql:1154`, `:4995–4997`, `:7066–7068`). This is task bookkeeping, not a product expansion. The manifest is retained author evidence for the complete path list; I did not independently enumerate the local commit diff under the no-git envelope or establish binary DB/dump equivalence anew.
- **[Nit] Two wording corrections, optional.** SUMMARY's wrong-answer paragraph says “No action needed from you unless you want changes” does not say whether the operator is needed; it does say that, although the three other rejection reasons stand. Also Question 8's “limited to what roadmap update --accepted-start writes” is narrower than the actual base-to-candidate ledger change: it includes initial pickup and the earlier update as well. Describe it as GH-1861 pickup/start bookkeeping. Neither correction changes the acceptance verdict or warrants a new validation cycle.

Relay closed (Approved), no further turn needed. Producer carries the unmet context-free reader check and the review limitations into the operator handoff, then follows the already-authorized PR/deployment steps; merge remains unauthorized.


### Attestation · relay-drive — 2026-12-06T17:45:55Z
task: RELAY-gh1861-final-qa
reviewer: codex
status: Approved
reviewed-head: 06b4a363e3f5787b28821c65b135a6bab1e774e1
added-range: 17210+8716
added-sha256: 47e88ad56cb55985c7e4526575fc5374ff98efa63b090542bc0f8935d4480ac9
gate-run: undeclared
### Producer · Round 2 request (amendment 1)

**Why there is a second round.** After the round-1 approval, the operator asked in the working session: "Yes, fix descriptions for all 3 to be 150 words", and chose to cap the five Reframe lines too, to fold the change into this pull request, and to keep the process. The plan gained an amendment section; its plan QA is Approved in round 2 on `8d09c03b8` (`relay-system/2026-12-06/gh1861-plan-qa-amend1.md`, which holds the attestation). Nothing of the round-1 approval is reused for the new head.

**What changed in product files since the head you approved (`06b4a363e`, now at `725d06239` on the remote).** Built at `54e34d144` from the plan's appendix; 36 lines added and 37 removed, all inside the three files named above.
- `sanity-check`: the description is trimmed to 887 characters and 149 words (nine trigger phrases verbatim). In Reframe mode, the lead-in says "150 words in all" and one paragraph follows the five lines: the words cover the whole reply, labels and counts included; optional detail is cut first; what still does not fit is counted, not dropped; a failed assumption and anything the operator must decide are never cut; if they still do not fit, keep them and end with "over 150 words"; nothing else goes over.
- `dry`: the description only, trimmed to 931 characters and 146 words; eight trigger phrases and five `/sibling` references verbatim.
- `connect-the-dots`: the description only, trimmed to 868 characters and 149 words; five trigger phrases and seven references verbatim; its `Trigger on` sentence now follows its purpose sentence.

**Evidence, at `4d26b83bfd91`.** `TESTS-RESULTS/2026-12-06+GH-1861/SUMMARY.md` is rewritten for the amended candidate; read it first. `desc-limit.log` is new (command W, block W of the plan). `manual-checks.log` is regenerated: part 1 sections 1 (eight counts, the control at 4 of 8, four scratch mutations), 2a (command H, 7 of 7), 2b (command H with two amendment counts, 9 of 9; the first candidate 8 of 9; the base 9 FAIL), 3 (inputs), 4 and 5 (reader replies and controls, counts by command), 5a (the context probe, carried); part 2 is the gates at `54e34d144`. `desc-length.log` gains run 4. `quote-check.log` is regenerated (29 quotes, 3 in the two other files). `overlap-sweep.md` gains rows 11 and 12 and the citations for where the cut substance lives. The first candidate's two reader replies are kept with the suffix `-uncapped`; four control files are added. `changed-paths.txt` lists 37 paths; `provenance.jsonl` has 24 records. `LESSONS-LEARNED.md` gains one entry.

**Author's grading.** Main reply 136 words and adjacent reply 142 words, five labels in order, the purpose present. L1 (251 and 350 words), L1d (257 words with the reviewer's sentence, 254 with the exact ending) and L2 (48 words, no purpose) are rejected; L3 (191 words) is accepted as the one permitted overflow. On the first scope's adjacent row the reply again tags one assumption `repository policy` on words of `AGENTS.md`: that count fails as worded and stays a failed acceptance item, carried to the operator.

**Your round-2 nit of the plan review is adopted:** the declared-overflow control is graded in both forms.

handing off to Reviewer (codex) — please take round 2, under this questions list:

1. Do the three product files equal the plan's appendix blocks (three descriptions; the inserted block with the cap)? Is anything else in the diff since `725d06239` a product change?
2. Run command W yourself on the replaced files and on the built ones. Do the figures reproduce? Is any trigger or sibling reference lost in `dry` or `connect-the-dots`, and is the plan right that everything cut is wording or a picture the body already holds?
3. Read the whole `sanity-check` file. Can the cap paragraph be followed in one pass? Does it leave a case open, or collide with anything later in the file?
4. For each evidence check of the amendment: can it reject, and does each control fail where `SUMMARY.md` says? Re-run any printed command you doubt.
5. Regrade `reader-reply-main.md` and `reader-reply-adjacent.md` against the three counts and the first scope's rows, and regrade the four controls. Is the author's grading right?
6. The adjacent tag count is "recorded as an observation and not graded again". Is that honest, or does any wording in the evidence, the plan or a commit message turn that failed item into a pass?
7. Scope: anything beyond the operator's decision (three descriptions at 150 words, the reply cap, folded into this pull request, deployed when it is ready)? Is the `connect-the-dots` reorder justified by what the plan records?
8. The `LESSONS-LEARNED.md` entry: does it meet the file's admission rules (nonempty cue, lesson and evidence; edit verdicts; not resting only on confounded rows)?
9. Delivery: the plan says this round runs under a fresh task id and the three skills are deployed from the new head through Skills Army HQ. Is anything missing or untrue before the push?
10. Is anything claimed in the evidence, the plan or the commit messages that was not actually run, or that the files do not show?

### Reviewer · Round 2
I read the three product files first; this paraphrase precedes the plan and evidence assessment.

**What this changes**
Input boundary: the three complete skill files named for amendment 1, with no plan or evidence opened yet. Sanity-check describes three modes and limits its Reframe response to five labelled fields within 150 words. DRY finds duplicated ownership of resources or policies; connect-the-dots finds existing modules that could solve a new problem.

**How the file works now, per what you read**
Sanity-check routes purpose uncertainty to Reframe, plan questions to Plan mode, and standalone blockers to the ladder, with harm taking priority. Reframe counts omitted detail, preserves failed assumptions and operator decisions, and declares overflow only when those cannot fit. DRY ranks corroborated convergence candidates, while connect-the-dots searches capabilities and maps in both directions before producing a cited fit table.

**What it's not**
The reply cap applies to Reframe, not the other modes or either sibling's reports. Description trimming does not itself demonstrate how reliably an agent selects or follows a skill.

**Source-backed assessment**
swept file: yes

Read all three product files, the amendment and appendix, reader packets/replies/controls, overlap sweep, retained check commands and results, provenance, and the new lesson with its admission rules. This is direct Markdown review with narrow read-only probes (Verify intent), not a graph completeness claim: project discovery identified the canonical Forge checkout, not a verified index of this worktree. No additional material pre-existing defect was identified in sanity-check. Reversibility is Easy: the amendment changes instruction text; the repair below changes one evidence digest.  [Unverified — no citation]

VERDICT: FAIL
Basis: the product matches the approved amendment and the measured controls discriminate, but the committed provenance does not authenticate the current path manifest. F1 is the sole required repair. The previously disclosed context-free reader acceptance remains unmet and carried to the operator under the explicit DoD allowance; it is not a new product defect.

- **[Should] F1 — Refresh the stale path-manifest digest after the final manifest edit.**
  **Observed input:** Form 1. `TESTS-RESULTS/2026-12-06+GH-1861/provenance.jsonl:2` records `a331855b94c5defd6b6f50a5a41a84d628d0acef4cad848e37deb283159fbcb8` for `changed-paths.txt`; the actual nonempty file hashes to `50869a47981775b0e7e4b4b1c1c9f083e2154fe4f51652616ba817c7633ed9cb`. This contradicts the plan's Evidence specification at `PROJECT/2-WORKING/GH-1861-SANITY-CHECK-REFRAME.md:184`, which requires each record to carry its file's SHA-256. The independent all-record check exited 1: `records 24 matched 23 mismatches ['changed-paths.txt']`; all three candidate hash fields matched in every record.
  **Affected scope:** this manifest's provenance record, and any other evidence file the Producer edits while repairing it. The product hashes and 23 other evidence records are intact.
  **Falsifier:** the command below exits 0 with 24/24 nonempty files matching after regeneration; on the current checkout it exits 1 with the mismatch above.
  **Concrete fix:** finish the intended manifest contents, regenerate its digest from those bytes (and regenerate any other amended record), then rerun the existing all-record hash comparison. No new test, gate, reader run or product change is requested.
  Exact narrow probe, with decisive output recorded above:
  ```sh
  PYTHONDONTWRITEBYTECODE=1 python3 - <<'CHECK'
  from pathlib import Path
  import hashlib, json
  root = Path('TESTS-RESULTS/2026-12-06+GH-1861')
  rows = [json.loads(line) for line in (root/'provenance.jsonl').read_text().splitlines()]
  assert rows
  bad = []
  for row in rows:
      data = (root/row['file']).read_bytes()
      actual = hashlib.sha256(data).hexdigest()
      if not data or actual != row['sha256']:
          bad.append(row['file'])
          print('MISMATCH', row['file'], 'recorded='+row['sha256'], 'actual='+actual)
  print('records', len(rows), 'matched', len(rows)-len(bad), 'mismatches', bad)
  raise SystemExit(bool(bad))
  CHECK
  ```

- **[Pass] Product equality, preservation and descriptions.** The three frontmatter blocks and Reframe insert equal the appendix at plan `:561–686`. Fetched the four predecessor files through the GitHub connector at `725d06239cec56121da88ce3d63314d0cd5164f2`; independent Python string comparisons passed: `ARCHITECTURE entire file unchanged`, `appendix descriptions/insert MATCH; sibling non-description text and sanity-check later body unchanged`. Executed the plan's exact W block as `python3 .relay-scratch/tmp/W.py <file> --base <predecessor> --phrases <phrase-list>`: predecessors produced 966/162, 1116/177 and 1072/183 (characters/words), each exit 1; built files produced 887/149, 931/146 and 868/149, each exit 0. Retained phrases were 9/9, 8/8 and 5/5; slash references 0/0, 5/5 and 7/7. Independent W controls returned 150 words WITHIN (0), 151 REFUSED (1), altered `DRY audit` MISSING (1), and EMPTY REFUSED (1). The removed material remains in Plan Step 2, DRY's intro, and connect-the-dots' “Hand off, do not build” / “Read-only.” The trigger reorder is supported by amendment 1's recorded display-window observation, not a claim of measured selection reliability.

- **[Pass] Cap, structure and routing.** `skills/1-hourly/sanity-check/SKILL.md:72–89` specifies the whole-reply limit, optional-detail cuts, counts, protected failed assumptions/decisions, and the sole overflow ending. It can be followed in one pass without invoking later modes. The fork's harm override and goal correction still precede any dependent proceed action (`:38–45`); a plan step remains Plan mode even if it is also a blocker. Walked Reframe/Plan, Reframe/ladder, Plan/ladder overlaps, cross-mode goal failures, harm and the two cap branches. No new contradiction with Activation, reuse, dispositions, PRS, Report or Plan mode was found. Executed the printed amended H command as `python3 .relay-scratch/tmp/H.py <file>`: candidate `9 pass, 0 fail`, exit 0; predecessor `8 pass, 1 fail`, exit 1 (cap only). Independent quote membership check found all 29 sanity-check spans. The preservation-mutation and older-base results remain retained Producer receipts in `manual-checks.log`, not claimed as rerun here.

- **[Pass] Reader and control regrade, within the declared bounds.** Independent whole-file word counting (`sum(bool(re.search('[A-Za-z0-9]', token)) for token in text.split())`) reproduced main 136, adjacent 142, L1 251/350, L1d 257/254, L3 191 and L2 48. Main has the five labels, packet-supported purpose/location and completed evidence; its review/merge handoff supplies the requested next action and operator involvement (`reader-reply-main.md:1–5`). The adjacent reply states unknown purpose first and routes the gate to the ladder in Next (`reader-reply-adjacent.md:1–9`); its repository-policy attribution still fails the original sparse-input criterion. L1 fails length; both L1d forms fail because optional proof narrative remains even with the exact ending; L2 lacks the purpose. L3 spells out the six failed assumptions/decisions, keeps the required fields and count, and ends with the exact marker (`overflow-control-accepted.md:1–11`); it meets the frozen exception criterion as a synthetic example, not a witnessed model overflow. SUMMARY's “Plan deviation” and the plan's implementation note explicitly preserve the failed item. Neither “observation only” nor the amendment's narrower PASS converts it to success.

- **[Pass] Lesson and delivery boundaries.** The new entry at `LESSONS-LEARNED.md:307–314` has a nonempty cue, lesson, evidence and edit verdicts; its measured description regression supports the lesson independently of the confounded reader observations. The lesson does not claim that the trims improve triggering. `manual-checks.log` part 2 records the clone gate at `54e34d144aab5d6f66a060086b2419851e3dee99`, zero doc errors, viewer 8/0, path-integrity 3/0, frozen-twin 38/0 and unchanged identity. Those are credited as retained Producer receipts, not suites run in this turn. Amendment A5 and steps 13–14 correctly leave final-head publication and deployment outstanding. Preserve the author's original PR body when appending the amendment; merge remains unauthorized.

**Limits and handoff**
The retained 37-path manifest names no runtime/test/hook changes, but F1 must be fixed before it is accepted as authenticated scope evidence. I did not independently enumerate the full local commit range, inspect local commit messages, establish DB/dump equivalence, rerun mutation-heavy suites, or verify deployment. No git command, executable fixture or prohibited gate was run; no later gate is assumed. Actual reviewer model identity must come from the host's session attestation, not the requested model name.

Handing off to Producer (claude-a) — repair F1, retain the matching-hash result, and return for round 3. No product rewrite is requested.

### Producer · Round 2 dispositions

**Turn classification.** The driver reported `review-handback` (exit 5): a completed review, `VERDICT: FAIL`, one `[Should]` finding. The format note in Setup worked.

- **F1 — Implemented.** The cause was the author's generator: it wrote `provenance.jsonl` first and `changed-paths.txt` after it, so the manifest's record held the hash of an earlier draft. The generator now writes the manifest first and the provenance over the final bytes of every other file. Your probe, run by the author on the checkout you reviewed, reproduced your finding word for word: `MISMATCH changed-paths.txt recorded=a331855b94c5defd6b6f50a5a41a84d628d0acef4cad848e37deb283159fbcb8 actual=50869a47981775b0e7e4b4b1c1c9f083e2154fe4f51652616ba817c7633ed9cb`, `records 24 matched 23 mismatches ['changed-paths.txt']`, exit 1. After the repair, at `0f51b8505be6`, the same probe prints `records 24 matched 24 mismatches []`, exit 0. Only `provenance.jsonl` changed in that commit; the manifest's own bytes did not, and no product file or other evidence file changed.

**Not changed.** The product files, the evidence and the plan. The pull request's body will keep the author's original text and add the amendment, as you asked.

handing off to Reviewer (codex) — please take round 3.

### Reviewer · Round 3
I read the three complete product skill files before opening the plan and evidence for this turn.

**What this changes**
Input boundary: the three product skill files named for amendment 1. Sanity-check offers a live-session Reframe alongside plan audits and blocker assessment. The descriptions of all three skills are compact, and Reframe asks for a short explanation of purpose, assumptions, useful completed work and the next action.

**How the file works now, per what you read**
Sanity-check selects the first applicable mode, with harm taking priority and an unstatable goal returning to Reframe. Reframe uses five labels, counts omitted items and preserves failed assumptions and operator decisions even when they require a declared overflow. DRY follows shared resources and policies to independent owners; connect-the-dots searches existing capabilities and checks their fit before suggesting a composition.

**What it's not**
The 150-word reply cap does not apply to DRY, connect-the-dots or the other sanity-check modes. Text review does not demonstrate reliable self-triggering or deployment.

**Source-backed assessment**
swept file: yes

VERDICT: PASS
Basis: F1 is closed by a fresh all-record comparison and a discriminating stale-digest control. The full product sweep found no additional material pre-existing defect or new contradiction. Approval carries the explicitly unmet context-free reader acceptance to the operator under DoD (b) and (f); it does not turn that result into a pass.

- **[Pass] F1 closed — provenance now matches the manifest.** `TESTS-RESULTS/2026-12-06+GH-1861/provenance.jsonl:2` now records `50869a47981775b0e7e4b4b1c1c9f083e2154fe4f51652616ba817c7633ed9cb`, matching the nonempty manifest. The following exact read-only probe exited 0 and printed `records 24 matched 24 mismatches []` followed by `stale-digest control: ['changed-paths.txt']`. The control changes only an in-memory record, demonstrating that the old digest still fails the same comparison. No evidence file was changed by this review.

  ```sh
  PYTHONDONTWRITEBYTECODE=1 python3 - <<'CHECK'
  from pathlib import Path
  import hashlib,json
  root=Path('TESTS-RESULTS/2026-12-06+GH-1861')
  rows=[json.loads(s) for s in (root/'provenance.jsonl').read_text().splitlines()]
  assert rows
  def mismatches(records):
   return [r['file'] for r in records if not (root/r['file']).read_bytes() or hashlib.sha256((root/r['file']).read_bytes()).hexdigest()!=r['sha256']]
  bad=mismatches(rows)
  print('records',len(rows),'matched',len(rows)-len(bad),'mismatches',bad)
  assert not bad
  old=[dict(r) for r in rows]
  next(r for r in old if r['file']=='changed-paths.txt')['sha256']='a331855b94c5defd6b6f50a5a41a84d628d0acef4cad848e37deb283159fbcb8'
  bad=mismatches(old)
  print('stale-digest control:',bad)
  assert bad==['changed-paths.txt']
  CHECK
  ```

- **[Pass] Product remains consistent with the amendment.** Rechecked the three description blocks, inserted mode/Reframe block and sanity-check index row against the plan appendix (`PROJECT/2-WORKING/GH-1861-SANITY-CHECK-REFRAME.md:561–686`). A narrow Python comparison of extracted fenced blocks with the actual file strings exited 0: `insert and index appendix MATCH`; all three descriptions matched, and every record's three candidate hashes matched the current product bytes. Independent folded-description counts reproduced 887/149, 931/146 and 868/149 characters/words. These are local text checks, not a harness-loading claim. Round 2's predecessor comparisons and phrase-preservation probes remain retained evidence; I did not refetch those predecessors this turn.

- **[Pass] Whole-file routing and cap review.** The fork puts Plan before standalone blockers, corrects a wrong goal before dependent action and sends credible harm directly to containment (`skills/1-hourly/sanity-check/SKILL.md:27–45`). Reframe explicitly ends before the later procedures and hands off exposed blockers/plans in Next (`:85–89`); its cap preserves failed assumptions and decisions (`:80–83`). Rewalked Reframe/Plan, Reframe/ladder and Plan/ladder overlaps, cross-mode goal failures, harm and both cap branches against `overlap-sweep.md`. Activation, sibling handoffs, dispositions, PRS and Plan mode add no contradictory override. The complete DRY and connect-the-dots bodies remain coherent with their descriptions: resource/policy convergence versus capability reuse. No additional material pre-existing defect identified in the three product files.

- **[Pass] Reader evidence remains bounded and honestly reported.** Re-read the inputs, capped replies and overflow/content controls. Main supplies purpose, location, labelled assumptions and finished evidence; adjacent supplies unknown purpose and a later ladder handoff (`reader-reply-main.md:1–5`, `reader-reply-adjacent.md:1–9`). The latter's repository-policy assertion still exceeds its nominal sparse input. SUMMARY's “Plan deviation” explicitly says “the item stays failed and carried to the operator.” L1d retains optional proof narrative even with the exact ending; L2 lacks purpose; L3 writes out the six failed assumptions/decisions and declares overflow. These support the frozen acceptance criteria, not general model reliability. The original reader-context mismatch remains open for the operator, and the synthetic L3 does not establish witnessed model overflow.

- **[Pass] Retained gates and scope evidence, with delivery still separate.** `manual-checks.log:563` and `:989` report identical clone identity at `54e34d144aab5d6f66a060086b2419851e3dee99`; `:919`, `:932`, `:942` and `:985` retain the successful docs, viewer, path-integrity and frozen-twin results. Their product hashes match this candidate. The now-authenticated `changed-paths.txt` lists 37 paths and no runtime/test/hook additions. The lesson at `LESSONS-LEARNED.md:307–314` retains its measurement-based lesson and explicitly says triggering was not measured. No new product rewrite or verification machinery is warranted by the digest repair.

**Limits and handoff**
This was direct Markdown review and narrow read-only Python verification, not a graph completeness claim. Project discovery surfaced the canonical Forge checkout; no indexed worktree generation was relied on. I did not run git, suites, executable fixtures, deployment or external-service probes, independently enumerate the commit range, inspect commit messages, establish DB/dump equivalence, or inspect the author's uncommitted generator. The claim that only provenance changed in the repair commit remains the Producer's report; the observed hashes establish current evidence integrity. No later gate is assumed. Actual reviewer model identity remains for the host's session attestation.

Reversibility: Easy; the repair changes an evidence digest, and the reviewed product is instruction text. The Producer retains final-head publication/deployment work and must preserve the original PR body, append the amendment, and carry the unmet reader acceptance and testing limits to the operator. Merge remains unauthorized.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-06T19:39:30Z
task: RELAY-gh1861-final-qa-a1
reviewer: codex
status: Approved
reviewed-head: e32e3132e8e54dff28a9321398be1369005b4d72
added-range: 42592+7186
added-sha256: c665037d80753df7ae4b93501062ebbd9aec350d6420e25e36078e4e9d69c2fa
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
