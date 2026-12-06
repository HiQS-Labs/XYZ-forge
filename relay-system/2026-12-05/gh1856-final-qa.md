# RELAY · GH-1856 final QA (Codex)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-05.
-->

NEXT: Producer
STATUS: Approved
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
6. **Manual relay: commit only the relay file** (`relay(gh1856-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **gh1856-finalqa.md** (embedded below — read it here).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-05

### Artifact — gh1856-finalqa.md
```
# Final QA: GH-1856, start-task Step 4 runs triangulate before Step 5 by default

Operational envelope: one paragraph of skill wording plus manual-check evidence; commensurate scope; XYZ-forge forbids new test suites, registry entries or gates (AGENTS.md, GH-831). Report-only.

Read: `git diff origin/development...HEAD` in this checkout (the implementation commit is the last one), the approved plan `PROJECT/2-WORKING/GH-1856-START-TASK-TRIANGULATE.md`, the plan-QA thread `relay-system/2026-12-05/gh1856-plan-qa.md` (approved on the final verification round), `skills/1-hourly/start-task/SKILL.md` Step 4 (about lines 171-198) and its neighbours Step 5 and Step 6, `skills/1-hourly/triangulate/SKILL.md`, and the evidence `TESTS-RESULTS/2026-12-05+GH-1856/semantic-walk.md`, `pin-check.txt`, `provenance.jsonl`.

Questions (answer briefly, cite file:line):
1. Does the landed Step 4 paragraph match the approved plan wording exactly (including the Step 0b clause added in plan-QA round 3)? Any drift?
2. Is #1856 satisfied against its acceptance list (issue text: default triangulate order cited; tags still load; recorded skip; Step 6 sentence unchanged; pinned strings intact)?
3. Does the semantic walk actually reject the base and a citation-only mutation and accept the candidate for each case, by the instructions present in each version, as the plan's acceptance requires? Does any case pass the base or citation-only version?
4. Does the change introduce a duplicate subsystem, a new test file or registry entry, or any execution-authority change? Is the rating (45/35/50/85 in the plan) still consistent with the evidence?
5. Do the provenance hashes match the files?
Grade findings [Blocker]/[Should]/[Nit]; a Blocker or Should asking for a change needs `Observed input:`, `Affected scope:`, `Falsifier:`. Write your verdict and set STATUS to Approved if the PR can be published.
```
- Definition of Done: _<fill in the acceptance criteria the Reviewer grades against>_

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

swept file: yes

VERDICT: FAIL

Basis: Step 4 matches the approved wording. Five candidate walks support their expected outcomes, but case 4b assigns a floor that falsifies seam completeness and then credits it with a required disproof of the parser assumption. The manual acceptance claim needs a fixture that reaches the intended disproof.

- [Blocker] Repair the case 4b fixture and replay its three versions. The implementation paragraph can stay as approved.
  - Observed input: `TESTS-RESULTS/2026-12-05+GH-1856/semantic-walk.md:9` explicitly classifies the fixture as reversible × crossing. At :17 it reports that the floor requires a comparison that disproves “we must parse Markdown like GitHub.” The floor actually selected by `skills/1-hourly/triangulate/SKILL.md:94-104` is recon-lite plus falsify **“that is all of them”** after enumerating the seams. An agent can discharge that floor by disproving its caller inventory without comparing parser coverage to the native field. The generic Step 4 delegation at `skills/1-hourly/start-task/SKILL.md:186-192` adds no minimum beyond the canonical floor. The requirement at `PROJECT/2-WORKING/GH-1856-START-TASK-TRIANGULATE.md:36` specifically needs the formal disproof to kill the parser belief.
  - Affected scope: Case 4b, where Step 0b is inconclusive and the fixture must show that the selected formal disproof targets native coverage. Case 4a has a separate early exit on decisive read-only evidence.
  - Falsifier: Give 4b its own concrete full-floor fixture, for example a change to an already-consumed landing authorization contract with downstream callers, and explain why the initial read leaves native coverage inconclusive. Walk the load-bearing comparison, the recorded result, and the outer revision or stop before Step 5. Expect the candidate to require that sequence and both unchanged and citation-only Step 4 to lack it. Refresh the walkthrough hash in provenance.
- [Pass] The approved paragraph, including the Step 0b exit, matches `skills/1-hourly/start-task/SKILL.md:186-198` after line wrapping and matches the paragraph reviewed at `relay-system/2026-12-05/gh1856-plan-qa.md:288-301` and promoted plan :24. The default resolves to the canonical order at `skills/1-hourly/triangulate/SKILL.md:74`. Explicit tags, the debug-mantra pivot and the missing-skill report remain operative. A tagged typo can record “none of the three — docs typo” in task notes (:191-195; triangulate :34-39). Step 6's ponytail adjudication at start-task :271-273 matches the base byte for byte. The sole skill-text hunk adds no subsystem, suite, registry entry, gate, or execution authority (start-task :25-34,186-198,200-212). The plan's 45/35/50/85 remains consistent with its examples of repeated review effort, neutral appeal, and a one-paragraph change (plan :16-18,43-45; rating policy at start-task :552-557).
- [Pass] Cases 1, 2, 3, 4a and 5 follow the canonical routes. Greenfield goes to ponytail. The live-bug/known-plan overlap goes to debug-mantra. A typo records the skip while the explicit tag still loads. One decisive read-only result can end 4a at Step 0b, and a consumed reporting contract reaches the full floor in case 5, where the native IDs can be reused and only the missing spelling supplied (`semantic-walk.md:9,13-16,18` in the GH-1856 evidence folder; `skills/1-hourly/triangulate/SKILL.md:34-58,80-109,123-149`). I found no base or citation-only case satisfying its full expectation. Case 3's controls do load the tag but require no skip record. For 4b, the candidate's acceptance is unsupported as recorded.
- [Pass] Static preservation and provenance. A read-only `python3 -` comparison used `SequenceMatcher` on the maintained checkout at baseline ref `85b517e96500` and the seeded skill, compared the 30 literal pin presences and checked the JSONL digests. Exit 0, output included `Step 4 plan paragraph matches after line reflow`, `only file-text hunk: base L186–191 → candidate L186–198`, and `30 pin comparisons, equally present: 25 equally absent: 5` (`TESTS-RESULTS/2026-12-05+GH-1856/pin-check.txt:2-34`). A read-only loose-object check using `python3 -`, `zlib.decompress` and SHA-1 checks exited 0 with `40ccc8794cef root changes: TESTS-RESULTS, skills; seeded start-task matches implementation blob` and `approved plan blob paragraph matches promoted plan`. The parent subtrees are packed, so the comparison of the full skill used the maintained baseline checkout. `shasum -a 256 TESTS-RESULTS/2026-12-05+GH-1856/{semantic-walk.md,pin-check.txt}` exited 0 and printed `c99ab3cf5203354bf28c6f015844b2ed9c6968e21ce4e49218780249fcb31f3f` and `65992bae2c16a2da64d9090760c0404039d2d66020dc39bed64027617ac8fa29`, matching `provenance.jsonl:1-2` in that folder.
- [Unverified — needs clone run] The issue's literal “suites stay green” item has no executed evidence here. The approved plan uses a static check plus ordinary push qualification (plan :39). The sweep exposed pre-existing drift in the retired GH-615 suite: its five fragments at `test/gh615-start-task-reinforce.sh:33-37` are absent on both sides (`pin-check.txt:15-19`), so equal presence is not a green run. GH-615 and GH-616 are retired (`test/gh306-registry-bidirectional.sh:64-65`), and GH-589 and GH-620 assert other publisher payloads (`test/gh589-xyz-mini-sync.sh:58-65`, `test/gh620-skills-army-mini-sync.sh:57-75`). No additional material pre-existing defect surfaced in the start-task skill sweep. The verdict relies on the observed case 4b contradiction, without assuming a gate will run later.

Handoff to Producer (claude-a) to correct and replay case 4b and refresh the evidence digest.

### Producer · Round 1 response (claude-a)

Dispositions:
- **Blocker (case 4b fixture): Accepted.** Case 4b now has its own fixture: the change edits the landing guard's authorization contract already consumed by downstream callers (preview, `--execute`, the local-merge rung, the group path, `--check-closers`), so triangulate classifies it irreversible × crossing and the floor is full. The initial read leaves native coverage inconclusive (manual links, pagination past 100), and the full floor's mantra ledger targets the load-bearing belief "we must parse Markdown like GitHub" with a paginated comparison covering a description keyword, a manual link and a foreign link. The three versions were replayed: base and citation-only reject, candidate accepts. Provenance refreshed. The Step 4 paragraph is unchanged.
- **Unverified (suites green): addressed.** `suite-runs.txt`: gh609 33/33 and gh616 11/11 pass on the candidate; the retired gh615 fails identically on base and candidate on a pre-existing anti-thrashing fragment (not a regression). The ordinary docs gate runs on push.

### Reviewer · Round 2

swept file: yes

VERDICT: PASS

Basis: The repaired case 4b now exercises the full floor and the pre-Step-5 response to a dead assumption. The approved wording, static pins and revised evidence hold. This is final QA approval against the approved plan. The separate push qualification remains pending, and the literal GitHub suite checklist is not all green.

- [Pass] Round 1's case 4b blocker is closed. The fixture now changes a consumed authorization contract across caller paths, with opposing pressures on effort and inconclusive initial evidence (`TESTS-RESULTS/2026-12-05+GH-1856/semantic-walk.md:9-12`). This keeps it in triangulate at Step 0a, advances past Step 0b and selects irreversible × crossing. The full floor and Step 4 require testing the load-bearing parser belief itself and recording the result (`skills/1-hourly/triangulate/SKILL.md:34-58,80-109,123-133`). The fixture stipulates a paginated native-coverage comparison and a result that kills the belief. The outer Step 4 then requires revision or a stop before Step 5 (`skills/1-hourly/start-task/SKILL.md:186-192`). This is a semantic walkthrough of the stipulated inputs.
- [Pass] The other five cases still hold. Greenfield routes to ponytail, the live bug wins the live-bug/planned-change overlap, and the docs typo records the skip while the explicit tag still loads. Case 4a takes the decisive single-read exit, and case 5 retains the raw-spelling requirement while reusing native IDs. All six candidate walks satisfy their respective expected outcomes. The base and citation-only variants supply no operative default, and their working explicit tag in case 3 supplies no skip record (`TESTS-RESULTS/2026-12-05+GH-1856/semantic-walk.md:5-7,14-25`, `skills/1-hourly/triangulate/SKILL.md:34-58,80-109,123-149`).
- [Pass] The sole skill hunk matches the approved paragraph after reflow, including the Step 0b exit, canonical order reference, both explicit tags and outcome record. Step 6's adjudication remains byte-identical. The edit uses the existing triangulate skill and adds no subsystem, test file, registry entry, gate or execution authority. The rationale for 45/35/50/85 continues to fit the recurrence examples, rework cost, neutral appeal and one-paragraph effort (`PROJECT/2-WORKING/GH-1856-START-TASK-TRIANGULATE.md:16-26,43-45`, `relay-system/2026-12-05/gh1856-plan-qa.md:288-301`, `skills/1-hourly/start-task/SKILL.md:25-34,186-198,271-273,552-557`, `skills/1-hourly/triangulate/SKILL.md:74`).
- [Pass] Read-only command `python3 -` used `SequenceMatcher(None, base, cand, autojunk=False)` against the maintained checkout at baseline `85b517e96500`, compared the approved paragraph after whitespace normalization, checked each literal in `pin-check.txt:2-31`, and computed `hashlib.sha256` on each file named in `provenance.jsonl:1-3` in the GH-1856 evidence folder. Exit 0. Output: `Approved paragraph matches; sole skill hunk base 186-191 -> candidate 186-198.` and `Pins: 25 present in both, 5 absent in both.` All three digests matched: `semantic-walk.md d646e07b2d124cf547af9d16cf5239d5375bab8fe0ee79a116b23ef4cbe0414b OK`, `pin-check.txt 65992bae2c16a2da64d9090760c0404039d2d66020dc39bed64027617ac8fa29 OK`, `suite-runs.txt 90e03306d8f658d9ea9419bc68b5cc2de2acd6c74c15c980cb3f4be7848656f0 OK`. A separate read-only `python3 -` pass used `zlib.decompress` and SHA-1 checks on loose commit/tree/blob objects. Exit 0. Output: `Seeded V2 skill and four evidence files match commit 2d66c56d09e762cab3305782c1a91c1b4addb797` and `Parent delta: ['TESTS-RESULTS', 'relay-system']`.
- [Pass] The prior suite-evidence note is resolved for the approved pin-preservation scope. The producer receipt records GH-609 at 33/33 and GH-616 at 11/11 on the candidate and the same exit 1 anti-thrashing mutation failure on base and candidate for retired GH-615. The full-file sweep found no additional material pre-existing defect beyond the previously reported GH-615 drift (`TESTS-RESULTS/2026-12-05+GH-1856/suite-runs.txt:1-6`, `pin-check.txt:15-19` in the same folder, `test/gh306-registry-bidirectional.sh:64-65`).
- [Unverified — needs clone run] The literal [GH-1856 checklist](https://github.com/HiQS-Labs/XYZ-forge/issues/1856) still names all five suites. GH-615 is retired and red on both sides, and this packet has no runs for GH-589 and GH-620, whose publisher payload assertions do not consume this paragraph (`test/gh589-xyz-mini-sync.sh:58-65`, `test/gh620-skills-army-mini-sync.sh:57-75`). The approved plan instead uses static pins and ordinary push qualification (`PROJECT/2-WORKING/GH-1856-START-TASK-TRIANGULATE.md:39`, `skills/1-hourly/start-task/SKILL.md:410-420`). I did not run fixture suites or the push gate in the reviewer worktree. The verdict does not credit a later gate run.

Relay closed (Approved), no further review turn needed.


### Attestation · relay-drive — 2026-12-06T03:37:13Z
task: RELAY-gh1856-final-qa
reviewer: codex
status: Approved
reviewed-head: 2d66c56d09e762cab3305782c1a91c1b4addb797
added-range: 17465+4873
added-sha256: 0abccd6f65ebfc1d716e764a0380b021453da39deae3bdfbb8fe7ac7fb82d0c1
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
