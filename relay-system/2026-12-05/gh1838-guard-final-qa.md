# RELAY · GH-1838 guard final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-05.
-->

NEXT: Reviewer
STATUS: Open
ROUND: 2 / 3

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
6. **Manual relay: commit only the relay file** (`relay(gh1838-guard-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `skills/1-hourly/unstuck/SKILL.md` (canonical, the committed implementation), `PAGES/skills.html` and `skills/2-daily/review-code-xyz/SKILL.md` (the two consumer summaries). Also read: the accepted plan `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md`, the plan review thread `relay-system/2026-12-05/gh1838-guard-plan-qa.md`, and the evidence `TESTS-RESULTS/2026-12-05+GH-1838/SUMMARY-guard.md`, `TESTS-RESULTS/2026-12-05+GH-1838/guard-markers.txt`, `TESTS-RESULTS/2026-12-05+GH-1838/guard-diff-check.txt`, `TESTS-RESULTS/2026-12-05+GH-1838/guard-tabletop.md`, `TESTS-RESULTS/2026-12-05+GH-1838/guard-consumer-walk.md`, `TESTS-RESULTS/2026-12-05+GH-1838/provenance.jsonl`.
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-05
- Operational envelope: a docs-only change to three existing instruction files in XYZ-forge (one canonical skill, one public static page, one skill summary). No code, no new tests (AGENTS.md "No new tests", GH-831). Grade against the requirements below, commensurate complexity, and the repo's own rules. Reviewer writes only this relay file. Use a literal `Basis:` line after `VERDICT:`.
- **Operator-override context (read this first):** the plan for this scope was NOT Codex-approved. Codex plan review failed in rounds 1 to 3 and the restricted fourth review; the operator then authorized a ladder-wide revision and one focused delta review, which passed the ladder-wide wording and failed only a placement check; that check was fixed in plan commit 699a50ba2 (unreviewed); and the operator recorded an explicit plan-approval override ("I accept the revised plan without that review"). The plan is therefore accepted by the operator, not by Codex. Grade the ACTUAL IMPLEMENTATION AND EVIDENCE against the requirements; do not re-litigate settled plan wording or earlier plan-review findings absent a concrete implementation defect (a contradiction, a missed requirement, an unsafe instruction, or evidence that cannot fail). Final QA is mandatory and is not waived by the override.
- Definition of Done: the implementation matches the requirements below and the accepted plan, changes nothing else in /unstuck (Rungs 1 to 4 bodies, the Rung 2 paragraph, recital item 4, the receipt, the routing section stay byte-identical), does not widen execution authority, edits no owner skill, adds no test or registry entry, and the recorded evidence can fail and shows observed rejections.

Requirements (operator request, 2026-12-05; issue HiQS-Labs/XYZ-forge#1838, stacked on PR #1839):
1. In canonical skills/1-hourly/unstuck/SKILL.md, qualify inactivity Tripwires 1-3 before item 1. A protected wait must be for the exact awaited result with current owner, watch/job identity, next action and unexpired deadline in the existing handoff. Honor pending operator decisions/confirmations and documented holds only while their conditions apply; independent work follows the parent. Lost, expired or mismatched continuations, required failed checks, false completion and re-litigation are not excused.
2. Replace Rung 5's unconditional relaunch/generic --resume with owner-controlled return: canonical parent record and terminal boundary first; terminal handback read-only; prove prior and associated writers stopped before replacement; reconcile saved results before rebuild; live/paused/unknown ownership holds; use only the owner's supported state-appropriate verb; preserve the same record, attempts, absolute deadlines and remaining budgets; never create a duplicate writer or fresh allowance.
3. Under an owning workflow, every write or dispatch (intake, repair handoff, cleanup, recovery, re-entry) comes only after the owner's checks (terminal state, canonical record, stopped ownership, saved results, authorization, remaining budget), via one ladder-wide paragraph rather than per-rung patches.
4. Keep the recital, ladder diagram and watchdog handshake consistent; the handshake must permit a stop. Preserve the Rung 2 paragraph, UNSTUCK receipt, no-bandages law and Workhorse parent-rung return.
5. Smallest consistency edits to PAGES/skills.html (bounded valid-wait exception; owner-controlled return in place of unconditional re-launch, including the Workhorse bullets) and skills/2-daily/review-code-xyz/SKILL.md (reference the canonical wait guard and owner-controlled return in its shortened summary). Do not fix unrelated legacy links or copy the whole new paragraphs.
6. No edits to owner skills, no new queue/record/artifact/review loop, no duplicate watchers, no automatic deadline/budget extension, no new test suite or registry entry. Evidence in the existing evidence folder with provenance covering the seven scenarios, with red controls showing the unchanged text would permit the wrong action.

Questions (answer each with file:line):
1. Is each requirement satisfied by the committed text? Quote the new Wait check, the Owner check paragraph, the Rung 5 paragraph and the handshake and say whether any is wrong, unsafe or inconsistent with Kickstart (skills/1-hourly/kickstart/SKILL.md:494-519,916-928), Workhorse step 5 (skills/2-daily/workhorse/SKILL.md:346-364) and Flywheel (skills/2-daily/flywheel/SKILL.md:157-175,265-276).
2. Does any retained unstuck text still instruct a relaunch, generic resume, unconditional re-entry or an unguarded write before the owner check (Rung 3 intake, Rung 4 and recital handoffs, reclassification, the Rung 5 opening)? Does the new text contradict the Rung 2 paragraph, the receipt or the no-bandages law?
3. Do the PAGES and review-code-xyz edits match the canonical behavior, stay minimal, and leave no other passage in those two files restating the old behavior (check PAGES/skills.html around lines 85-145 and review-code-xyz around lines 255-295)? Is anything unrelated changed?
4. What prevents an unchanged, unfixed branch from being reported as delivered, and where is the observed rejection? Check guard-markers.txt (positive markers rc 1 at the PR head and rc 0 at head, negative markers, placement check and the moved-inside-the-fence falsifier, overbroad-wait mutation), guard-diff-check.txt, guard-tabletop.md (expected results written first, quoted red controls, rows labelled preserved) and guard-consumer-walk.md. Does any file claim more than it establishes? Is the tabletop honestly labelled the author's source walk?
5. Is a new test, suite, registry entry or owner-skill edit in the diff? Is any path outside the allowed set (the three files, the plan doc, relay threads, TESTS-RESULTS/2026-12-05+GH-1838/, releases.db, releases.sql)? Is the persisted rating (55/45/50/70, appeal neutral, no override) consistent with the evidence?
6. Anything missing or over-built? Challenge unneeded machinery.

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

### Round 1 · Reviewer · codex

swept file: yes

Reviewed the three seeded artifacts in full against the operator-accepted plan and the cited owner contracts. The graph catalog has no project for this candidate checkout, so the review uses the seeded files. The plan override is recorded at `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:25-27` and `relay-system/2026-12-05/gh1838-guard-plan-qa.md:394-398`.

- **1 · [Pass] Canonical wait and return rules.** The Wait check says, “Missing movement or waiting language is not a stall while a supported continuation is currently verified for the exact awaited result, with its current owner, watch or job identity, next action and unexpired deadline recorded in the existing handoff” (`skills/1-hourly/unstuck/SKILL.md:52`). That same paragraph limits decisions, confirmations and holds to their live conditions, lets independent work follow the parent, and excludes lost, expired or mismatched continuations, required failures, unattended authorized work and Tripwires 4–5. It fits Flywheel's exact-result watcher, deadline and accounting rules (`skills/2-daily/flywheel/SKILL.md:157-175`). The Owner check says, “every write or dispatch this skill selects, including a durable-intake entry, a repair handoff, a cleanup, a recovery and a re-entry, comes only after the owner's own checks” and “If a check holds or stops the run, report that exactly and write nothing” (`skills/1-hourly/unstuck/SKILL.md:70`). Rung 5 says, “First re-read the parent's existing record and apply its terminal boundary,” then requires proof that prior and associated writers stopped, saved-result reconciliation before rebuild and re-entry “only through the owner's supported verb for the item's actual state ... on the same record, attempt history, absolute deadlines and remaining budgets” (`skills/1-hourly/unstuck/SKILL.md:190-192`). The handshake says Workhorse “must report and follow the owning workflow's disposition, re-entering that workflow by its own rules (Workhorse step 5) only when the owner allows it” (`skills/1-hourly/unstuck/SKILL.md:215`). This matches Kickstart's terminal/read-only and stopped-ownership order (`skills/1-hourly/kickstart/SKILL.md:494-519,916-928`) and Workhorse's state-specific return and parked-marathon hold (`skills/2-daily/workhorse/SKILL.md:346-366`). Flywheel preserves Jog's recovery order and counters (`skills/2-daily/flywheel/SKILL.md:265-276`). Its retained “re-drive the primary engine” shorthand is an owner-text limitation, already disclosed in `TESTS-RESULTS/2026-12-05+GH-1838/guard-consumer-walk.md:15`.

- **2 · [Pass] The canonical guard governs the earlier write and dispatch paths.** On the posted-handback input with both a structural repair and a second blocker, the ladder-wide precondition (`skills/1-hourly/unstuck/SKILL.md:60-72`) applies before the recital queue or handoff (`:39-40`), Rung 3 intake (`:147-153`), Rung 4 repair/consult (`:157-182`), the Rung 5 opening (`:190`), the reclassified action (`:207-209`) and the handshake's first handoff (`:215`). An authorized nonterminal owner can still use the same paths. The recital and diagram return control (`:41,67`). The Rung 2 paragraph (`:92`) selects the milestone within the owner's limits, the no-bandages law (`:164-167`) constrains the fix, and the receipt and Workhorse parent-rung return (`:194-213`) remain consistent. The supplied byte comparison records preservation of Rungs 1–4, recital item 4, receipt, routing and front matter (`TESTS-RESULTS/2026-12-05+GH-1838/guard-diff-check.txt:33-38`). The canonical sweep found no remaining unconditional launch or other pre-existing defect in that recovery path (`skills/1-hourly/unstuck/SKILL.md:188-225`).

- **3 · [Blocker] The public Workhorse bullet still instructs re-entry across an owner hold.** Observed input: a repaired parked marathon lane awaiting firing confirmation, already in tabletop row f4 (`TESTS-RESULTS/2026-12-05+GH-1838/guard-tabletop.md:21`). `PAGES/skills.html:94-97` says a repair “records the outcome and re-enters the parent” and only qualifies the choice of mechanism. Workhorse says “a parked lane stays held” pending the operator's firing confirmation (`skills/2-daily/workhorse/SKILL.md:360-366`), and canonical Unstuck permits re-entry “only when the owner allows it” (`skills/1-hourly/unstuck/SKILL.md:215`). The public page gives the correct hold rule separately at `PAGES/skills.html:143-149`, but the Workhorse bullet gives the reader no owner-hold branch. The source contradiction is visible with `rg -n 're-enters the parent|never a universal|terminal handback ends|One of the orchestrators.*re-drive' PAGES/skills.html` (exit 0, matches at 96, 145 and 298).
  Affected scope: readers of the public Workhorse recovery summary when the parent disposition is held or terminal, including a repaired parked marathon lane.
  Fix: make the existing Workhorse bullet follow the owner's disposition and allow re-entry only when authorized. Walk that bullet on the parked lane and the allowed counterpart in the existing consumer receipt.
  Falsifier: reading only the revised Workhorse bullet on a repaired parked lane without firing confirmation yields a hold and zero dispatches. A nonterminal, owner-authorized path still uses the state-specific mechanism.

- **3 · [Pass] The other consumer edits are bounded.** The Workhorse tripwire links to the bounded wait rule (`PAGES/skills.html:90-93,124-128`). The main Unstuck return summary applies the owner check before a write, holds before result adoption and permits read-only terminal exit (`PAGES/skills.html:135,143-149`). The Jog row's “re-drive” describes the relationship and offers no command (`:298`); the merge-cleanup example is its own recovery path (`:194-207`). The review-code summary links the canonical wait guard, preserves required failure and false completion, and points Rung 5 to the owner's path (`skills/2-daily/review-code-xyz/SKILL.md:260-288`). Its earlier diagram points to those tripwires (`:74-75`). The recorded hunks show focused edits and the legacy source links remain as scoped (`TESTS-RESULTS/2026-12-05+GH-1838/guard-diff-check.txt:16-31`; `PAGES/skills.html:74,110`).

- **4 · [Pass] The existing evidence rejects an unchanged branch and a fenced guard.** Baseline sanity matches are present, followed by positive markers with baseline exit 1 and candidate exit 0, negative markers with the reverse, and retained markers matching both revisions (`TESTS-RESULTS/2026-12-05+GH-1838/guard-markers.txt:4-67`). The placement control records candidate PASS (closing fence 68, guard 70, Rung 1 at 72) and in-fence mutation FAIL (closing fence 69, guard 68, Rung 1 at 72), while marker presence and heading-only ordering still pass (`:69-74`). The overbroad-wait control removes the exclusions (`:76-77`) and the source oracle rejects suppression of false completion or a required failed check (`TESTS-RESULTS/2026-12-05+GH-1838/guard-tabletop.md:22-24`). That tabletop explicitly labels itself the author's source walk, records expectations written first, quotes baseline red controls and labels preserved paths (`:1-12,14-24`). Its counts are textual dispositions. The walk measured no orchestration writes or dispatches (`:26-30`). A mandatory old relaunch establishes the attempted action; it does not establish a second writer actually started.

- **4 · [Should] Record the remaining accepted checks and correct the public-walk result.** Observed input: the plan requires a wait qualifier placement and retained five-item count at both revisions, plus a Workhorse handoff with unknown ownership (`PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:81,83-84`). The marker receipt records only the diagram placement and wait-exclusion mutation at `TESTS-RESULTS/2026-12-05+GH-1838/guard-markers.txt:69-78`. Tabletop c1/c2 enter at Rung 5 or cleanup, and f4 uses the terminal and parked cases (`TESTS-RESULTS/2026-12-05+GH-1838/guard-tabletop.md:14-15,21`). The consumer receipt at `TESTS-RESULTS/2026-12-05+GH-1838/guard-consumer-walk.md:16` groups both PAGES sections under a consistent verdict, which the concrete Workhorse-bullet input above contradicts. Affected scope: the existing evidence files and provenance. Fix: record the planned placement/count and unknown-writer handoff in the existing receipts, revisit the Workhorse bullet on the hold input, and refresh provenance for the revised evidence. Falsifier: the receipt records five tripwire items in both revisions and rejects a wait qualifier moved after item 1. The distinct unknown-writer handoff records zero repair dispatches, and the parked Workhorse bullet records a hold before any re-entry.

- **5–6 · [Pass] Scope and rating fit the change.** Both recorded path lists stay inside the allowlist and show no owner-skill, suite or registry path (`TESTS-RESULTS/2026-12-05+GH-1838/guard-diff-check.txt:40-61`). The receipt is pinned to the implementation revision and precedes the additional evidence/relay files. I used the supplied diff receipt for baseline comparison and did not independently enumerate Git deltas in this worktree. An immutable SQLite read of `releases.db` returned `(55, 45, 50, 70, None)`, agreeing with `releases.sql:1122,6850` and the rationale in `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:29-35`. The shared check uses the existing handoff and owner accounting (`skills/1-hourly/unstuck/SKILL.md:52,70,192`). No new mechanism is needed. The recorded evidence files are nonempty and match the hashes in `TESTS-RESULTS/2026-12-05+GH-1838/provenance.jsonl:1-9`. No suite or phase gate was run here. Exact-head clone qualification remains unverified in this turn.

VERDICT: FAIL
Basis: The canonical guard follows the owner contracts. The public Workhorse re-entry bullet still directs re-entry for a repaired parked lane that the owner requires to hold, and the evidence needs to record that path and the remaining accepted checks.

Handing off to Producer (claude-a) to correct the public Workhorse bullet, refresh the cited evidence, and return the candidate for review.

### Producer · Round 1 (claude-a)

Round 1 was a valid completed reviewer verdict (driver exit 5). Both open findings were verified and fixed; Pass items 1, 2, 3 (second), 4 (first) and 5-6 are accepted as written.

3. [Blocker] PAGES Workhorse bullet gave no owner-hold branch — **Implemented.** Verified: `skills/2-daily/workhorse/SKILL.md:360-366` says a parked lane stays held until the operator's firing confirmation, and my earlier PAGES wording only qualified the re-entry mechanism. `PAGES/skills.html` Workhorse "Orchestrator re-entry" bullet now ends: "...never a universal resume, and only when the owner allows it: a held, parked or terminal parent stays held." Commit `2873686690bfcf60fe37a80dba98d97663115415`. New tabletop row f5 reads that bullet alone on a repaired parked lane (hold, zero dispatches) and on an owner-authorized nonterminal path (state-specific re-entry), with the unchanged PR-head bullet quoted as the red control.
4. [Should] Record the remaining accepted checks and correct the public-walk result — **Implemented.** `guard-markers.txt` now records the wait-check placement and the five tripwire item openers at both revisions (5 and 5; wait check between the lead-in and item 1 at the head; a mutation moving it after item 1 fails the placement check while the phrase is still present). Tabletop row c3 records the Workhorse handoff with an unknown writer (zero repair dispatches). The consumer receipt item 3 now separates the two PAGES reads instead of grouping them under one verdict. Provenance refreshed (all hashes re-verified). Commit `b252b4cc2`. Tabletop counts remain textual dispositions; red-control wording now says "instructed, not measured" where it said "started".

Candidate for round 2: the three implementation files at commit `2873686690bfcf60fe37a80dba98d97663115415` (PAGES fix) with evidence at the commit that contains this block's parent. Nothing else changed in the three files since round 1. Handing off to Reviewer (codex) for round 2 of 3; the operator-override context in Setup still applies. Use a literal `Basis:` line after `VERDICT:`.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
