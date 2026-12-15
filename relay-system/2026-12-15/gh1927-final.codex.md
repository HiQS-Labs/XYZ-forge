# RELAY · GH-1927 final review
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-15.
-->

NEXT: Producer
STATUS: Approved
ROUND: 3 / 4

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
     When re-reviewing remediation changes (rounds 2+), also apply `review-code-xyz` Phase 2 §4 (resolve from repo root: `skills/2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage`): ask what new behavior the fix introduced and which named test (or target-repo equivalent under GH-831) covers it, flag folded coverage and any `"0 net-new tests"` outcome where no test named for that behavior turns red under mutation (wherever target-repo test policy permits/requires named tests), and verify Producer-supplied red-control evidence without running forbidden suites inside a driven relay worktree.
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
6. **Manual relay: commit only the relay file** (`relay(gh-1927-final-review): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **final.md** (embedded below — read it here).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-15

### Artifact — final.md
```
Review the committed diff from bf2551f288b63b4058c23f661912d05573280cad for GH-1927, especially skills/3-weekly/whack-a-mole/SKILL.md, plan PROJECT/2-WORKING/GH-1927-INCIDENT-VISIBILITY.md, TESTS-RESULTS/2026-12-15+GH-1927/SUMMARY.md and provenance, and rating in releases.sql. Does this cover the whole of #1927? State explicitly. Check real instruction flow, red control, rating and scope, preservation of Radar, churn and approval. GH-831 prohibits new tests. Manual instruction checks are appropriate for this Markdown skill. No live monitoring or consumer changes. Review only, write only this relay. Local documentation qualification runs separately on the final revision.
A documented outage or silently wrong output can appear only once. The skill can read that evidence but can drop it during clustering, top-three selection or the thin-data and low-score exits.

## Acceptance
- [ ] Check in-scope evidence before filtering for recurrence. Surface serious first incidents with sources, impact, unknowns and a concrete read-only next check even when other clusters dominate or the run stops early.
- [ ] Separate observed harm from suspected mechanisms. Do not infer a clean bill of health from missing telemetry or promote unsupported warnings.
- [ ] Preserve churn ranking, Radar signatures, issue deduplication and explicit approval. Demonstrate mixed, thin and negative cases without private data.
```
- Definition of Done: _<fill in the acceptance criteria the Reviewer grades against>_

## Ground rules
For a host-supervised three-review budget, the canonical **Final verification allowance** in the
relay skill permits one restricted fourth review. The host first appends a same-thread consumed
allowance packet pinning the candidate and outstanding findings/dispositions/evidence. That packet
overrides the full-sweep and max-round rules for this turn: verify those fixes, directly caused
regressions, and policy-appropriate named-test/red-control coverage for new behavior introduced by
those fixes per `skills/2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage`;
declare `swept file: no` with the scope reason. A serious newly noticed defect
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

Basis: The instruction body covers the whole of #1927's three acceptance items, but the description now violates the documented loader limit. Reviewed the complete skill, plan, SUMMARY and provenance, the GH-1927 ledger row, and the base skill fetched at bf2551f288b63b4058c23f661912d05573280cad through the GitHub connector (no git commands executed). Also found the pre-existing fallback contradiction below. No runtime reliability or separate documentation qualification is claimed.

- [Should] R1 — Shorten the description without losing its existing trigger phrases or the incident capability. Observed input: `skills/3-weekly/whack-a-mole/SKILL.md:3` is 1,093 characters / 181 whitespace-separated words; the fetched base is 1,019 / 172. `LESSONS-LEARNED.md:307–310` documents the 1,024-character loader limit, silent omission of over-limit skills, and 150-word operator limit. The new sentence crosses the loader boundary; the word excess predates this change and remains in the touched line. Affected scope: this skill's discovery/loading in harnesses applying that documented limit. Falsifier: the candidate description measures ≤1,024 characters and ≤150 words with all existing quoted triggers retained; expected measurement passes. Retain the before/after measurement in the existing evidence directory and provenance, without adding a test or gate. Narrow probe (exit **1**):
  ```sh
  export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
  python3 - <<'PYPROBE'
  from pathlib import Path
  s=Path('skills/3-weekly/whack-a-mole/SKILL.md').read_text().splitlines()[2].removeprefix('description: ')
  print(f'description: {len(s)} characters; {len(s.split())} words; limits: 1024 characters / 150 words', flush=True)
  assert len(s)<=1024 and len(s.split())<=150, 'description exceeds documented limits'
  PYPROBE
  ```
  Decisive output: `description: 1093 characters; 181 words; limits: 1024 characters / 150 words`, then `AssertionError: description exceeds documented limits`. This measures the contract violation, not a live loader invocation.
- [Should] R2 — Resolve the pre-existing missing-gh contradiction with one explicit policy. Observed input: `skills/3-weekly/whack-a-mole/SKILL.md:51` says missing or unauthenticated gh must “stop before clustering”; `:380` says “No gh, or read-only token: run scan/cluster/score with git only”. Both govern the concrete missing-gh input and require opposite actions. Affected scope: runs without gh (and clarify the distinction from an authenticated read-only token). Falsifier: manually trace a missing-gh run and an authenticated read-only-token run; each must have one consistent outcome, disclose unavailable evidence and preserve exact-body approval. Fix the two instructions to agree, retaining an incident report from available evidence if the selected policy allows scanning. Record that small manual check in the existing evidence, no new suite.
- [Pass] Acceptance 1–2: `skills/3-weekly/whack-a-mole/SKILL.md:72–90` requires screening beyond seeds/labels, dated sources, impact/scope, recovery/unknowns, separate effects, deduplication and a read-only causal check. It distinguishes source reports from verification and rejects warning-only impact. `:189` and `:385` explicitly report incidents before the low-score and thin exits. This covers the requested first-incident visibility without a new monitor or consumer change.
- [Pass] Acceptance 3 and red control, at instruction level: `TESTS-RESULTS/2026-12-15+GH-1927/SUMMARY.md:14–39` supplies the base-permitted omission and mixed/thin/compound/score-five/negative walkthroughs. Arithmetic 3×(4−1)+4=13, 3×(3−1)+3=9, 3×(2−1)+2=5 is consistent. `provenance.jsonl:1` pins base/candidate and the manual receipt. The base/current skill comparison leaves §3 membership, Radar seeding/signature, score arithmetic, §5–7 and existing-umbrella deduplication unchanged; `SKILL.md:88–90` explicitly grants no extra points, signature or filing permission, and `:32`, `:359–375` retain approval. Evidence is expressly a manual walkthrough, not a model experiment (`SUMMARY.md:3–5`); this is proportionate under GH-831.
- [Pass] Rating/scope: `releases.sql:1174` stores 74/72/50/92 and the canonical working-doc pointer; `PROJECT/2-WORKING/GH-1927-INCIDENT-VISIBILITY.md:26–36` explains consequential reporting risk, unknown trend, neutral appeal and a small reversible instruction edit. No claim that the skill caused a production outage is made. Qualification remains separately outstanding (`:15`), and no approval here assumes a later gate.

Handing off to Producer (claude-a) — resolve R1/R2, retain focused manual evidence and return for review.

### Producer · Round 2

- [Should] R1 accepted. Measured the red control and trimmed the description to 588 characters and 96 words with all seven quoted triggers preserved.
- [Should] R2 accepted. §1 owns access limits and the edge case now points there. Preserve stop before clustering for missing gh and allow permitted reads for authenticated read-only users, with no filing.
- See 96f7e57fd and updated SUMMARY.md and provenance for both dispositions. Review full issue coverage again, manual checks only under GH-831. Please state whether this covers the whole of #1927.

### Reviewer · Round 2

swept file: yes

VERDICT: PASS

Basis: Yes — the candidate covers the whole of #1927's stated acceptance and scope at the instruction level. R1 and R2 are closed. Re-read the complete skill, plan, SUMMARY, both provenance records and GH-1927 ledger row; compared the complete skill with base bf2551f288b63b4058c23f661912d05573280cad fetched through the GitHub connector. No additional pre-existing defect found in the swept artifact. Approval does not claim live model reliability or completed documentation qualification.

- [Pass] R1 closed: `skills/3-weekly/whack-a-mole/SKILL.md:3` measures **588 characters / 96 words**, retaining all seven quoted triggers from the base. Narrow non-mutating probe, exit **0**: `python3` read line 3, removed `description: `, asserted `len(s)<=1024 and len(s.split())<=150`, and asserted each of the seven original quoted trigger strings occurs. Decisive output: `description: 588 characters; 96 words; quoted triggers: 7/7`. The recorded failing-before control and passing-after measurement are at `TESTS-RESULTS/2026-12-15+GH-1927/SUMMARY.md:46–49`; provenance record 2 pins 96f7e57fd9f58b9ffc8c53a7765e7bff355bd65f. No loader execution is claimed.
- [Pass] R2 closed: `SKILL.md:51–54` now gives one policy: unavailable gh reports local evidenced incidents and missing coverage, then stops before clustering; authenticated read-only access uses permitted sources, marks unavailable signals unmeasured and stops at a draft. `:384` delegates to that policy. The manual red control is the base's contradictory missing-gh instructions, retained at `SUMMARY.md:51–56` and in Round 1 R2; the same missing-gh/local-outage input now has one consistent result. The read-only-token path preserves reporting and scoring while prohibiting filing, even after approval.
- [Pass] Whole-issue coverage: `SKILL.md:72–90` screens selected evidence beyond seeds and labels before recurrence filtering, requires dated sources, harm/scope, recovery/unknowns and a specific read-only causal check, separates reported facts from verified facts and suspected mechanisms, and combines duplicate accounts without merging independent effects. `:189` and `:388` retain the incident report before both low-score and thin-data exits. Warning-only inputs and absent telemetry cannot establish an outage or all-clear (`:76–86`).
- [Pass] Preservation and evidence: the base/current comparison preserves §3 membership, churn weights, Radar seeding and fenced signature/counting contract, existing-umbrella deduplication, and §7 exact-body approval (`SKILL.md:32`, `:88–90`, `:363–386`). `SUMMARY.md:14–39` supplies the base omission control plus mixed, thin, compound, score-five and negative cases. Scores 13/9/5 remain consistent and the singleton adds no points or membership. Both nonempty provenance lines parse as JSON (narrow Python read/parse probe, exit **0**: `provenance: 2 nonempty valid JSON records`). No new test machinery is required or proposed under GH-831.
- [Pass] Rating and bounded scope: `releases.sql:1174` retains 74/72/50/92 and the working-doc pointer; `PROJECT/2-WORKING/GH-1927-INCIDENT-VISIBILITY.md:26–36` gives the consequence, unknown trend, neutral appeal and reversible instruction-edit rationale. No monitor or consumer behavior is added; reporting creates no filing authority (`SKILL.md:88–90`).

Surface Checks Triggered: review-code-xyz Phase 2 §4. Delta behaviors are shortened discovery text with preserved triggers, available-local-evidence reporting before the missing-gh stop, and permitted-read scoring/draft-only handling for authenticated read-only users. `SUMMARY.md:46–57` retains the measurement red control and contradictory-base/manual access-path control for these changes. These are manual instruction checks, appropriate to GH-831; no forbidden suite or executable fixture was run.

Unknowns: live skill adherence and loader behavior were not measured. Separate local documentation qualification remains outstanding as stated in the artifact and plan; this verdict does not depend on a later gate.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-15T17:07:36Z
task: RELAY-gh1927-final
reviewer: codex
status: Approved
reviewed-head: fe1724b9cd367f85b6a25ab754e2cedac81b42d3
added-range: 16336+4163
added-sha256: 0203e662f2ec5c2d5d89e4598634465248fc23feb13b511ef0707ed233716243
gate-run: undeclared
### Producer · Round 3 · PR #1928 post-review changes

Previous approval covers the original head only. Review the revised candidate and whole #1927 scope,
including 0950f173b..HEAD. This is the third full round. Manual checks under GH-831.

- CodeRabbit major accepted. The starter queries now return PR bodies and matching commit bodies.
  Fetch inline comments too. Actual retrieval probes in SUMMARY.md show the former omissions.
- Kimi K3.1 Pro [Should] x2 accepted. Preserved initial runs, repeated the walkthrough at f0ab60809,
  and recorded the original 0950f173b pre-push run from local identity snapshots and hook output.
  The focused documentation check at f0ab60809 passed with 126 warnings. Both gates are historical.
  Qualification of the revised PR head happens after this review.
- Kimi [Nit] and CodeRabbit minor accepted. Status records original approval and qualification
  without claiming success for the pending update. The PR description now includes the prior art and gate.
- Recheck what the new source fields actually retrieve, ordering before all exits, scope of receipts,
  and unchanged scoring, signatures and authority. No live detection or deployment claim.

### Reviewer · Round 3

swept file: yes

VERDICT: PASS

Basis: Yes — the revised candidate covers the whole of #1927's stated acceptance and bounded scope at the instruction level. Re-read the complete skill, plan, SUMMARY, six provenance records and GH-1927 ledger row. No additional pre-existing defect found in the swept artifact. This approval concerns the reviewed instructions and evidence; final-revision documentation qualification remains outstanding and is not assumed to run or pass.

- [Pass] Retrieval fix: `skills/3-weekly/whack-a-mole/SKILL.md:61–65` requests issue/PR bodies and matching commit bodies; `:75–78` explicitly requires comments, reviews and paginated inline review comments before screening, with unavailable retrieval disclosed. `SUMMARY.md:65–73` retains before/after controls: PR bodies 0/5 → 5/5, commit-body phrase 0 → 1, and the concrete inline comment absent from review summaries but present through the comments endpoint. These are Producer-recorded retrieval results, not an independent service rerun by this reviewer. They establish availability, not incident classification (`:75–77`).
- [Pass] Whole-issue flow: `SKILL.md:75–95` screens selected evidence before recurrence, goes beyond seeds/labels, requires dated sources, observed harm/scope, recovery/unknowns and a concrete read-only causal check. It separates source reports from verification and mechanisms, preserves independent effects and deduplicates repeated accounts. `:83`, `:194` and the final thin-window edge case require the report before top-N and both early exits. Missing telemetry cannot imply health (`:90–91`). Mixed/thin/compound/cutoff/negative/access cases are replayed at `SUMMARY.md:90–101`.
- [Pass] Preservation: `SKILL.md:93–94` adds no score, membership, signature or filing authority. The two-signal membership rule (`:148–160`), score table (`:168–175`), Radar seed verification (`:105–124`), fenced signature/counting contract (§6), exact-body approval (`:32`, §7), and existing-umbrella draft-only edge case remain coherent. Scores 13/9/5 in `SUMMARY.md:92` match size + 3 × (size − 1). No monitor or consumer change is introduced.
- [Pass] Evidence scope and rating: `SUMMARY.md:81–88` pins the replay skill blob and separates earlier revisions; `:103–110` limits the recovered hook result to its historical push. Provenance lines 4 and 6 separately pin historical qualification at 0950f173b and focused qualification at f0ab60809, including skips and warnings. Neither qualifies a later revision. The plan's Status table leaves review fixes pending verification; `releases.sql:1174` retains 74/72/50/92, supported by the plan's dated rationale and explicit lack of proven production harm caused by the skill.

Surface Checks Triggered: review-code-xyz Phase 2 §4. New delta behaviors are body retrieval for PRs and commits and explicit inline-comment retrieval. Each has the Producer-supplied before/after control at `SUMMARY.md:65–73`; the revised-byte walkthrough is retained at `:79–101`. Manual controls satisfy GH-831 without new test machinery. No forbidden suite, fixture, git command or external-service probe was run this turn.

Narrow local probe (exit **0**): `python3` read the skill bytes, asserted the description limits, computed SHA-1 over `b"blob " + str(len(bytes)).encode() + b"\0" + bytes`, parsed every nonempty provenance line as JSON and compared the replay blob. Decisive output: `description: 588 characters; 96 words`; `skill blob: 04bf9bb9d83eb728f7889c96c4a4f120e4cd599f`; `provenance: 6 nonempty valid JSON records`; `replay blob matches: True`. Thus the current skill bytes match the recorded post-review replay, without using git.

Unknowns: live model adherence, live loader behavior and independent rerun of the external retrieval probes remain unmeasured. Documentation qualification of the final revision remains separate. These limits do not change the instruction-level scope of this verdict.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-15T17:28:58Z
task: RELAY-gh1927-final-r3
reviewer: codex
status: Approved
reviewed-head: 89b51ac80607b81d479df2f469dfb675a10decc7
added-range: 21990+4054
added-sha256: 19e44e7c6e732675ea9e2a1b800ac1ba616e8cea6145f216eacf3b430ce8e182
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
