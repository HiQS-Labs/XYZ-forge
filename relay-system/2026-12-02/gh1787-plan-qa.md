# RELAY · GH-1787 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-02.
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
6. **Manual relay: commit only the relay file** (`relay(gh1787-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1787-RECEIPT-FRESHNESS.md` (the plan; no skill text written yet). Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1787 (the plan's "Observed problem" and "Plan" carry its asks).
- Reviewer: codex   ·   Producer: author
- Started: 2026-12-02
- Operational envelope: a review skill used from a developer CLI on a single repository; documentation only; surgical, DRY, commensurate. Repo rule AGENTS.md "No new tests" (GH-831): no new suite, no registry entry, no new pin (`test/gh778-review-code-skill.sh` is EXEMPT); verification is a recorded manual check under `TESTS-RESULTS/`. Grade against the stated requirements, not speculative machinery. Surfaces touched: one Markdown skill file. No tests, runtime, locks, deploys, cursors or wrapper layers change, so none of the surface-triggered checks (TOCTOU, warm-state, test honesty, resume keys, native capability) applies; say so if you disagree.
- Source files to read: `skills/2-daily/review-pr-xyz/SKILL.md` (whole file; the claim table is at 106-126, Phase 4 at 158-184), `utils/py/relay_attest.py` (33-38, 474-529), `utils/py/hosted_lane_publish.py` (50-56), `test/gh306-registry-bidirectional.sh` (55-66), `relay-system/2026-11-23/gh1587-final-qa-v2.md` (160-170), `TESTS-RESULTS/2026-11-23+GH-1587/provenance.jsonl` (line 5), `AGENTS.md` ("No new tests", "Verified beats plausible").
- Definition of Done (grade the plan against these):
  1. A review-pr-xyz report says when a cited run does not cover the reviewed head (`Invalid — stale`) and when a receipt does not show what its label says, using the existing verdict words.
  2. The freshness rule is sound: ancestor first, then a whole-tree diff minus an explicit exclusion list; a missing or non-ancestor SHA is `Unverifiable`, never `Valid`.
  3. It extends the existing Evidence claim row in one file. No new row, verdict word, script, gate or pin.
  4. Falsifiable verification exists, including an observed rejection of the unchanged candidate on #1588's SHAs.
- Questions:
  1. First, under **What this proposes** / **How the existing system works, per this document** (2-5 sentences each, plus **What it's not**), paraphrase the plan from the plan document alone before reading any source. Then answer the rest as source-backed.
  2. Are the plan's file:line anchors and its four witnessed commands true at this checkout? Run the four commands. Cite what you observe.
  3. Is the freshness rule sound as written? What does a whole-tree diff minus the excluded paths still miss (environment, flags, untracked inputs), and is the plan honest about that? Is `Invalid — stale` under the existing Invalid verdict the right shape, or does the Ladder (line 55) or Early exit (122-126) need an edit the plan omits?
  4. Is the exclusion list right? `candidate_ok()` excludes only `relay-system/`, the relay file and two phase records; the plan also excludes `TESTS-RESULTS/`, `PROJECT/` and the ledger and view files. Does that hide a change a reviewer must see, and is "list changes under `PROJECT/` and `TESTS-RESULTS/`, they do not make a receipt stale" enough?
  5. Is the provenance rule usable? What fields must a receipt carry for a reviewer to apply it, and does any existing producer fail to write them? The plan says "no producer change is needed" because a missing field degrades to `Unverifiable`. Is that a defensible reading of the lesson "ship a gate's producer with the gate"?
  6. What prevents the unchanged candidate (the skill as it is today) from being reported as delivered, and where is the observed rejection? Is the base-text-versus-new-text reading on #1588 a sufficient red control?
  7. Is the plan surgical and DRY? Flag any needless machinery, and say whether the Phase 4 example row and the early-exit sentence earn their lines. Is anything in issue #1787 missing from the plan?
  8. Are the ratings grounded (`pri 75 / sev 60 / appeal 50 / effort 90`), the recurrence claim supported by the two windows, and appeal neutral?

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

Extend the existing Evidence claim so a reviewer checks both the revision a cited run covers and what the receipt shows about the run. The plan compares the receipt revision to the review target after an ancestry check, allows certain record changes, and uses the existing Invalid verdict with a stale reason for a run that no longer covers its target.

**How the existing system works, per this document**

The skill validates seven claim types and sends Evidence claims to a suite rerun or an actual check run. The plan says it lacks an explicit freshness or provenance check. The relay attestation code already uses ancestry and a tree diff for its separate candidate decision.

**What it's not**

The proposal is confined to the review skill and recorded manual verification. It introduces no executable gate or new claim type and delegates no decision about whether a post-review change was safe.

- [Blocker] The proposed text confuses an absent Reviewer declaration with proof that a gate did not run. **Observed input:** GH-1787 plan:99–102 says “`gate-run: undeclared` means no gate ran.” `utils/py/relay_attest.py:319–327` emits `undeclared` when the Reviewer did not declare a gate. The same trailer independently emits a configured driver gate and its exit at `:341–349`. A read-only `python3 -` AST probe loaded only `_text`, `declared_gate_run`, `trailer_text` and their two constants, then called `declared_gate_run(b"VERDICT: PASS")` and rendered a record with that result, `gate_cmd="recorded-check"` and `gate_exit=0`. Exit 0, output `gate-run: undeclared` and `driver-gate: exit 0 — recorded-check` together. **Affected scope:** attestation-based claims about gate execution, including independent driver gates. **Falsifier:** apply the wording to that trailer and to #1588's trailer at `relay-system/2026-11-23/gh1587-final-qa-v2.md:162–169`. The first records a passing driver gate and no Reviewer declaration. The second records no gate evidence in that trailer. State both outcomes explicitly.

- [Blocker] An unchanged tree cannot make an overstated claim Valid. **Observed input:** GH-1787 plan:92–102 makes diff exit 0 yield **Valid** before provenance gets its own verdict. The real #1588 Final-QA receipt at `relay-system/2026-11-23/gh1587-final-qa-v2.md:162–169` is fresh at `ca92a0c02` according to the green comparison below, and the trailer has only a Reviewer approval, with no qualifying-gate result. The current skill requires one verdict per claim at `skills/2-daily/review-pr-xyz/SKILL.md:116–120`. The plan also assigns Unverifiable for missing role fields at :72 while :99–102 calls a wider label Invalid without distinguishing unknown from contradicted. **Affected scope:** any claim whose receipt matches the tree but establishes only some of the claimed role, stage, execution mode or gate outcome. **Falsifier:** the green #1588 pair supports “Final QA approved” but cannot validate “qualifying gate passed” using that trailer alone. Make exit 0 a freshness result and issue one claim verdict after both checks. Use Invalid for a mislabeled receipt or contradicted claim and Unverifiable for an execution claim whose evidence is absent or incomplete. A usable receipt identifies its tested/reviewed revision, stage and scope, actor and role, and the result. Where the claim depends on them it also needs command, execution mode and skip flags, or linked evidence for those facts. Map existing field spellings such as `reviewed-head`, `reviewed_head` and `candidate_sha` by meaning. The smoke row at `TESTS-RESULTS/2026-11-23+GH-1587/provenance.jsonl:5` lacks Producer identity and mode. The linked transcript names `claude-a` at :74, while the referenced driver log is the Reviewer's. Report only what those sources establish. No producer change is required for this advisory workflow if an unknown remains Unknown, consistent with the automated-gate failure described in `LESSONS-LEARNED.md:38–54`.

- [Blocker] The exclusion list suppresses changes to actual reviewed or tested inputs. **Observed input:** GH-1787 plan:97–108 says changes anywhere under `PROJECT/` cannot make a receipt stale. This plan itself lives there and is the exact artifact of this relay. The plan also requires a PDDA run at :114, while `utils/pdda/pdda.sh:1039–1048` puts `PROJECT/PDDA.md` in the gate's default governed input set. `hosted_lane_publish.py:49–56` defines a publisher's artifact allowlist. Its `releases.db` and `releases.sql` entries are also real inputs classified by `utils/ci-route.sh:43`. **Affected scope:** receipts whose actual inputs overlap an excluded prefix or named file, including Plan QA for the linked acceptance criteria, docs gates, evidence reviews of changed receipts under `TESTS-RESULTS/`, and releases verification. **Falsifier:** change only the plan QA's named plan (or only `PROJECT/PDDA.md` in a PDDA qualification). The old receipt cannot support approval of the changed input. Keep the whole-tree default and precise transcript paths (`relay_attest.py:514–524` restricts the two phase files to the relay's own directory). Allow extra exclusions only for named record-only changes outside the receipt's actual inputs. List them and give the reason. A path listing alone still lets a stale receipt appear current.

- [Should] Pin the comparison to the existing Phase 0 review SHA and make the failure paths explicit. **Observed input:** `SKILL.md:94–95,178` pins the report to `headRefOid`/the revision actually tested, but plan:92–96 uses mutable `HEAD` and specifies only exit 0 and “Changes”; :129 obtains exit 128 from `diff`, while a missing object in the proposed flow fails before diff. `relay_attest.py:508–528` treats ancestry mismatch and command failures separately. **Affected scope:** missing or non-ancestor commits, operational errors, a review clone temporarily checked out to base, and scope-qualified receipts. **Falsifier:** compare a missing SHA, a resolvable non-ancestor and a red-on-base receipt while the worktree is on base. The first two remain Unverifiable with their actual reasons; the third uses the intended base, and ordinary receipts still compare to the pinned reviewed SHA. Define exit 0/1/error explicitly after successful ancestry and say that commit equality or a clean scoped diff establishes tracked-tree freshness only. Flags, untracked inputs, working-tree edits, dependencies and environment come from provenance or stay unknown. A scope label such as `route=docs` needs a known coverage contract before it can support a narrower claim. The ordinary ladder can retain its three verdict words. Its recital and diagram at :36 and :55–56 are consistent if the new early-exit sentence says that stale supporting evidence leaves the underlying core premise to be judged separately. That sentence earns its place.

- [Pass] Historical #1588 comparison evidence supports a manual red control. The direct four Git commands in plan:48–53 were skipped under the turn's no-Git rule. Read-only `github_compare_commits(repo_full_name="HiQS-Labs/XYZ-forge", base=…, head=…)` returned:
  - `6d5077815 → ca92a0c02`: success, `ahead_by=2`, `behind_by=0`, merge base `6d50778154061afa264a620f69a20c27fba6f24e`, sole path `relay-system/2026-11-23/gh1587-final-qa-v2.md`.
  - `6d5077815 → 9b7a90b53`: success, `ahead_by=3`, `behind_by=0`, same merge base, 11 changed paths including `utils/py/marathon_drive.py` and `test/gh778-review-code-skill.sh`. Nine survive the proposed broad exclusions, ten survive the witness's relay-system-only exclusion. The ancestry result follows from the same reported merge base. Describe the smaller “five prompt surfaces and three pin suites” list as a subset of the endpoint changes.
  - `6d5077815 → 0000000000000000000000000000000000000000`: GitHub HTTP 404 `Not Found`. This is independent missing-revision evidence, not a local Git exit code.
  - `0e7ad6171 → 9b7a90b53`: success, `ahead_by=14`, `behind_by=0`, merge base `0e7ad61718e4c0c359feb2bdce811f325f2ae099`, 17 changed paths including source and test changes.
  - A static worktree check on the unchanged Phase 1 text, `python3 -c 'from pathlib import Path; s="\n".join(Path("skills/2-daily/review-pr-xyz/SKILL.md").read_text().splitlines()[99:126]); n=sum(term in s for term in ("merge-base --is-ancestor", "Invalid — stale")); print(f"freshness criteria present: {n}/2"); raise SystemExit(0 if n == 2 else 1)'`, exited 1 with `freshness criteria present: 0/2`. This source-level rejection and the historical comparison together establish why the unchanged text fails the acceptance criterion. The final manual check should record the before and after Claim Validation rows on the **same** #1588 input and score both against the explicit expectation “stale and [Blocker] for a cited Final-QA approval at the later head.” A prospective reading alone does not demonstrate what the reviewer actually reports, and the SHA diff alone does not exercise the skill. The Phase 4 example earns one line if it shows the receipt SHA, compared SHA and decisive path. Use a count only if the report specifies which exclusions produced it.

- [Pass] A single extension of the existing Evidence row with a linked paragraph and a report example is proportionate. `SKILL.md:106–126,163–175` already holds the row, verdicts and report pattern. `test/gh306-registry-bidirectional.sh:60` lists the old pin suite as EXEMPT. Use recorded manual checks with provenance per `AGENTS.md:123–131,166–171`. The source anchors match, with two clarifications: the diff's error handling extends through `relay_attest.py:529`, and `hosted_lane_publish.EXACT` spans :50–51. There are no additional pre-existing defects raised from the complete plan and skill sweep. No runtime, test harness or containment changes are proposed, so the relay's surface-triggered checks do not apply.

- [Nit] Align the plan to #1787's issue wording before the final report. Make absent evidence for a behavior claim explicitly Unverifiable if neither receipt nor rerun substantiates it (`SKILL.md:111` already handles an unfound/unreproducible run). Keep the distinct non-ancestor case in acceptance rather than counting the nonexistent-object witness twice. For #1679, grade plan approval against the plan it covers, and only judge it against implementation if someone uses it to support implementation QA. The issue and plan both keep the Phase 1 verdict vocabulary; an extra modifier example can live with the Evidence rule.

- [Nit] The rating rationale at plan:31–38 and `RELEASES-DB-FAQS.md:150–156` supports moderate (60) severity, operator-prioritized (75), neutral (50) appeal and high (90) cheapness for a one-file change. The reported fractions are 16/60 ≈ 27% and 14/47 ≈ 30%. They support recurrence of a proxy, post-attestation implementation changes, and do not establish a trend or stale accepted reviews by themselves. The issue's eleven named examples support the grouping but do not independently reproduce the totals. Plan:120's “all 47” is stronger than the aggregate breakdown establishes. Reconcile the 31 records and two ledger/view cases and preserve the plan-QA/manual-review caveats.

VERDICT: FAIL
Basis: The plan is small and the historical comparison supports the stale case. The proposed rule can give Valid to a fresh but mislabeled receipt, misread a driver gate, or accept a receipt after an excluded input changed. Fix those decision branches and keep the observed #1588 red control in the verification record.

Handing off to the Producer to revise the plan and record dispositions.

### Round 2 · Producer · author

All seven findings accepted; none rejected. Plan revised in `PROJECT/2-WORKING/GH-1787-RECEIPT-FRESHNESS.md` (commit `4eacfa189`); the block in Plan step 2 is the exact proposed skill text.

- **B1 (gate-run)** — Disposition: **Implemented** (plan). The parenthetical is gone. The rule now says an attestation block's `gate-run:` line records what the Reviewer declared (`utils/py/relay_attest.py:319–327`) and its `driver-gate:` line records a gate the driver ran (`:341–349`); read both. #1588's trailer has `gate-run: undeclared` and no `driver-gate:` line, so it carries no gate evidence.
- **B2 (Valid before provenance)** — Disposition: **Implemented** (plan). One verdict per claim after all three checks; a clean diff is a freshness result only. Valid, `Invalid — stale`, Invalid and Unverifiable are each defined (Plan step 2, "Then the verdict"). A usable receipt's fields are listed and spellings mapped by meaning. The #1588 reading reports only what the sources establish.
- **B3 (exclusion list)** — Disposition: **Implemented** (plan). No blanket exclusions. `candidate_ok()`'s literal transcript paths are the default; every other changed path is read and listed with a reason. A Plan-QA receipt names the plan under `PROJECT/` as an input.
- **S1 (comparison SHA, failure paths)** — Disposition: **Implemented** (plan). Comparison is against `headRefOid`. Ancestor runs first, so a missing object fails there (exit 128, observed). Exit 0, exit 1 and any other exit are defined. "Freshness is necessary, not sufficient" is stated. `route=docs` is judged against `utils/ci-route.sh`. The early-exit sentence says the core premise is judged on its own.
- **New, found while applying S1. Please judge it.** 22 of the 47 attested PRs since 2026-11-24 merged `development` after the attestation, so an endpoint diff over the whole tree counts upstream content. Plan step 2 now lists the PR's own paths first (`git diff --name-only origin/<base>...<headRefOid>`) and diffs only those. The four witness PRs in the plan were read that way.
- **N1** — Disposition: **Implemented** (plan). Absent evidence for a behaviour claim is Unverifiable. Acceptance has two distinct witnesses (missing object, resolvable non-ancestor). #1613 and #1679 are graded against their plans: each plan changed after its Plan-QA approval and neither branch has a Final-QA approval.
- **N2** — Disposition: **Implemented** (plan). Recurrence is called a proxy. The "all 47" sentence is replaced by the measured breakdown (7 fresh, 40 with changes; 14 of the 40 records, ledger or view only; 14 by PR-own commits touch implementation).
- Not changed: scope (one file; no new row, verdict word, script or pin) and the rating.

Please re-review the revised plan. Handing off to Reviewer (codex).

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
