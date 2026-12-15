# RELAY · GH-1932 final QA continuation — cumulative review2 of3
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-15.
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
6. **Manual relay: commit only the relay file** (`relay(gh-1932-final-qa-continuation-cumulative-review2-of3): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: _<fill in the repo-relative path(s) the turn reviews>_
- Reviewer: codex   ·   Producer: codex-host
- Started: 2026-12-15
- Definition of Done:
Review the complete committed diff from origin/development, full skills/2-daily/merge-prepare/SKILL.md, PROJECT/2-WORKING/GH-1932-CLEANUP-OFFER.md, manual/provenance receipts under TESTS-RESULTS/2026-12-15+GH-1932, approved plan relay, and relevant merge-cleanup handoff/allowlist/closure rules. Issue1932 asks for an offer to run actual merge-cleanup on the surviving merge-plan issue after publication/duplicate choice, with explicit acceptance and preserved exact pins/holds/reviews/freshness/closure consent; empty queues must be honest.
This is a small instruction-only change; no driver/deploy/gate behavior changes are intended. Grade against those requirements and commensurate complexity. No new tests/suites/registry or speculative mechanisms. You may run narrow read-only probes; never run test suites or execute cleanup, push or merge.
Questions:
1. Does Step11 make the actual skill offer at the right point, name repository/issue/URL, and avoid treating the issue number as a PR? Does decline/no answer/unattended operation preserve nonexecution?
2. Does acceptance carry the exact narrowed full-SHA ordered selection, caller-cleared explicit opt-in, holds/reviews, real primary and mode; does movement require renewed rulings? Is separate --closes consent intact?
3. Do empty/blocked and duplicate-unresolved paths honestly explain why nothing can land, without empty selectors or implied READY status?
4. Are main/adjacent smoke and baseline/removal red controls actually retained, nonempty and accurately labeled as prose verification rather than live merges? Any new behavioral delta requires a relevant red control under GH-831, never new test machinery.
5. Does full diff stay surgical/DRY, retain truthful prior failures and rating55/40/50/95, keep generated deployment untouched, and avoid scope/authority expansion? Flag any new test file or hidden writer.
6. Can the proposed implementation satisfy the whole of issue1932? Say explicitly, and distinguish implementation approval from pending exact-commit qualification/push/PR publication.
Budget: this is cumulative final review2 of3; the original final review failed containment and is retained byte-for-byte in prior-final-relay.md.gz with a pointer under relay-system. Its claimed PASS is INVALID. A same-token replay dispatched no review. This continuation on the fresh full-clone coordinator does not replenish budgets; at most one ordinary final review remains after this turn. The earlier failure does not qualify for a fourth-review allowance. No token was reaped/reseeded and original evidence remains. Plan QA consumed2/3, with the passing same-token corrected round attested; do not relitigate closed plan-process findings without new evidence.
Review thread is the sole writable artifact. Use one ### Reviewer · Round2 block with no nested ### headings (####/bold allowed). Cite source/evidence and include swept file: yes/no. Preserve all substantive earlier text. End with VERDICT: PASS|FAIL|PARKED and nonempty Basis. An attested PASS is required before publication; no code or merge approval is inferred from missing checks. No supplementary source may be edited to make the review pass.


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

### Reviewer · Round2

swept file: yes

Reviewed the complete committed tree delta from cached origin/development `566e4ee90e849c4d6b8faf7093d1b1ed0a043846` to candidate `e7cbcfbf6d7b08f66d86c57954e3ae3b8dcf3ae0`, the full merge-prepare skill and working plan, retained receipts, approved plan relay, and relevant cleanup contracts. Read Git objects directly with Python/zlib; no Git command, suite, executable fixture, cleanup, merge or publication ran. This is an Easy, removable instruction change. No additional pre-existing defect was found in the full touched instruction/document sweep.

- [Pass] The offer follows successful publication/caller rulings and successful duplicate-survivor rerun, identifies repository/issue/URL and offers the actual skill. Decline, silence and unattended planning leave cleanup unexecuted (`skills/2-daily/merge-prepare/SKILL.md:116–126`). Existing duplicate ambiguity remains a stop (:65–70, :150–151); the plan issue is expressly not a PR selector (:125–126).
- [Pass] Step7's transitive narrowing and full-SHA caller-cleared explicit selection survive (:82–105, :122–126). Acceptance resolves the real primary, dry-runs the exact ordered selection, preserves holds/reviews/Slow Path/mode and refreshes rulings on head/base movement (:132–139). This delegates to existing primary and allowlist controls (`skills/2-daily/merge-cleanup/SKILL.md:195–221`, :320–328), without a second writer or expanded landing authority.
- [Pass] Empty/blocked queues say “Nothing can land,” explain eligibility and forbid empty selectors (:127–131). Closure consent remains separately explicit and tied to live qualified references (:140–144; cleanup :336), including no inferred closure of the surviving plan issue.
- [Pass] GH-831 manual evidence is nonempty and correctly limited to instruction behavior: `TESTS-RESULTS/2026-12-15+GH-1932/manual.md` names eight candidate/baseline/removal outcomes and main/adjacent walkthroughs; `provenance.jsonl` records eight witnessed controls and explicitly says “prose verification; no runtime merge or deployment.” Surface Checks Triggered — review-code-xyz Phase2 §4: the new behavior is the offer/acceptance handoff and its seven associated boundaries; manual baseline/removal controls cover these, with no new suite or folded test. Independently replayed narrow `python3 -B` read-only object/phrase probe (exit0): after asserting nonempty baseline and Step11, for each phrase ran `assert c in step and c not in old and c not in new.replace(step,'')`, with `checks=['surviving issue','decline, no answer','full head SHAs','Nothing can land','real primary','integration branch changed','does **not** confirm issue closures','On acceptance, enter']`. Decisive output: `CLAUSE CONTROLS 8/8 candidate PASS baseline RED removal RED; description chars 825 words 127`. These lexical witnesses support the manual reading, not runtime agent compliance. Initial probe import of unavailable `yaml` exited1; the successful rerun used only standard-library reads and explicit description folding.
- [Pass] Complete changed-path comparison contains the single skill, working plan, GH1932 evidence/relay files and releases DB/SQL only: no new test, hidden executable writer, generated deployment or driver change. The skill diff is the description, introduction and Step11; pre-existing steps remain intact. `releases.sql` adds only GH1932 pickup/in-progress and corresponding generation/receipt/events. Read-only `sqlite3.connect('file:releases.db?mode=ro',uri=True)` query `select rating_pri,rating_sev,rating_appeal,rating_effort,status_label from roadmap_items where gh_number=1932` exited0: `[(55, 40, 50, 95, 'in-progress')]`, matching the plan's retained rating.
- [Pass] Prior failure remains truthful: `gh1932-prior-final.codex.md` explicitly invalidates the earlier PASS; the archived relay retains its failed-turn system notice. `gzip.decompress` plus SHA256 (exit0) returned `28448` bytes and `86c8850ebf1450aa5e6d4d6f6c0b1d3edb656b51db718c08c33e733b280a7699`, matching the pointer and provenance. The plan relay retains both failed and passing turns and its Approved attestation on `64bb22952c6eabb2340cfdce2959808dab69ddb3`. No closed plan-process finding is reopened; final review2/3 is consumed by this turn.

Unknowns/limits: two optional attempts to reconstruct the normalized SQL dump in memory failed (exit1: missing schema_migrations, then normalized repo_gid mismatch); neither is evidence of a DB defect or full DB consistency qualification. The task-specific rating was independently read, but full PRS consistency remains covered only by the retained Producer report. Exact-commit gates, fresh remote state, private checkout-manifest completeness, push and PR publication were not independently established here. No later gate is assumed.

VERDICT: PASS
Basis: The implementation can satisfy the whole of issue1932 as specified: an explicit actual-cleanup offer on the surviving plan, preserved selection/consent/freshness boundaries, and honest empty queues. Source inspection and retained/replayed manual red controls support instruction-level implementation approval. Exact-commit qualification, push and PR publication remain pending; this approves no merge, deployment, live cleanup or issue closure.

Relay closed (Approved), no further reviewer turn needed. Producer (codex-host) acts next on exact-revision qualification and publication within the existing authorization and cumulative budgets.


### Attestation · relay-drive — 2026-12-15T20:44:52Z
task: RELAY-GH1932-FINAL-CONTINUATION
reviewer: codex
status: Approved
reviewed-head: e7cbcfbf6d7b08f66d86c57954e3ae3b8dcf3ae0
added-range: 12721+5517
added-sha256: b86cf7ca40e9598c154b6525acda48578f2344e9e532ae80567c20f67f50fa07
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
