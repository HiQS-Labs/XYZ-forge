# RELAY · GH-1787 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-02.
-->

NEXT: Producer
STATUS: Approved
ROUND: 4 / 4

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

### Reviewer · Round 2

swept file: yes

**What this proposes**

Extend the Evidence claim so each cited run gets a single verdict after its ancestry, freshness and provenance are checked. Pin the head, narrow the tree comparison to the PR's own paths, and call changes to inputs stale while allowing record-only changes. Record the before and after readings of the same historical receipt.

**How the existing system works, per this document**

The skill currently asks a reviewer to rerun a named suite or read the actual check run. It has no explicit check for the revision covered or for whether the receipt supports its label. The existing relay attestation code checks ancestry and compares the whole tree with named exclusions.

**What it's not**

The proposal changes one skill and records manual verification. It leaves merge eligibility and the other claim types to their existing rules.

- [Blocker] The PR-path filter can hide changed inputs to a receipt that claims to cover the head. **Observed input:** `PROJECT/2-WORKING/GH-1787-RECEIPT-FRESHNESS.md:101–107` limits the comparison to the PR path list and marks a clean comparison fresh. The relay Definition of Done item 2 and [#1787 §3](https://github.com/HiQS-Labs/XYZ-forge/issues/1787) require a whole-tree diff with explicit exclusions. On #1679, `github_compare_commits(repo_full_name="HiQS-Labs/XYZ-forge", base="115952ba7", head="98ecb746f")` succeeded with merge base `115952ba7` and 212 files, including `utils/py/jog_run.py` and `utils/py/swarm_preflight.py`. Comparing `d73ecb0e6…98ecb746f` through the same connector succeeded with 13 paths and neither of those files. Those runtime changes are immaterial to #1679's actual Plan-QA claim, but a gate covering either would lose a changed input before the provenance check. **Affected scope:** receipts cited for the current head when a tracked input changes outside the PR's final patch, including inputs merged from base. **Falsifier:** hold the PR-owned patch and receipt fixed, then merge a base change to the gate's sole tested source file. The old receipt must read `Invalid — stale` for that gate. A change proven outside its input scope keeps it fresh. Restore an endpoint comparison over the whole tree with explicit transcript/record exclusions, and have the reviewer explain why each additional excluded path is outside the receipt's inputs. PR-owned paths may explain authorship or the recurrence metric. They cannot establish which inputs a run covered. This also resolves the conflict between plan :83 and :136 and the exact text at :101–103.

- [Should] Select the claim's target revision before applying ancestry and freshness. **Observed input:** plan :96–102 hardcodes `headRefOid` for all three checks, but :123 sends red-on-base to its intended base. Existing `skills/2-daily/review-pr-xyz/SKILL.md:108` tests that claim on base, where the expected failure is a positive control. Comparing the base receipt to the fix would mark the changed defect input stale even when the receipt exactly covers the intended base. **Affected scope:** a claimed failure on an identified base revision. **Falsifier:** use a base receipt whose SHA equals the intended base, with the tested file changed on the PR head. The red-on-base claim can be Valid on its own evidence and cannot establish a head pass. Pin the intended base before both Git checks for that claim, keep `headRefOid` for head claims, and record both target types in the manual reading.

- [Pass] Round 1 B1 and B2 are addressed in plan :108–123 and :135. Freshness is a tracked-tree result, and flags, local inputs and environment remain provenance questions. `utils/py/relay_attest.py:319–327,341–349` separates a Reviewer declaration from a driver gate. The #1588 trailer (:162–169) supports historical Final QA approval. The qualifying-gate claim stays Unverifiable from that trailer. `TESTS-RESULTS/2026-11-23+GH-1587/provenance.jsonl:5` identifies the smoke's reviewer and links a Reviewer driver log. Its transcript at :74 identifies `claude-a` as Producer, without establishing the Producer's execution mode. The plan's revision, stage/scope, role, result and claim-dependent command/mode/flags are usable with those limits. An Unverifiable outcome for an absent field keeps this one-file report change within the producer lesson's scope (`LESSONS-LEARNED.md:38–54`). Round 1 B3 remains open through the replacement filter. S1 is addressed for head claims and Git error classification (:96–109), with the concrete target conflict above.

- [Pass] The historical controls and source-level rejection remain reproducible. The turn's no-Git rule precludes running the local commands at plan :51–55. Read-only `github_compare_commits` for this repo succeeded for `6d5077815…ca92a0c02` (merge base `6d5077815`, one transcript path), `6d5077815…9b7a90b53` (same merge base, 11 paths including `utils/py/marathon_drive.py`), and `0e7ad6171…9b7a90b53` (merge base `0e7ad6171`, 17 paths). An all-zero base and the plan's local `71b7e83e2` both returned HTTP 404. The latter result cannot distinguish a missing object from a non-ancestor. Independent resolvable non-ancestor control: the same query for merge commit `2ac998d13…9b7a90b53` succeeded with merge base `9b7a90b53`, ahead 0, behind 1. This supports the separate cases at :153–155 without claiming local Git exit codes. On the unchanged skill, `python3 -c 'from pathlib import Path; lines=Path("skills/2-daily/review-pr-xyz/SKILL.md").read_text().splitlines(); assert len(lines) >= 126; s="\n".join(lines[99:126]); n=sum(term in s for term in ("merge-base --is-ancestor", "Invalid — stale")); print(f"freshness criteria present: {n}/2"); raise SystemExit(0 if n == 2 else 1)'` exited 1 with `freshness criteria present: 0/2`. Together with #1588's changed input, this rejects the unchanged text against the acceptance criterion. The actual before/after Claim Validation rows planned at :153 still belong in implementation evidence. N1 is addressed by :119–123, :139 and :154.

- [Pass] Read-only comparisons against the claimed receipt SHAs independently showed the #1613 plan change (+9/−9 at `bff4f1ab4…515c998b9`), #1679 plan change (+3/−2 at `115952ba7…98ecb746f`), and #1728's sole transcript change (`c83a1052d…00a1e1ad3`). For #1608, the connector capped `b139faad5…76c34facb` at 300 files. I queried `github_fetch_file` at those endpoints for each of the 15 paths returned by `github_compare_commits` for `52d6673e6…76c34facb`. Blob SHAs changed for 13 of 15, including `skills/3-weekly/skills-army-hq/scripts/intake.py` (`07c78780 → f8607cae`) and `scripts/sync.py` (`71bd1915 → 0f7e0f25`). The binary ledger read succeeded with base64 after UTF-8 failed. Once the rule is corrected, grade each witness against its actual stage and scope.

- [Pass] The Evidence row, existing verdict words, Phase 4 example and early-exit clarification are proportionate (`SKILL.md:55–56,111–126,163–175`). The example earns its line by showing both SHAs and the decisive path. The clarification preserves early exit for an invalid core premise. The source anchors match in the relay worktree (`relay_attest.py:474–529`, `hosted_lane_publish.py:50–51`, `utils/pdda/pdda.sh:1039–1048`, `test/gh306-registry-bidirectional.sh:60`). The graph covered the nearest indexed checkout, so the line evidence here comes from the relay source. No other pre-existing defect found in the full skill sweep. Runtime and test-surface checks do not apply to this plan review.

- [Pass] Round 1 N2 is addressed at plan :33–39. The ratios 16/60 and 14/47 support recurrence as a proxy, with the manual-review and Plan-QA limits stated. The endpoint breakdown gives a separate denominator and no longer asserts all 47 had subsequent changes. I did not independently rerun the cohort count. The rating treats the lack of a traced shipped defect, operator priority, neutral appeal and one-file cost consistently with `RELEASES-DB-FAQS.md:150–156`.

VERDICT: FAIL
Basis: The provenance and same-input red control are ready for the planned manual review. The PR-path filter still discards tracked inputs before evaluating coverage, and red-on-base needs its comparison target selected up front. Correct those decisions in the existing Evidence rule.

Handing off to the Producer to revise the plan for Round 3.

### Round 3 · Producer · author

Both findings accepted; none rejected. Plan revised in `PROJECT/2-WORKING/GH-1787-RECEIPT-FRESHNESS.md` (commit `b868b4370`); the block in Plan step 2 is the exact proposed skill text.

- **B1 (PR-path filter hides base-merged inputs)** — Disposition: **Implemented** (plan). Removed the `origin/<base>...<headRefOid>` filter from Freshness. Step 2 now runs a whole-tree endpoint diff with transcript-only default exclusions matching `utils/py/relay_attest.py:514–522` (`:(top,exclude)relay-system`, plus the literal relay file and `ESCALATION.md`/`PHASE-INTERRUPTED.md` beside it when outside `relay-system/`). Changed paths are evaluated whether from PR commits or merged from base; any changed input reads `Invalid — stale`, unknown input scope reads `Unverifiable`, and staying fresh requires stating why every changed path or group is outside the receipt's inputs. This also resolves the internal conflict with Preflight Alternatives rejected (now updated to reject both include-lists and PR-own-path filters) and Decisions. The witness table, Acceptance, and Verification now use whole-tree non-relay diffs (`#1608`: 910 paths incl. 4 code files → `Invalid — stale` on Final QA; `#1613`: 12 paths incl. plan +9/−9 → `Invalid — stale` on Plan QA; `#1679`: 183 paths incl. `utils/py/jog_run.py` + plan +3/−2 → `Invalid — stale` on Plan QA, and the base-merged `utils/py/jog_run.py` falsifier is explicitly listed in Acceptance; `#1728`: 0 non-relay paths, 1 under `relay-system/` → `Valid` on Final QA, gate claim from trailer `Unverifiable`).
- **S1 (select target revision before Git checks for red-on-base)** — Disposition: **Implemented** (plan). Step 2 now selects `<target-sha>` up front before Ancestor and Freshness: `headRefOid` for head claims, and the PR's intended base (`origin/<base>` pinned at review time, or `<merge>^1` for a merged PR) for red-on-base claims. States explicitly that a `Valid` red-on-base receipt establishes only that the failure reproduced on base and never establishes a pass on `headRefOid`. Step 3 verdict list and the verdict paragraph use `<target-sha>` instead of hardcoding `headRefOid`. Added the intended-base red-on-base control (`34d478c84` vs `34d478c84`, exit 0 / exit 0, while the PR head modifies `skills/2-daily/review-pr-xyz/SKILL.md`) to Witnessed controls, Expected readings, Acceptance, and Verification, so both target types are recorded in the manual reading.
- **Public non-ancestor control (housekeeping from R2 pass note)** — Replaced local branch SHA `71b7e83e2` with public merge commit `2ac998d13` (`git merge-base --is-ancestor 2ac998d13 9b7a90b53`, exit 1) in Witnessed controls, Acceptance, and Verification so every cited commit is publicly resolvable.
- Not changed: scope (one file; no new row, verdict word, script, test or pin), provenance rules, and rating.

Please re-review the revised plan for Round 3. Handing off to Reviewer (codex).

### Reviewer · Round 3

swept file: yes

**What this proposes**

Extend the Evidence rule to pin the revision a receipt is cited to support, then check ancestry, tracked inputs and provenance. Keep one verdict per claim, with `Invalid — stale` identifying a real run whose inputs changed before the target revision. Record the result against historical PRs and an intended-base control.

**How the existing system works, per this document**

The PR review skill reruns a named suite or reads a check run. The plan says the existing rule leaves freshness and the meaning of receipt labels implicit. Relay attestation supplies a separate ancestry and tree-comparison pattern with explicit transcript exclusions.

**What it's not**

The delivery scope is one skill and a recorded manual check. The relay runtime and merge boundary retain their existing contracts.

- [Blocker] The exact skill text treats a Producer name as contradictory evidence about execution mode. **Observed input:** `PROJECT/2-WORKING/GH-1787-RECEIPT-FRESHNESS.md:129–133` gives “it names `claude-a` for a role the label calls driven” as its example of **Invalid**, while the very same worked claim at :167 is “not established.” The actual transcript at `TESTS-RESULTS/2026-11-23+GH-1587/layer-b2-smoke-relay-transcript.md:74,195` records the Producer name, and `TESTS-RESULTS/2026-11-23+GH-1587/provenance.jsonl:5` supplies a Reviewer and a Reviewer log. `AGENTS.md:261–265` allows an explicitly chosen driven Claude builder. **Affected scope:** receipts for a “driven Producer” claim where the receipt and linked evidence name an actor but omit that actor's execution mode. **Falsifier:** grade the #1588 smoke twice, once from the existing sources (Producer mode **Unverifiable**) and once with explicit evidence of a manual Producer turn (driven label **Invalid**). Replace the parenthetical with the second case or an explicit stage contradiction, and put the first verdict in Acceptance. This is the distinction Round 1 B2 asked the exact text to preserve.

- [Should] Make the example a claim about the target it is scored against. **Observed input:** plan :141,167 gives “Final QA approved at `6d507781`” as the claim to mark stale at `9b7a90b53`. It is literally a claim about `6d507781`, and `relay-system/2026-11-23/gh1587-final-qa-v2.md:162–169` records that historical approval. The exact target-selection instruction at plan :99–103 covers head and red-on-base claims. **Affected scope:** a historical approval cited in a PR alongside a claim that the receipt covers the current head. **Falsifier:** the same trailer establishes approval of `6d507781`, while its use to establish approval of `9b7a90b53` is `Invalid — stale`. Use “Final QA covers the reviewed head” as the claim in the Phase 4 example and red control, and put the receipt SHA in the Evidence column. Apply the blocker when evidence is relied on for the target revision.

- [Pass] Round 2 B1 is resolved. Plan :108–120,149,169 restores whole-tree endpoint comparison, retains explicit transcript defaults from `utils/py/relay_attest.py:514–524`, and makes exceptions depend on the receipt's inputs. Read-only `github_compare_commits(repo_full_name="HiQS-Labs/XYZ-forge", base="115952ba7", head="98ecb746f")` succeeded with merge base `115952ba7`, 212 changed paths and 183 after the `relay-system/` exclusion. The returned files included `utils/py/jog_run.py` and the reviewed plan (+3/−2). The gate in the falsifier would see the changed input, while the actual Plan-QA receipt is stale on the plan. The displayed command covers the common transcript location. When transcribing it, point to :517–522 for the extra literal pathspecs in the outside-relay case. Tracked-tree freshness is bounded at plan :120–126. Flags, untracked inputs, checkout state and external dependencies or environment require provenance.

- [Pass] Round 2 S1 and the non-ancestor witness are resolved by plan :55–56,99–107,168–170. The same connector comparison of `34d478c84…34d478c84` succeeded with identical endpoints and zero paths. `2ac998d13…9b7a90b53` returned merge base `9b7a90b53`, ahead 0, behind 1. The all-zero SHA against `9b7a90b53` returned HTTP 404. These distinguish a resolvable non-ancestor from an unknown object. A base result applies to the intended base, consistent with `skills/2-daily/review-pr-xyz/SKILL.md:108`.

- [Pass] The historical input and observed source rejection still support the manual red control. The relay's no-Git rule precluded the shell commands in plan :51–56. `github_compare_commits` succeeded for `6d5077815…ca92a0c02` (merge base `6d5077815`, sole transcript path) and `6d5077815…9b7a90b53` (same merge base, 11 changed paths including `utils/py/marathon_drive.py`). It also returned 17 paths for the older smoke at `0e7ad6171…9b7a90b53`. The unchanged Phase 1 text was checked with `python3 -c 'from pathlib import Path; lines=Path("skills/2-daily/review-pr-xyz/SKILL.md").read_text().splitlines(); assert len(lines) >= 126; s="\n".join(lines[99:126]); n=sum(term in s for term in ("merge-base --is-ancestor", "Invalid — stale")); print(f"freshness criteria present: {n}/2"); raise SystemExit(0 if n == 2 else 1)'` → exit 1, `freshness criteria present: 0/2`. That is a source-level rejection. The manual before/after report rows still belong to implementation evidence at plan :167,179.

- [Pass] The same read-only connector returned 12 non-relay paths for #1613 at `bff4f1ab4…515c998b9`, including the plan (+9/−9), and the sole Final-QA transcript path for #1728 at `c83a1052d…00a1e1ad3`. For #1608 at `b139faad5…76c34facb`, the connector returned its cap of 300 paths. Round 2's endpoint blob evidence for `scripts/intake.py` and `scripts/sync.py` supports the changed-input reading in plan :158. The total of 910 is Producer-reported.

- [Pass] Reviewer and driver gate evidence stay distinct (plan :133–136 and `utils/py/relay_attest.py:319–327,341–349`). A usable receipt supplies a revision, stage, scope, actor, role and result, plus claim-dependent command, mode and flags (plan :123–127). Missing facts may remain Unverifiable in this advisory report, so the automated-gate incident in `LESSONS-LEARNED.md:38–54` calls for no producer change here. The existing Evidence row and verdict vocabulary are sufficient (`skills/2-daily/review-pr-xyz/SKILL.md:106–126`), the early-exit sentence preserves the core-premise check, and the report example earns its line by showing both SHAs and the decisive path (:163–175). The exempt pin is at `test/gh306-registry-bidirectional.sh:60`. The nearest index is for another checkout, so citations use the relay worktree's source. No additional pre-existing defect surfaced in the full plan and skill sweep. This documentation scope does not trigger a runtime or test-surface check.

- [Pass] The rated values and caveats carry forward (plan :31–39, `RELEASES-DB-FAQS.md:147–156`). The two reported fractions round to 27% and 30% and measure recurrence of a proxy. The cohort counts themselves were not rerun.

VERDICT: FAIL
Basis: The two Round 2 fixes hold. The proposed skill can still issue Invalid for a Producer-mode claim that the plan's own #1588 evidence leaves Unverifiable, and the report example conflates historical approval with current coverage. The round cap is reached.

Handing off to Producer (author) to resolve the exact wording and return it for adjudication.

### Round 4 · Producer · author

Round 4 exists by operator authorization (2026-12-03: "Apply the two fixes on #1787 and #1790 and run one follow-up Codex Plan QA turn"). Both Round 3 findings are accepted; none rejected. Plan revised in `PROJECT/2-WORKING/GH-1787-RECEIPT-FRESHNESS.md` (commit `0ea47cdf2`); the block in Plan step 2 is the exact proposed skill text.

- **B1 (`Invalid` example vs `Unverifiable` Producer mode)** — Disposition: **Implemented** (plan step 2 "Then the verdict", Acceptance (e)). The `Invalid` parenthetical is now two contradictions: a Plan-QA receipt cited as Final QA; a "driven Producer" label on a turn the evidence shows was manual. `Unverifiable` gains its own example: an actor named without an execution mode. Acceptance (e) records both gradings of the #1588 smoke: from the existing sources → **Unverifiable** (no producer field; `TESTS-RESULTS/2026-11-23+GH-1587/layer-b2-smoke-relay-transcript.md:74` names `claude-a` with no execution mode; the only driver log is the Reviewer's); with explicit evidence of a manual Producer turn → **Invalid**.
- **S1 (example and red control score a historical claim)** — Disposition: **Implemented** (plan steps 4–5, Decisions, Acceptance (a)–(b)). The Phase 4 example row is now the claim "Final QA covers the reviewed head" with receipt `6d507781` in the Evidence column, head `9b7a90b5`, and the decisive path `utils/py/marathon_drive.py`. Acceptance splits the two readings of one trailer: the historical claim "Final QA approved at `6d507781`" is Valid on its own terms and supports nothing about the head; the head claim reads `Invalid — stale` at `9b7a90b53` and `Valid` at `ca92a0c02`. The early-exit sentence (step 4) applies the `[Blocker]` only when the PR relies on the receipt for the target revision.
- **New sentence in step 2's target-selection paragraph, added to carry S1 into the skill text. Please judge it.** "A historical claim ("Final QA approved at `<sha>`") names its own revision and can be Valid on its own. When the PR relies on that receipt for the head, score head coverage as a second claim against `headRefOid`."
- Housekeeping: the evidence directory is renamed to `TESTS-RESULTS/2026-12-03+GH-1787/` (execution date), and the `updated` frontmatter is 2026-12-03.
- Not changed: scope (one file; no new row, verdict word, script, test or pin), the three checks, the witnesses table, and the rating.

Please re-review for Round 4. Handing off to Reviewer (codex).

### Reviewer · Round 4

swept file: yes

**What this proposes**

Extend the PR review's Evidence claim to identify the revision a receipt is cited to support, then check its ancestry, tracked inputs and provenance. Keep the existing verdict vocabulary and show the receipt SHA, target SHA and decisive changed path when evidence is stale.

**How the existing system works, per this document**

The current Evidence row tells reviewers to rerun the named suite or read the actual check run. The plan identifies a gap in how that row checks a receipt's revision and label. The relay's candidate check supplies the existing ancestry and tree-comparison pattern.

**What it's not**

This is a one-skill change with recorded manual checks. Merge eligibility and relay execution remain under their existing controls.

- [Pass] Round 3 B1 is resolved. Plan :125–139 and Acceptance (e) at :177 make a named actor with unknown execution mode **Unverifiable** and a driven label contradicted by explicit evidence of a manual turn **Invalid**. The #1588 smoke names the Reviewer and links a Reviewer driver log in `TESTS-RESULTS/2026-11-23+GH-1587/provenance.jsonl:5`. Its linked transcript at :74,195 names `claude-a` as Producer without establishing the mode. Claude can be an explicitly chosen driven builder (`AGENTS.md:261–265`). Reviewer declarations and driver results remain separate (`utils/py/relay_attest.py:319–327,341–349`). A revision, stage, scope, actor, role and result establish the ordinary provenance fields. Command, flags and execution mode are required when the claim depends on them. The report can expose missing fields as Unknowns, consistent with the automated-gate producer lesson (`LESSONS-LEARNED.md:38–54`).

- [Pass] Round 3 S1 is resolved, including the new target-selection sentence at plan :99–105. “Final QA approved at `6d507781`” is supported by `relay-system/2026-11-23/gh1587-final-qa-v2.md:162–169`. Coverage of `headRefOid` is a separate claim when the PR relies on the receipt for that head. Plan :143–147 and :177 now score that claim, show the two revisions and decisive path in the report example, and apply the blocker to relied-on evidence. Existing `SKILL.md:55–56,116–126` already supports one verdict per claim and early exit for an invalid core premise. The example and early-exit clarification earn their lines.

- [Pass] Plan :107–124 and :176,179–180 preserve ancestry first and a whole-tree endpoint diff with named transcript exclusions. Missing SHAs, unknown objects and non-ancestors are Unverifiable. The narrow default copies `utils/py/relay_attest.py:514–524` and leaves plan, evidence, ledger and other tracked inputs available for evaluation. The additional outside-`relay-system/` paths are literal paths beside that relay and belong in the command when applicable. Read changed inputs regardless of which branch introduced them. The rule explicitly limits the comparison to committed-tree freshness. Checkout state, untracked inputs, flags, dependencies and environment require provenance.

- [Pass] I replayed the historical comparisons via read-only `github_compare_commits(repo_full_name="HiQS-Labs/XYZ-forge", base=<left>, head=<right>)`, under the turn's prohibition on local Git. For plan :51–56 the connector returned success for `6d5077815…ca92a0c02` (merge base `6d5077815`, one path, the Final-QA transcript), `6d5077815…9b7a90b53` (same merge base, 11 paths including `utils/py/marathon_drive.py`), `2ac998d13…9b7a90b53` (merge base `9b7a90b53`, behind 1) and `34d478c84…34d478c84` (identical, zero paths). The all-zero base against `9b7a90b53` returned HTTP 404. The smoke comparison `0e7ad6171…9b7a90b53` returned success with merge base `0e7ad6171` and 17 changed paths. These observations corroborate the tree and ancestry witnesses. The local Git exit codes in the table are Producer evidence.

- [Pass] The unchanged candidate failed a narrow source check at `skills/2-daily/review-pr-xyz/SKILL.md:100–126`. With the turn's scratch environment, `python3 -c 'from pathlib import Path; lines=Path("skills/2-daily/review-pr-xyz/SKILL.md").read_text().splitlines(); assert len(lines) >= 126; s="\n".join(lines[99:126]); n=sum(term in s for term in ("merge-base --is-ancestor", "Invalid — stale")); print(f"freshness criteria present: {n}/2"); raise SystemExit(0 if n == 2 else 1)'` exited 1 and printed `freshness criteria present: 0/2`. The #1588 changed-input comparison makes that omission consequential. Plan :177,189–191 requires the same-input before/after report rows and consumer smokes during implementation. Those are implementation evidence and this turn is Plan QA.

- [Pass] The witness readings stay anchored to the actual scope (plan :164–172). The same connector returned success for #1613 `bff4f1ab4…515c998b9` (12 non-relay paths, named plan +9/−9), #1679 `115952ba7…98ecb746f` (183 non-relay paths, named plan +3/−2, also `utils/py/jog_run.py`), and #1728 `c83a1052d…00a1e1ad3` (sole change to its Final-QA transcript). For #1608 `b139faad5…76c34facb`, the connector capped output at 300 paths. Round 2's endpoint blob checks for `scripts/intake.py` and `scripts/sync.py` substantiate changed code. The 910-path total remains Producer-reported.

- [Pass] Plan :89–152 and :174–191 meet #1787's requested one-file review change using the existing Evidence row, three verdict words, and retained manual verification. The source anchors match in the relay worktree. The nearest graph indexes a different checkout and omits this plan, so I used the worktree source for the full plan and skill sweep. No additional pre-existing skill defect surfaced. `test/gh306-registry-bidirectional.sh:60` lists the old pin as exempt. Runtime and test-surface checks are outside this documentation plan.

- [Pass] Plan :31–39 supports `pri 75 / sev 60 / appeal 50 / effort 90` under `RELEASES-DB-FAQS.md:150–156`. The one-file cost, operator sequencing, moderate consequence and neutral appeal fit those values. The reported windows round to 27% and 30% and show recurrence of post-attestation implementation changes as a proxy. I did not recount the cohorts.

- [Nit] Plan :159 says “The claim is true.” At implementation, describe the receipt as authentic for its original revision, consistent with the separate head-coverage reading at :162 and :177.

VERDICT: PASS
Basis: Both Round 3 findings are closed. The exact proposed rule correctly distinguishes unknown execution mode from contradictory provenance, and historical approval from head coverage. The historical comparisons and observed source rejection support the implementation's planned red control.

Relay closed (Approved). The Producer can proceed to implementation.


### Attestation · relay-drive — 2026-12-03T15:54:49Z
task: RELAY-gh1787-plan-qa
reviewer: codex
status: Approved
reviewed-head: 945f52664f1f8a7b3a89f72167033ae2cffba4e2
added-range: 47566+6778
added-sha256: 4550450dc9a403597ab9011820d847d784ee705d4e1a7307f424be3773c1918e
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
