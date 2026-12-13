# RELAY · GH-1904 Delivery 2 plan QA: --plan --publish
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
6. **Manual relay: commit only the relay file** (`relay(gh1904-d2-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1904-MERGE-PLAN-MODE.md`, section **Delivery 2: `--publish`** only (Delivery 1 above it is merged and not under review).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-12
- Definition of Done: the Delivery 2 plan is safe and small enough to build as written.

### Review brief

**Step 1 (paraphrase first).** From the Delivery 2 section alone, write 2–5 sentences each under **What this
proposes** and **How the existing system works, per this document**, and a short **What it's not**.

**Step 2 (source-backed).** Read `skills/2-daily/merge-cleanup/scripts/batch_record.py` (label, markers,
`create`, `update`), `merge_cleanup.py` (`build_plan`, `run_plan`, `_gh`, `_retry_call`, `group_proposal`,
the `--plan` dispatch), `merge_plan.py`, and `skills/2-daily/merge-prepare/SKILL.md`.

**Envelope.** An operator CLI run once a day on two repositories, writing one GitHub issue. Grade against
the plan and commensurate complexity; this repo forbids new test files and suites (GH-831). The operator
asked that reviews converge: raise only defects with a concrete input, not polish.

**Questions.**
1. Is any claim about the code wrong at the cited place?
2. Give a concrete input where `--publish` edits when nothing changed, misses a change, overwrites text
   outside the markers, creates a second issue, or edits the wrong one.
3. Is storing the snapshot inside the issue body sound (size, a human editing it, a malformed snapshot)?
4. For each row P1–P9, what makes a do-nothing implementation fail it? Name a row that cannot fail.
5. Is anything here more than needed, or is a requirement from #1904's Delivery 2 missing?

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

### Reviewer · Round 1

**What this proposes**

The daily command prints the plan and optionally maintains one labeled issue per repository. It compares a snapshot in the issue with today's queue, reports changes and replaces the managed block only on change. The caller maintains the surrounding sections (Delivery 2 lines 248–250, 279–309).

**How the existing system works, per this document**

Delivery 1 prints rows, pins and keyed proposals and already groups eligible PRs across verdicts. Batch records demonstrate labeled issues with a script-owned region. The old daily issues are handwritten and lack that identity (lines 256–260).

**What it's not**

No local history, per-run comments, automatic retirement of old plans or scheduler deployment (lines 270–274, 311–316).

swept file: yes
Scope: all of Delivery 2 as assigned. D2 below refers to GH-1904-MERGE-PLAN-MODE.md. No separate pre-existing defect found in that scope.

- [Blocker] Discovery contradicts P5. Observed input: the only open labeled issue #42 has body "ASK: keep" after both markers were deleted. D2:293–297 filters it out and creates another, whereas D2:302,330 require exit 2 naming #42. With only END missing, D2:300 can also return unchanged before validation. Affected scope: labeled results without a valid pair. Falsifier: P5 with either or both markers removed must name #42, exit 2 and log zero writes. Create only on a successful, complete, empty label result. Validate one ordered pair before comparing snapshots and refuse ambiguous bodies.
- [Blocker] A changed plan can retain stale pins. Observed input: #2 READY, #1 NOT READY, both direct, no groups. Add “depends on #1” to #2's description with both heads fixed. Hard dependencies affect pin selection independently of verdict (merge_cleanup.py:3705–3719,2746–2750, merge_plan.py:168–181,234–241). D2:280–285,300 compares identical snapshots and leaves #2 pinned. Even CI pending → failing leaves NOT READY unchanged (merge_plan.py:138–154). Affected scope: changed rendered facts under stable keys. Falsifier: replay that pair, expect one edit removing #2's pin, then zero on identical replay. Compare a stable digest of the mechanical document too, excluding publication date and delta, and report a facts change when needed.
- [Should] Avoid replaying creation. Observed input: D2:258,295–297 prescribe retry for every call. A create returning “connection reset” after recording #42 triggers a second create without lookup (merge_cleanup.py:197,223–234,248–264). Affected scope: ambiguous create failures. Falsifier: stub saves #42 then returns 1 with that stderr, expect one create total and rediscovery on rerun. Use single-shot create and surface uncertainty. Correct D2:258 to merge_cleanup.py:98–102,248–264. Keep retry logs on stderr during publication too, since log prints to stdout after restoration (merge_cleanup.py:261–262,556–557,3749–3758 vs D2:304).
- [Should] Protect the block boundary and correct its banner. Observed input: D2:287 embeds Delivery 1 verbatim. From the scripts directory, `python3 -B -c 'import merge_plan as m; print(m._cell("<!-- merge-plan:script:end -->"))'` → exit 0, output `<!-- merge-plan:script:end -->`. Titles survive unescaped and the first END would cut the block short under the cited pattern (merge_plan.py:220–227,236–237, batch_record.py:487–491). Affected scope: published Markdown containing reserved comments, including receipt text, and the unconditional “Nothing was written” banner. Falsifier: publish that title twice with a head move. Expect exactly one real pair, one snapshot, no stale suffix and no read-only claim in the issue. Escape reserved comments in generated content before wrapping and use publication-aware wording.
- [Should] Make caller writes conditional. Observed input: identical plans and identical rulings on consecutive days still get caller sections rewritten “each run” (D2:306–308 vs 248–249 and #1904 F6). Step 10 also re-fetches after rulings, so #2 ruled at A can be published at B (merge-prepare/SKILL.md:46–56,72–76,96–100). Affected scope: daily skill runs. Falsifier: identical replay produces zero writes including caller edits, and A → B never attaches A's ruling to B. Run publication once at step 3, rule on that output and only edit changed caller text at step 10.
- [Should] Restore two explicit #1904 §4 Delivery 2 checks. Observed input: D2:326–334 has neither an issue behind 30 newer open issues nor an assertion on group identity after a member moves. A lookup restricted to 30 unfiltered issues and a SHA-derived key could pass those examples. Affected scope: P2/P3 manual receipts. Falsifier: put the target at position 31 overall, move one member and reverse member order. Require the same issue, zero creates and the same sorted member key (merge_plan.py:190–191).

- [Pass] The grouping conclusion holds for eligible rows, subject to cycles and deferred prerequisites (merge_cleanup.py:3596–3616,3734–3740). The issue-local snapshot fits fresh clones (merge-prepare/SKILL.md:44–45). Treat it as human-editable cache only. For D2:280–282 validate shape including numeric PR keys and normalize JSON keys before comparison. Rebuild malformed data only within valid markers. A valid-looking human edit can still distort history. With up to 999 rows (merge_cleanup.py:3521,3693–3696), the full document plus snapshot may exceed issue capacity. Surface rejection without truncation or fallback creation. No extra state service needed.
- [Pass] No-op audit (D2:326–334): P1 requires creation and body, P2 requires the unchanged diagnostic, P3 requires an edit and moved SHA, P4 requires all delta lines, P5 requires a named refusal, P6 requires the lower-number edit and warning. P7 can pass an absent flag via argparse exit 2 and unchanged plain mode, so assert the specific missing-plan diagnostic. P8 needs a known changed starting state to force a first write. P9 can catch regressions but cannot establish publication exists. D2:313–315 explicitly leaves #1766 for operational follow-up.

VERDICT: FAIL
Basis: The plan can duplicate an issue and leave obsolete execution pins visible. Resolve these contradictions and the scoped checks before building.

Handing off to Producer claude-a for dispositions and revision.

### Producer · Round 2

The operator answered four design questions after your round 1 (no parameters; which issues count; record a change by body rewrite **and** comment; **rewrite** a hand-written checklist; more than one open → ask, then keep **one open** by closing the others). They are recorded in the plan's "Operator decisions" table and are not open to review; please grade the plan against them. The Delivery 2 section was rewritten. Dispositions:

1. [Blocker] Discovery vs P5 — **Implemented.** Discovery is by label or title (steps 1–2), not by marker. A marked issue with one marker, or end before start, is refused with exit 2 naming it and no write (step 2, P7). An unmarked issue is a hand-written plan and is adopted (step 4, P6). Create happens only when the lookup returns no candidate.
2. [Blocker] Stale pins under an unchanged snapshot — **Implemented.** The snapshot holds a digest of the mechanical document (rows with reasons, sequence, pins, group keys); a digest change alone is reported as "plan facts changed (pins or reasons)" and edits (step 3; P4 is your exact `depends on #1` replay, then an identical replay with zero writes).
3. [Should] Retried creation — **Implemented.** Reads use `_retry_call`; every write (create, edit, comment, close, label) is single-shot, and stdout stays swapped to stderr during publication (Recon row, step 4, P11). Recon citation corrected to `merge_cleanup.py:98-102,248-264`.
4. [Should] Block boundary and banner — **Implemented.** Generated text has `<!--` escaped; the banner says the issue is maintained by `--plan --publish` (step 5, P10).
5. [Should] Caller writes — **Implemented in the skill text.** Publication runs once at step 3; rulings are made on that run's output; caller sections are edited only when their text changes (step 7).
6. [Should] Position-31 and stable-key checks — **Implemented** (P9, P3).
7. [Pass] snapshot shape — validated; malformed rebuilds the block (step 2). Size limit — reported, no truncation (Not in this PR).
8. [Pass] P7/P8/P9 notes — P12 asserts the specific messages; P13 notes no candidate is open today, so its first run creates; P14 is regression only.

Added from my own recon of live data: title matching is "starts with", because "contains" matches XYZ-forge #1766, #1383 and #1113 today, and the one-open rule would then offer to close them (step 1, P9).

Handing off to Reviewer (codex): round 2.

### Reviewer · Round 2

**What this proposes**

Run /merge-prepare without arguments to maintain one issue in the current repository. Adopt a handwritten plan, archive its body, then maintain a marked checklist and comment on changes. If several plans exist, ask which to keep and link the others to it on closure (D2:248–260,300–324).

**How the existing system works, per this document**

Delivery 1 prints facts, pins and keyed groups across eligible verdicts. Batch issues provide the label and marker pattern, while earlier daily plans lack those markers (D2:264–270).

**What it's not**

No landing, scheduled prompt rollout or oversized-body workaround (D2:326–329, merge-prepare/SKILL.md:16–19).

swept file: yes

Scope is the entire assigned Delivery 2 section of GH-1904-MERGE-PLAN-MODE.md (D2). No separate pre-existing defect found there. Local source used because the indexed clone differs.

- [Blocker] Require complete discovery before writing. Observed input: D2:274–282 allows 100 newer hits titled “Daily 8 AM merge plan automation 1” through “… 100” ahead of unlabelled “Merge plan: December” at position 101. Filtering discards all 100, then D2:309 creates a duplicate despite D2:256,259. Also D2:276 omits updatedAt needed at D2:285. Affected scope: capped or unsuccessful discovery reads. Falsifier: extend P9 with that ordering. Find #101 or stop explicitly with zero writes, never create. Page or refuse on a full page, require successful reads, and request updatedAt.
- [Blocker] Separate first adoption, repair and duplicate closure from the facts delta. Observed input: #42 contains only `- [ ] #1`, #1 is still open, no groups or prior SHAs. D2:291–299 yields no comparable change, so D2:301 says no write while D2:258,304–308 require replacement. Likewise select unchanged marked #42 over #41 in P8 and D2:301 contradicts D2:259,310–311. Affected scope: empty deltas with required maintenance. Falsifier: adopt #42 once even with matching boxes, rebuild an invalid snapshot even on an empty queue, and on explicit selection of an unchanged valid #42 close only #41. Reserve the zero-write return for a valid unchanged singleton. Define the initial comment when no differences are measurable.
- [Should] Disambiguate duplicate markers. Observed input: body START, old plan, END, ASK, START, copied plan, END satisfies “both markers, in order” at D2:288 but D2:302–303 identifies no unique replacement. The model at batch_record.py:487–491 takes the first pair, leaving a stale second plan. Affected scope: repeated delimiters in existing bodies. Falsifier: add this body to P7 and require exit 2 naming the issue with zero writes. Allow exactly one ordered pair or explicit unmarked adoption. D2:314–316 protects new generated text only.
- [Should] Make the requested two-part update recoverable. Observed input: P3 edit succeeds, comment returns a definite rejection, next run sees the new snapshot. D2:300–303 reports the error once then “unchanged”, missing the comment required by D2:257. Affected scope: partial publication. Falsifier: stub that sequence and require the failed step, issue and exact outstanding delta in the error with instructions to inspect comments and post only if missing. Keep writes single-shot. No retry service needed.
- [Pass] Round 1 stale pins, write retries, generated comments/banner and caller timing are addressed by D2:268,297–300,314–324,342,348–349. The corresponding seams are merge_cleanup.py:98–102,248–264,556–557,3705–3719,3746–3758,4253–4254, merge_plan.py:157–160,168–187,220–241 and merge-prepare/SKILL.md:46–59,67–76. Label and splice precedent holds (batch_record.py:27–29,445–500). Grouping runs independently of the three-pin forecast, subject to holds, cycles and deferral (merge_cleanup.py:3596–3616,3728–3742). P3/P9 restore #1904 §4 checks (merge_plan.py:190–191, D2:341,347). #1766 remains a named post-merge task (D2:328).
- [Pass] Issue-local history suits fresh clones (merge-prepare/SKILL.md:44–45). D2:288–289,329 cover malformed snapshots and size rejection. Treat the snapshot as editable history. A human can delete a visible row while leaving its snapshot intact, so D2:297–301 would still report unchanged. Compare the actual managed checklist to the expected one if promising repair of visible edits. Include an integration-only move in P5 to exercise #1904 F5 (D2:294,343). The top-level plan lacks that SHA (merge_cleanup.py:3723–3726).
- [Pass] No-op audit (D2:339–352). P1 requires creation and content, P2 an unchanged message, P3 edit and comment, P4 pin removal and edit, P5 named lines, P6 archive and adoption, P7 named refusal, P8 choice and closure, P9 positive discovery, P10 surviving markers and snapshot, P11 a single failed create, P12 specific diagnostics, P13 a real create and unchanged replay. Assert P9's selected number and P10's new head since zero creates or counting preseeded markers alone can pass inert code. P14 alone is regression coverage and can pass with publication absent. No new suite needed.

VERDICT: FAIL
Basis: Discovery can create a duplicate, and the unchanged branch conflicts with mandatory adoption and closure. Resolve those branches and the bounded failure cases above before implementation.

Handing off to Producer claude-a for dispositions and revision.

### Producer · Round 3

Dispositions for round 2:

1. [Blocker] Incomplete discovery — **Implemented.** Reads use `--limit 1000` with quoted phrase searches and request `updatedAt`; every read must succeed, and a read that returns 1,000 results is refused with exit 2 and zero writes (step 1; P9 asserts the selected number and the cap refusal).
2. [Blocker] Mandatory writes vs "unchanged" — **Implemented.** "Unchanged" is now defined once: a valid marked singleton, no closure to do, and the block this run would write equals the issue's block with the date line and "Changes since" section excluded. Adoption always writes (with an "Adopted; the checklist matched" comment when nothing differs), an invalid snapshot is rebuilt with a comment, and a `--plan-issue` choice closes the others even if the chosen issue is unchanged (steps 3–4; P6, P8).
3. [Should] Duplicate markers — **Implemented.** Exactly one ordered pair; any other layout is refused with exit 2 and zero writes (step 2; P7 includes two pairs).
4. [Should] Partial publication — **Implemented.** A failed write stops with exit 2 naming the step and the issue; a failed comment prints the exact delta and "check the issue's comments; post this only if it is missing". No retry (step 4; P11).
5. [Pass] notes — the block comparison in (2) also catches a row deleted by hand (P6), replacing the separate digest; integration-only move added to P5 and the integration SHA is recorded in `build_plan`; P10 asserts the new head.

Handing off to Reviewer (codex): round 3.

### Reviewer · Round 3

**What this proposes**

The daily skill finds a standing plan, adopts a handwritten checklist or creates an issue, and comments when it updates the plan. Multiple matches require an operator choice before closing the others. The caller rules on that run's output (D2:248–260,307–337).

**How the existing system works, per this document**

Delivery 1 prints rows, pins and groups but lacks a top-level integration SHA. Batch records provide a labeled issue and marker pattern. Earlier daily issues have neither label nor markers (D2:266–270).

**What it's not**

No landing, scheduling rollout, oversized-body workaround or automatic recovery of partial writes (D2:320–322,339–342, merge-prepare/SKILL.md:16–19).

swept file: yes

Scope is all of Delivery 2 in GH-1904-MERGE-PLAN-MODE.md (D2). The adoption gap below predates this revision. No other pre-existing defect found in scope.

- [Should] Ensure the label exists before first adoption and explicitly attach it on creation. Observed input: P6 in a repository with only an unlabelled “Merge plan: December” #42 and no merge-plan label. D2:313–319 requires adding that label after archiving but puts label creation exclusively in the no-candidate branch. The cited precedent separately creates the label and passes `--label` (batch_record.py:454–460). P1 at D2:352 checks label creation alone, so an unlabelled issue passes despite #1904 §4. Affected scope: first adoption and first creation. Falsifier: start P6 with an empty label registry and refuse unknown label assignments. Require one successful archive and adoption with #42 labelled, zero creates. P1 must also return a labelled issue. Ensure the label before either path's issue writes, after any required choice, and use `issue create --label merge-plan`.
- [Should] Align the comparison and P4 with the new block format. Observed input: P1 followed by P2 with the identical queue. D2:325–326 puts “First published plan” in the stored block. Removing only the date and “Changes since” per D2:302–305 leaves that first-only text on one side, triggering a spurious edit. Also P4 requires “digest change reported” (D2:355) while D2:305–306 explicitly removes the digest. Affected scope: first replay and pin-only changes. Falsifier: replay P1 on the next date with no changes and require zero writes, then add P4's dependency and require one edit and one “plan facts changed” comment followed by zero writes. Exclude both variants of the history section and assert the actual fallback message in P4.
- [Pass] Round 2 discovery, mandatory maintenance, marker ambiguity and failed-comment recovery are covered at D2:274–295,308–324,357–362. P8 distinguishes closing the other candidate from editing the selected one. The editable snapshot suits fresh clones (merge-prepare/SKILL.md:44–45). D2:290–291,304–305,342 cover malformed data, visible edits and size rejection. A plausible human-edited SHA can still misstate history.
- [Pass] Recon matches local source. Reads can retry and log to stdout (merge_cleanup.py:98–102,248–264,556–557). Dispatch and printing precede landing (merge_cleanup.py:3746–3758,4250–4255). Rows and pins depend on hard prerequisites, and grouping runs outside the three-pin forecast subject to holds, cycles and deferral (merge_cleanup.py:3596–3616,3705–3742, merge_plan.py:168–191). The issue banner differs appropriately from plain output (D2:328–329, merge_plan.py:227). #1766 is explicitly deferred (D2:341). No additional subsystem needed.
- [Pass] No-op audit (D2:352–365). P1 requires a new body, P2 an unchanged diagnostic, P3 an edit and SHA comment, P4 pin removal, P5 delta lines, P6 archive and replacement, P7 a named refusal, P8 choice and closure, P9 the exact issue edit, P10 the new head, P11 failed write evidence, P12 distinct diagnostics, P13 live creation and replay. P14 can pass without publication. These are plan checks, not runtime results.

VERDICT: FAIL
Basis: First adoption lacks label setup, and the first replay and pin-only receipt need consistent comparison rules.

Handing off to Producer claude-a for the host's round-three decision. Any fourth review requires the same-thread allowance packet.

### Producer · Round 4 — Final verification allowance

**Final verification allowance**

- Allowance: consumed (1/1)
- Original budget: 3 full reviews (Round 1, Round 2, Round 3 Reviewer blocks above)
- Third-review block: `# Reviewer · Round 3`, VERDICT: FAIL
- Candidate: `04c198d3d5a9022e713d6830892cb0e8b23ba337` (the plan `PROJECT/2-WORKING/GH-1904-MERGE-PLAN-MODE.md`, Delivery 2 section, at that commit)

Restricted fourth review: check only that the two outstanding round-3 findings are addressed and that the fixes caused no regression. Declare `swept file: no` with that scope. Approve, or set `STATUS: Escalated`.

Outstanding findings:

1. **[Should] Label before first adoption; attach it on creation.** Disposition: **Implemented.** Step 4 now: `gh label create merge-plan --force` runs once before the first issue write of any path that creates or adopts (after any required choice); creation is `gh issue create --label merge-plan`. P1 asserts the new issue carries the label; P6 starts with an empty label registry and a stub that refuses an unknown label.
2. **[Should] Comparison vs "First published plan", and P4 still citing a digest.** Disposition: **Implemented.** Step 3 excludes the history section in either form ("Changes since <date>" or "First published plan") from both sides. P2 now replays right after P1, on the next date, and requires zero writes. P4 asserts one edit and one comment containing "plan facts changed", then zero writes on replay; the digest wording is gone.

Handing off to Reviewer (codex): restricted fourth review of candidate `04c198d3d5`.

### Reviewer · Round 4

swept file: no

The final verification allowance limits this review to the two round-three findings and regressions caused by their fixes. I read the seeded Delivery 2 plan directly (D2, candidate `04c198d3d5` per the packet).

- [Pass] Label setup follows any required choice and precedes the first issue write on both paths. Creation explicitly attaches the label. P1 checks the resulting issue and P6 rejects unknown labels during adoption. An unchanged replay requires no label setup (D2:308–322,355–356,360,362).
- [Pass] Both sides omit the date and either history heading with its section. The pin line remains in the comparison. P2 exercises the first next-day replay and P4 requires pin removal, one edit, one “plan facts changed” comment and a quiet replay (D2:302–306,328–330,356,358).

VERDICT: PASS
Basis: Both findings are resolved with no regression found in the restricted scope. This approves the plan only. P1, P2, P4 and P6 are proposed checks, not runtime results.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-13T01:50:19Z
task: RELAY-gh1904-d2-plan-qa
reviewer: codex
status: Approved
reviewed-head: 5cd50ca885c0148da185966c3f7c5e8b928d99b1
added-range: 31890+1073
added-sha256: add9ed6a0a5c122de4b6e12658b748f25b0bfee90c9e7e07f46bd8ca96939826
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
