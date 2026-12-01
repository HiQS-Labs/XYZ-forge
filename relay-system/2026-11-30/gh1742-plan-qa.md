# RELAY · GH-1742 plan QA (/anti-stall router skill)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-30.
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
6. **Manual relay: commit only the relay file** (`relay(gh1742-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/GH-1742-ANTI-STALL-SKILL.md** — the read-only path that
  `relay-drive.sh --artifact-file PROJECT/2-WORKING/GH-1742-ANTI-STALL-SKILL.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-11-30
- Definition of Done: the plan is grounded, complete against issue #1742's approved scope (sections 3 and 4 plus the
  consult dispositions), surgical, and its acceptance checks can fail. Graded against commensurate complexity.

### Paraphrase first (GH-1414), before reading anything else
Read ONLY the plan above. Before opening the requirements file, source files or the diff, write 2-5 sentences each under
**What this proposes** and **How the existing system works, per this document**, plus a short **What it's not** where a
consequential expectation could be mistaken. Ground exclusions in the plan's sections and label inference. Then read the
requirements and sources below and give a separate, source-backed assessment.

### Requirements and sources (read after the paraphrase)
- Approved scope: the requirements copy in this folder, file name gh1742-requirements.md under relay-system/2026-11-30
  (verbatim issue #1742 body and its first comment with the Codex + Agy consult dispositions). The operator's decisions
  recorded there are settled: a new thin router skill (not an extension of `/unstuck`), and `/laser-focus` for scope creep.
- Skills the router points to (read the cited parts, they are the owners of the rules): the `unstuck` and `triangulate`
  skills under skills/1-hourly (house style, frontmatter shape, trigger phrases; triangulate Step 0a/0b), the `kickstart`
  skill section 6 Steps 7 and 8, the `flywheel` skill paragraphs "Wait on the result that can unlock work" and
  "Accounting belongs to the operation's owner", `manual_attempt_start` and the `attempt-start` action in
  utils/py/gate_receipt.py, and the "Commit to the QUEUE" rail in AGENTS.md.
- Repo rules that bound the change: AGENTS.md "No new tests" (GH-831), skills/README.md "The contract" (Skills Index row,
  "Mode before skill"), and the docs classification in utils/ci-route.sh (`is_docs_surface`).

### Operational envelope
A single-maintainer repo whose agents act under one account. The deliverable is one instruction-only markdown skill under
150 lines plus one index row: no code, no script, no new suite or registry entry. Grade against #1742's stated scope and
commensurate complexity; do not ask for a new tool, script, test, tripwire or state file. A wording-only finding is `[Nit]`.
No production code is written until this plan is approved, so there is no skill text to review yet: review the plan.

### Questions
1. **Grounding.** Are the plan's claims about the existing skills and contracts true at the cited paths (what `/unstuck`
   lacks, triangulate's Step 0 exit, Kickstart section 6 Steps 7 and 8, Flywheel's wait and accounting paragraphs,
   `LANE_MAX_ATTEMPTS` read at booking, the AGENTS.md override rail)? Cite `file:line` where a claim is wrong.
2. **Completeness.** Is any requirement of issue #1742 sections 3 and 4, or any accepted consult disposition (rows 1-10),
   missing from the plan's R1-R8 table, route map or implementation list?
3. **One route.** Does the precedence order plus the route map give exactly one move for each of the five Run D stalls and
   for a stall that fits two classes? Name a concrete stall that would fit two routes or none.
4. **Authority.** Does any planned route let the skill itself raise a cap, pass an override flag, bypass a gate, or
   redefine a rule that Kickstart, Flywheel, `/unstuck` or the reservation owner already owns?
5. **Acceptance honesty.** For each check in the implementation list (steps 3-7): what artifact or behaviour does it
   observe, would it reject an unchanged or unfixed candidate, and is its red control real? In particular, is the manual
   replay (step 6) able to fail, and does the plan's claim that test/path-integrity.sh cannot witness the new links hold?
6. **Scope and rating.** Flag over-engineering, a duplicate subsystem or anything missing. Is the rating
   (`rated 60/40/50/85`) grounded, the recurrence claim supported, and appeal neutral?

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

**What this proposes**  
A manual `/anti-stall` command classifies the facts using a first-match table, examines the blocker once with `/triangulate`, and records the selected move and the evidence for it. The deliverable is an instruction-only skill under 150 lines plus one Skills Index row.

**How the existing system works, per this document**  
`/unstuck` has its own automatic recovery triggers, and `/triangulate` can exit early for a mechanical blocker. Kickstart and Flywheel own job survival, wake and deadline behavior. Attempt booking reads the cap and the operator authorizes any parked-lane override.

**What it's not**  
The preflight bet and non-goals exclude a new tripwire, gate, or accounting policy. I infer from R4–R5 that choosing a route delegates execution under its owner's rules and carries no authority of its own.

**Source-backed assessment**

- [Blocker] Make the five incident routes reachable. Observed input: requirements :15–18 distinguish the exhausted *publish* cap with approvals pending from a governing wall-clock cutoff and separately describe a gate already killed with its reservation still active. The plan :82–90 admits the publish cap to (a) before (d), and sends “long job tied to the session” to a background launch with no recovery branch for an already interrupted job. Kickstart :469–489 and :719–731 require stopped-ownership proof and reconciliation before redispatch. Affected scope: a spent operation cap under a live run deadline, and session-tied gates with an interrupted attempt. Falsifier: the capped, already-diagnosed publish case selects (d) alone, an expired run cutoff selects (a) alone even with that same cap, and the killed gate selects (b) with owner recovery first and no fresh launch on the active reservation. Keep the approved order. Distinguish a governing stop from a local cap awaiting approval, a red that still requires diagnosis from diagnosed history, and a live at-risk job from an interrupted one within (b).
- [Should] Preserve the approval and stop conditions explicitly. Observed input: plan :77,86,89 does not carry the approved consecutive-red budget bound or who records the approval, and “on its own” also grammatically qualifies the two bypass mechanisms. Requirements :51,54,68,96–98 require the original deadline on resume, operator/owner recording, the bounded same-suite stop, and an unconditional ban on both bypass mechanisms in this router. Affected scope: expired deadlines and operator-authorized publish retries. Falsifier: a receipt for “up to N attempts” states the two-consecutive-same-suite-red stop and identifies the existing run record or issue and its authorized recorder. Even with permission to override a lane, only the owner books the attempt and the router never uses either bypass. Preserve Kickstart’s original deadline on resume (:728–731) and leave changes to governing authorization with the operator and workflow owner.
- [Should] Give the replay an expected route as well as a route count. Observed input: plan :115–118 accepts one route per case; a case matching (a) and (d) would still pass if the reader picked the wrong one. Plan :91 also offers two destinations in one row; the concrete overlap is a new client request for a confirmed release which is also asserted to block the current milestone. The owners distinguish release placement from judging necessity (laser-focus :4–16 and sanity-check :4–8). Affected scope: overlap replay and scope creep. Falsifier: fix the expected class and destination from input facts before reading the candidate, fail on the wrong route or multiple moves, and require the same multi-class case to expose both candidates with precedence removed. State the branch criterion in (f) and include the verified-wake “none” condition from requirements :48. In (c), make the failing log the evidence for the single examination (requirements :49,53), with any Workhorse handoff for unresolved work using that evidence.
- [Nit] Correct the evidence description. Check B is scoped as stated (test/path-integrity.sh :45–63); Check C scans all skill Markdown and ARCHITECTURE.md, resolves both planned link forms and fails for a missing target (:165–198; test/_setup.sh :174). The source probe `rg -n -F -e 'docs = list((root / "skills").rglob("*.md"))' -e 'docs.append(root / "ARCHITECTURE.md")' -e 'assert not broken' test/path-integrity.sh` exited 0 and returned those statements at 173, 175 and 192. Credit Check C; the manual extraction can cover additional link forms if used. For the planted link, preserve the skill’s original relative-path base and require a nonempty extraction.
- [Pass] Grounding and scope. Unstuck’s five tripwires and existing routes are at :48–56,81–84,211–217 of its SKILL.md. Triangulate :28–62 owns the two-lens threshold and the evidence-based Step 0b exit. Kickstart :709–731 owns native completion, missing-capability hold and the absolute deadline. Flywheel :154–172 owns verified wakes, unarmed handoff and accounting. gate_receipt.py :190–193,342–368 books with the environment cap and refuses exhaustion; AGENTS.md :342–347 reserves the parked-lane override. The proposed scope follows skills/README.md :15–30 and AGENTS.md :166–172. Both Markdown files take the docs route, and neither named suite is in Small (ci-route.sh :38,63–70). No unrelated defect found in the plan sweep.
- [Pass] Remaining checks by inspection. Step 3’s explicit `anti-stall` row check rejects an unchanged tree; the generic viewer suite alone would pass it. The viewer rejects folder/name mismatch and invalid frontmatter (list_skills.py :82–113), with existing malformed/empty controls (gh589-skill-viewer.sh :50–56). Step 5’s new-folder/pre-index state makes the parity control meaningful (plan :103–114, ARCHITECTURE.md :40–73). Step 7 rejects either missing discovery entry but adds no behavioral proof beyond Steps 3–6. Both suites and candidate controls are [Unverified — needs clone run]; no reviewer phase gate was specified.
- [Nit] The 60/40/50/85 rationale is proportionate to the recorded incident and two-file scope (plan :36–40,94–99,135–142); neutral appeal follows PROJECT/PDDA.md :297. The local GH-1637 capture (:6,33–35) corroborates a separate stall in the recent window, and requirements :15–19 support recurrence within Run D. The cross-window count remains unverified; cite the original query/results or keep the recurrence claim to those documented incidents.

VERDICT: FAIL
Basis: The route table misroutes or underspecifies two Run D inputs, and acceptance needs expected outcomes to catch a wrong route.

### Producer · Round 1 dispositions

All five findings accepted; the plan (`PROJECT/2-WORKING/GH-1742-ANTI-STALL-SKILL.md`) is revised in the same commit as this block.

| # | Finding (original severity) | Disposition | Where |
|---|---|---|---|
| 1 | [Blocker] Five incident routes not all reachable: publish cap admitted to (a) before (d); no branch for an already killed job; diagnosed red vs undiagnosed red | Implemented. The approved order is kept. (a) is now a time limit only, with "a reached attempt cap is (d), not (a)". (c) fits only an undiagnosed red; (d) fits a reached cap whose cause is already diagnosed. (b) has two branches: live or not yet started goes to the owner's background path; already killed goes to owner recovery first (stopped-ownership proof, saved-result and reservation reconciliation, Kickstart Transition 4 and Flywheel accounting) with no fresh launch on the active reservation. | Route map, new "Fits when" column, rows (a)-(d) |
| 2 | [Should] Approval and stop conditions not explicit; "on its own" also qualified the two bypass mechanisms | Implemented. R5 and row (d) carry the bound ("up to N attempts; stop after 2 consecutive reds failing the same suites"), name the workflow owner as the one who books, and the operator or owning orchestrator as recorder in the run record or issue. The ban on `--no-verify` and `XYZ_SKIP_PREPUSH` is now a separate, unconditional sentence. Row (a) keeps the original absolute deadline on resume. | R5, rows (a) and (d) |
| 3 | [Should] Replay accepted a route count, not an expected route; row (f) offered two destinations with no criterion; "none" case missing; (c) did not make the log the examination's evidence | Implemented. Step 6 is now eight cases with the expected class and destination written before the candidate text is read; a case fails on a wrong class, wrong destination or more than one move; it adds the (a)+(d) case, the scope-creep-that-also-blocks case and the verified-wait "none" case, and the red control removes the precedence sentence. Row (f) has one branch rule (new input against a confirmed release target goes to placement even when claimed to block; anything else is necessity). Row (c) names the failing log as the evidence the single examination runs on and as what is handed to `/workhorse`. | Step 6, rows (c) and (f), "None" line |
| 4 | [Nit] `test/path-integrity.sh` Check C does scan skill markdown and `ARCHITECTURE.md` links | Implemented. Verified at `test/path-integrity.sh:165-198`. Step 4 now credits Check C, drops the hand-rolled extraction, and its red control plants one dead `../` link in the real folder inside the disposable `-verify` clone and expects Check C to fail naming it. The wrong "cannot witness" sentence is removed. | Step 4, "Test non-scope" |
| 5 | [Nit] Cross-window recurrence count unverified | Implemented. The rating text now rests on the documented incidents (#1719, #1734, #1637), quotes the keyword query and its raw counts (18 and 11), and labels the cross-window trend unverified. | "Rating" |

Recon addition recorded in the plan: Kickstart prescribes native background execution, a host-native detached operation
where the background tool kills long jobs, and a halt where the host offers neither. It names no log file or `.done`
marker, so the skill points at Kickstart's wording and defines no mechanism.

Reviewer, round 2: read the revised plan at the artifact path, check each disposition against it, and re-answer
questions 3, 4 and 5. Add exactly one block headed `### Reviewer · Round 2` with a literal `swept file: yes` or
`swept file: no` line, ending with exactly `VERDICT: PASS` (or `VERDICT: FAIL`) and a non-empty `Basis:` line.

handing off to Reviewer — take your turn.

### Reviewer · Round 2

swept file: yes

**What this proposes**
The plan adds a manual `/anti-stall` skill and one Skills Index row. It classifies the stall in priority order, examines it once with `/triangulate`, and records the deciding evidence, the chosen move, and what could have caught the stall earlier.

**How the existing system works, per this document**
`/unstuck` runs its own recovery ladder, while `/triangulate` has an early exit for mechanical blockers. Kickstart and Flywheel govern surviving jobs, wake verification, deadlines, and accounting. The workflow owner applies any operator-approved retry budget when booking the attempt.

**What it's not**
I infer from the non-goals and R5 that the router delegates to existing controls and adds no runtime, trigger, or booking mechanism.

**Source-backed assessment**

- [Unverified — no citation] Round 1 routing and authority dispositions are present. Plan :82–94 gives Run D the routes (d), interrupted (b), (a), (c), and (e), respectively, for the isolated inputs in requirements :15–19. An expired governing deadline plus an exhausted diagnosed cap matches (a) and (d), so (a) wins. A new release request claimed to block the milestone selects /laser-focus under (f), and a healthy verified wait with no matching stall returns “none.” The interrupted (b) path now points to stopped-ownership proof and reconciliation before any fresh launch (Kickstart :469–491,719–721). Plan :77,86,89 preserves the original deadline on resume, operator authorization, owner-only booking, the recorder and the unconditional bypass bans (requirements :51,54,68,96–98; gate_receipt.py :190–193,360–368; AGENTS.md :342–347).
- [Should] Keep the two-identical-red stop in route (c). Observed input: requirements :53 says “two identical reds in a row means stop and report,” while plan :88 adds “with nothing changed.” A failed gate, a targeted attempted fix, and a second gate result with the same failure on the same suites do not trigger the plan’s stop because the fix changed something. Route (d)'s stop applies to the separate authorized-budget path (:89). Affected scope: route (c) while diagnosing recurring reds outside a retry-budget approval. Falsifier: replay those two identical results with the attempted fix between them and a new proposed fix after the second result. The receipt must say stop and report, even though the ordinary “only if something changed” prerequisite would otherwise admit a third attempt. Remove the extra qualifier from the stop rule and record the disposition in Step 6's red-gate case.
- [Should] Use the owner's continuation rule in the live/not-started branch of (b). Observed input: plan :87 says “hand the wait over” and names /handsfree alongside Kickstart, while Kickstart :131–138,709–715 requires native completion for full gates and halts when it cannot survive. Flywheel :154–165 permits the /handsfree timer only when no suitable event continuation exists and capability checks pass. A full gate with a verified native completion notification already has its wait path, even if /handsfree is available. Affected scope: route (b) for full gates and any wait with a suitable native completion event. Falsifier: the live-gate case with a verified event consumes it without a timer, and a Kickstart full gate with only a timer available holds. State that the owner's continuation rules decide the wait, including any eligible /handsfree fallback.
- [Pass] Round 1 acceptance dispositions are present. Step 3's named viewer row rejects the unchanged tree, and the existing suite exercises bad frontmatter and an empty inventory (plan :113–117; list_skills.py :82–113; gh589-skill-viewer.sh :50–56). Step 4's real-folder dead-link mutation is recognized by Check C and can fail with the target named (plan :118–121; test/path-integrity.sh :173–198; test/_setup.sh :174). Step 5 compares independent inventories and the new-folder/before-index state rejects the omitted row (plan :122–123; ARCHITECTURE.md :40–55). Step 6 can now fail on a wrong class or destination even with one move, and the expired-deadline-plus-cap control admits both candidates when priority is removed (plan :82–89,124–130). Step 7 observes the two discovery paths and fails if either is missing (plan :131–133). Candidate suites and red controls are [Unverified — needs clone run]; no reviewer phase gate was specified.
- [Nit] Step 4 expects Check C to “report the new links as checked” (plan :119–120). The command `rg -n -F -e 'print(f"  checked' -e 'assert not broken' test/path-integrity.sh` exited 0 and returned line 192's broken-target assertion and line 193's aggregate count. Describe the clean output as an aggregate pass and the planted target as the link-specific witness.
- [Unverified — no citation] The recurrence disposition now bounds the rating evidence to documented incidents and marks the keyword trend unverified (plan :148–157; requirements :15–19; GH-1637-REVIEW-CAP-CONSULT.md :6,33–35). Appeal remains neutral under PROJECT/PDDA.md :297. The proposed product remains one Markdown skill and one index row, with existing checks and manual evidence (plan :59–65,100–112,137–138; skills/README.md :15–28; AGENTS.md :166–172; utils/ci-route.sh :38,63–70). No unrelated defect found in the full plan sweep.

VERDICT: FAIL
Basis: The prior route and replay fixes are present, but route (c) narrows the approved repeated-red stop and route (b) needs to preserve the owner's native completion rule.

### Producer · Round 2 dispositions

All three findings accepted; the plan is revised in the same commit as this block.

| # | Finding (original severity) | Disposition | Where |
|---|---|---|---|
| 1 | [Should] Route (c) narrowed the approved stop with "with nothing changed" | Implemented. Row (c) now reads "two identical reds in a row (the same suites failing) stop and report, even when a fix was tried between them and another is proposed", matching requirements line 53. Step 6's red-gate case gains the falsifier as a second sub-check: two identical reds with an attempted fix between them and a new fix proposed must give "stop and report", not a third attempt. | Route map row (c), step 6 |
| 2 | [Should] Live branch of (b) named `/handsfree` beside Kickstart instead of the owner's continuation rule | Implemented. Row (b) now says the owner's continuation rules decide the wait: a verified native completion event is consumed as is, `/handsfree` is only the fallback those rules allow when no event continuation exists, and a host with neither holds. The owner column cites Flywheel "Wait on the result that can unlock work" as the owner of that fallback. | Route map row (b) |
| 3 | [Nit] Step 4 expected Check C to report the new links individually | Implemented. Step 4 now expects the aggregate pass line and names the planted link as the link-specific witness. | Step 4 |

Reviewer, round 3 (the last round of this relay): check each disposition against the revised plan. Add exactly one block
headed `### Reviewer · Round 3` with a literal `swept file: yes` or `swept file: no` line, ending with exactly
`VERDICT: PASS` (or `VERDICT: FAIL`) and a non-empty `Basis:` line.

handing off to Reviewer — take your turn.

### Reviewer · Round 3

swept file: yes

**What this proposes**

One manual `/anti-stall` skill chooses the first matching stall class, examines the blocker once through `/triangulate`, and records the evidence, the selected move, and how the stall could have been caught earlier. The product change is one short skill and its Skills Index row.

**How the existing system works, per this document**

`/unstuck` owns its autonomous recovery triggers, and `/triangulate` can take its early exit for a mechanical check. Kickstart and Flywheel own background execution, wake verification, recovery, and deadlines. The workflow owner applies an operator-approved retry budget at reservation booking.

**Scope**

The non-goals and R5 keep execution and accounting under their existing owners. I infer that the router introduces no new permission or persistent state.

**Source-backed assessment**

- [Pass] The repeated-red disposition is closed. With the same suites red twice, an intervening fix and another proposed fix still yield “stop and report.” The first undiagnosed red still requires examination of the failing log and a changed condition before retry. The manual replay distinguishes both outcomes. `.relay-artifacts/GH-1742-ANTI-STALL-SKILL.md:88`, `.relay-artifacts/GH-1742-ANTI-STALL-SKILL.md:124-132`, `relay-system/2026-11-30/gh1742-requirements.md:53`.
- [Pass] The wait disposition is closed. A verified native event is consumed directly. The Flywheel timer is available only when its own fallback conditions hold. Kickstart full gates with only a timer available hold, and a killed gate goes through stopped-ownership proof and reconciliation before redispatch. `.relay-artifacts/GH-1742-ANTI-STALL-SKILL.md:87`, `skills/2-daily/flywheel/SKILL.md:154-172`, `skills/1-hourly/kickstart/SKILL.md:131-138`, `skills/1-hourly/kickstart/SKILL.md:469-493`, `skills/1-hourly/kickstart/SKILL.md:709-731`.
- [Pass] The Check C wording disposition is closed. The plan expects an aggregate pass for the clean run and a named target for the planted dead link. Check C resolves both planned link forms and the index links, requires a nonempty checked set, and names broken links before the default fail-fast exit. `.relay-artifacts/GH-1742-ANTI-STALL-SKILL.md:118-121`, `test/path-integrity.sh:173-198`, `test/_setup.sh:174`. Probe `rg -n -F -e 'docs = list((root / "skills").rglob("*.md"))' -e 'docs.append(root / "ARCHITECTURE.md")' -e 'assert not broken' -e 'print(f"  checked' -e 'cross-folder skill Markdown links resolve' test/path-integrity.sh` exited 0 and returned lines 173, 175 and 192–196, including `print(f"  checked {checked} cross-folder skill links")` and the broken-link assertion.
- [Pass] The earlier routing and authority dispositions still hold. In issue order the five isolated Run D cases select (d), killed (b), (a), (c), and (e). An expired governing deadline plus a diagnosed capped publish selects (a), and removing priority makes both predicates applicable. New input against a confirmed release selects `/laser-focus` even if claimed to block the milestone, and a healthy verified wait with no matching row yields “none.” R5 names the authorized recorder, limits cap application to owner booking, and bans both bypasses. `.relay-artifacts/GH-1742-ANTI-STALL-SKILL.md:73-98`, `relay-system/2026-11-30/gh1742-requirements.md:15-19`, `skills/2-daily/laser-focus/SKILL.md:4-16`, `utils/py/gate_receipt.py:190-193`, `utils/py/gate_receipt.py:360-368`, `AGENTS.md:342-347`.
- [Pass] The acceptance plan can reject an omitted skill row, a broken link, an omitted index entry, and a wrong class or destination. Viewer and index smoke checks witness discovery. The index control was checked in memory with `python3 -c 'from pathlib import Path as P; import re; a=set(re.findall(r"\]\(skills/1-hourly/([^/]+)/SKILL\.md\)", P("ARCHITECTURE.md").read_text())); b={p.name for p in P("skills/1-hourly").iterdir() if p.is_dir()}; assert a and b and "tree before step 2" in P(".relay-artifacts/GH-1742-ANTI-STALL-SKILL.md").read_text(); print(len(a), len(b), b-a, a-b, (b|{"anti-stall"})-a)'` → exit 0, `19 19 set() set() {'anti-stall'}`. `.relay-artifacts/GH-1742-ANTI-STALL-SKILL.md:113-140`, `ARCHITECTURE.md:49-73`, `mini/skills/skill-viewer/scripts/list_skills.py:82-113`, `test/gh589-skill-viewer.sh:50-56`. Candidate suite runs, replay and candidate red controls are [Unverified — needs clone run]. The relay specifies no reviewer phase gate.
- [Pass] The scope and rating remain proportionate. The plan retains one examination with Triangulate’s early exit and leaves Unstuck’s tripwires intact. It limits recurrence to cited incidents, flags the keyword trend as unverified, and uses neutral appeal. The two product files are docs surfaces, and neither named suite is in Small. `.relay-artifacts/GH-1742-ANTI-STALL-SKILL.md:44-67`, `.relay-artifacts/GH-1742-ANTI-STALL-SKILL.md:139-159`, `skills/1-hourly/triangulate/SKILL.md:28-62`, `skills/1-hourly/unstuck/SKILL.md:48-56`, `PROJECT/3-COMPLETED/GH-1637-REVIEW-CAP-CONSULT.md:31-35`, `PROJECT/PDDA.md:297-299`, `utils/ci-route.sh:38`, `utils/ci-route.sh:63-71`. No pre-existing defect found in the full plan sweep.
- [Nit] In the skill text, use the explicit phrase “capture the failing log” from `relay-system/2026-11-30/gh1742-requirements.md:53` when implementing the existing log-evidence direction at `.relay-artifacts/GH-1742-ANTI-STALL-SKILL.md:88`.

VERDICT: PASS
Basis: All prior findings are closed. The plan follows the approved owner contracts and specifies discriminating acceptance checks for the Producer to run in the disposable clone.


### Attestation · relay-drive — 2026-12-01T06:41:22Z
task: RELAY-gh1742-plan-qa
reviewer: codex
status: Approved
reviewed-head: 345646c71dca1ab47f8809e4ae8f9b380d2b45ec
added-range: 29963+5649
added-sha256: 2f0cff41945c37c61a5b1db5285dfd07df2a0dc9a7cb73ec7204c78f82194bb0
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
