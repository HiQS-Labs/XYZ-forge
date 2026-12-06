## Objective and authority

One current XYZ Forge merge-sequence plan, applying #1843 / PR #1844's combined-intent compatibility screen. Operator requested this issue, closure of previous merge-sequence plans, and an actual merge run. Integration is `development`, history-preserving merge policy. No promotion to main, production verification, gate bypass, unrelated repair or broad checkout teardown is authorized by this plan.

## Observed baseline and immediate blocker

Primary `development@5587a4616678e9c43e82d7dff3ff17380a5a901f` diverges from live `origin/development@81667da66747a830a2cecae231a21dc67c9ca61d`: one local-only commit, 19 remote commits, 72 untracked relay-evidence files and 3 pre-existing stashes. The local-only commit adds only `relay-system/2026-12-04/gh1786-close-rec.md`. Remote transcript parking precheck refused; no publication of that transcript is permitted. A verified local backup and local preservation/ref recovery must precede integration refresh. A simple stash and fast-forward cannot resolve the divergence. No override is selected. Existing stashes are preserved.

## Proposed sequence — eligibility is conditional, not a merge approval

All 12 open PRs are pinned below. The proposed eligible order starts with #1844 and follows independent work and shared-contract review rather than file overlap alone. Before any first merge, refresh the forecast and complete the existing whole-batch cross-model sequence relay, including the bootstrap step; splitting into smaller runs does not waive that review. An incomplete forecast or unknown evidence is not clean.

| Order | PR | Pinned head | Combined-outcome / readiness treatment |
|---|---|---|---|
| 1 | #1844 | `f17ffb9dc8ca87ad4f37c599f51b84c15f6d3291` | Bootstrap: land the approved compatibility guidance first; Python driver is unchanged by this PR. |
| 2 | #1796 | `cdb0373eb889a1378b0b90a1e8e0591ffa13ee72` | Merge-batch tracker recognition; compatible with batch issue lifecycle. |
| 3 | #1798 | `8ee520d9847d5eca23851fff11b5cea8dc1d53af` | Receipt freshness/provenance lens; apply to all later readiness claims. |
| 4 | #1800 | `ef3220f2d5f4e2731445cbcdc8ab379496580acb` | Evidence-only Form 2 smoke; preserve independent LESSONS additions. |
| 5 | #1814 | `2cca479753d1ccf8ee89a98a10689ba079ca4574` | Radar narrative guidance; no demonstrated runtime coupling. |
| 6 | #1830 | `ebe85746ca7d9c15e6ae1d9c0f48bf5e2007ab50` | Attempt status diagnostics + explicit finish; preserve workhorse lifecycle hunks. |
| 7 | #1839 | `4165e8e80947e72cee0e91549c5b6bb587c9bbde` | EXPANDED since spike: owner/wait/write checks plus PAGES and review-code summaries. Refresh source/receipt assessment before admission. |

## Held / not admitted

- #1783 at `795fd3afc5ebecb5a308b551d5f39422164c5c20` — Prior plan identifies a post-review workhorse SKILL edit requiring fresh independent review. Spike established compatibility only, not readiness.
- #1802 at `87523e39d3d087382c2e61302412afaaff63c61b` — Cited implementation QA/full gate predate changed connector/UI inputs; later visual review also predates final changes. Owner must supply current scoped review and qualification.
- #1809 at `b6166924709909847d0911d2933f6723b146c0e3` — Author states final QA never approved at its cap; API non-draft does not override that. Runtime code conflict with integration; no budget reset or repair selected here.
- #1824 at `8fe776063d7698f56c67cb34a9ff99da6cd2e403` — Author discloses final fix unreviewed and local-only consultation receipts. Preserve its corrections when combining shared skill edits; missing review is an evidence boundary, not a graded defect.
- #1829 at `0d743f0f0822e25de9eee4262e787789d4881b40` — Governing policy change; prior plan reports outstanding review fixes not rechecked and owner landing decision. Keep separately reviewable; no demonstrated contradiction with the ownership/attempt changes, but no automatic readiness inferred.

## Compatibility and intermediate states

- #1783/#1830 share workhorse but affect checklist creation versus publication completion; preserve both requirements rather than take a whole side. #1839 now also changes review-code/PAGES, so its old spike verdict is stale for the expanded paths.
- #1798's receipt lens applies to #1802 and all head-readiness claims; an historical approval is not invalidated as history, but does not certify changed inputs.
- #1800 and #1798 carry independent LESSONS entries; shared-file conflict resolution must preserve both.
- #1844, held #1824 and held #1809 touch merge-cleanup guidance for different purposes. New compatibility assessment grants no bypass of ignored-file protection, closing-keyword checks, qualification or budgets.
- Most text collisions are the RELEASES ledger. They are not proof of strategic coupling. Use three-way classification/canonical writers; code conflicts hand off through existing bounded policy.
- Exclude unsafe members and actual dependents from the real `--prs` selection. Re-pin/review affected changes. A correct final tree does not justify a broken intermediate state. Competing product intentions require operator choice before repair.

## Ordered local grouped landing — operator override and review round 2

The operator explicitly selected: local on-disk merge sequence, minimal CI between merges, full CI at the end, then push to origin. This supersedes the earlier direct-per-PR execution plan. Primary is now clean at `81667da66747a830a2cecae231a21dc67c9ca61d`; exact old local tip remains on `preserve/gh1845-primary-5587a4616`. Relay contents are verified in ignored `temp/merge-sequence-2026-12-05/parked-relays/`, plus ZIP/bundle backups and all four retained stashes. No transcript was published.

1. Obtain independent whole-batch strategy approval before any local merge. Author Codex GPT-6.1-sol; operator-selected reviewer Claude Opus 5.5, medium effort. Round 1 failed with four supported plan findings, all addressed below; round 2 verifies those fixes only. Kimi quota failure produced no verdict. No review/budget reset.
2. In the fresh full local-landing clone, create one candidate branch from frozen integration. Fetch and verify the exact seven pins in the table. Merge in this order: #1844, #1796, #1798, #1800, #1814, #1830, #1839. Preserve each PR head as a real merge parent. The earlier forecast's four-conflicted/three-clean figures describe ALONE-against-base checks only. With #1844 first, expect ledger conflicts in all SIX subsequent merges, including #1830/#1839; reserve one combined repair attempt per conflicted member through the existing primary-owned two-repair record. Do not present individual clean results as sequential guarantees.
3. Between merges, run focused checks only: empty unmerged index, three-way ledger semantic classification, canonical `releases check`, changed Python syntax/static checks and required instruction/contract spot checks. For #1800 after #1798, resolve and stage the additive `LESSONS-LEARNED.md` change FIRST, proving both independent additions against the exact merge base and preserving every original byte of shared history. Record this hand resolution separately. Only then invoke existing B1 classifier/writer/resolver: it refuses non-ledger unmerged paths and creates the merge commit itself. No SQL union, same-key guesses or source-branch pushes. Genuine semantic conflicts hold affected members/dependents and return to the owner. Keep the shared two-repair cap across heads/resumes.
4. Freeze the complete candidate SHA/tree, exact member parents, resolutions and focused receipts. Run independent final review of the actual combined candidate/resolutions, including #1830's `utils/py/gate_receipt.py` and `utils/py/rtl.py`, which help enforce the push/identity accounting. #1839's final Codex approval is at `65e9b7cb07214be520a33bdc6d5cd04d2a87f867`; source last changed at `13ddd30a2`, and only relay commits followed to pinned `4165e8e80947e72cee0e91549c5b6bb587c9bbde`. Verify before relying on it.
5. Qualify that frozen approved candidate in a separate disposable full push clone, with installed hook, original primary-owned attempt context, and pre/post HEAD/core.bare/remotes/local-email brackets. Run full CI once at the end; the installed pre-push hook remains enforcing authority. Immediately AFTER the potentially long gate and immediately BEFORE publication, re-read all seven live PR heads and require equality to the pins, open/non-draft/base/hold eligibility, current applicable check results, and unchanged integration base. The exact-base lease protects integration only, so it does not replace the member-head check. Any drift invalidates affected review/evidence and stops the push.
6. Push the code candidate once as a history-preserving fast-forward to `origin/development`, using an exact-base lease as compare-and-swap, never rewriting history. Before publication, an unsafe candidate is abandoned/preserved for investigation and origin remains untouched. After publication, rollback is ONLY a separately reviewed new revert commit; never reset, force or rewrite integration.
7. Read back every member after publication and require GitHub MERGED at the pinned head, correct base and reachable intended merge commit. If a member is not confirmed, record `landed, not MERGED` (or publication unknown as appropriate), stop its paperwork, never force/revert automatically, and hand it to the owner for `--reconcile-pr N` recovery once positive state is established. Continue independently safe confirmed members only; no false reconciled/Done claim.
8. GitHub MERGED metadata is required by the existing reconciler, so governance follows the code push. For EACH confirmed member: start clean, run existing reconciliation/PRS/Jog/doc actions, inspect resulting writes, and make a local governance commit before the next member (wave_reconcile refuses dirty state). Coalesce these local governance commits into ONE metadata PUSH, not one commit. Classify the actual metadata-only delta and run its applicable gate; no repeat full registry unless real changed paths require it. Keep full-code-candidate qualification distinct from metadata-tip docs qualification. No `--allow-dirty`, test-only flags, push bypasses or fabricated pre-merge reconciliation.
9. Record the batch sweep and report-only post-merge regression review through existing mechanisms. Local full-candidate evidence is not promotion-to-main evidence; promotion remains outside this run. Carry every landed PR/issue's post-deployment item verbatim and unchecked into the batch issue and chat. Keep findings/deferred states visible.
10. Audit only run-owned clones/helpers and retain every receipt/provenance before safe retirement. The primary's parked relays, preservation branch and four stashes are not cleanup candidates. No held PR is implicitly admitted.

### Review round-1 dispositions

- R1-1 Implemented: one local governance commit per clean reconciliation, single final metadata push; no impossible single dirty-worktree paperwork commit.
- R1-2 Implemented: live head/base/eligibility recheck after full gate; explicit post-push missing-MERGED recovery; pre-push abandonment versus post-push reviewed revert.
- R1-3 Implemented: distinguish alone forecast from actual sequential expectation; six post-bootstrap ledger repairs anticipated with existing accounting/checks.
- R1-4 Implemented: exact-common-base LESSONS proof and staging before invoking ledger resolver, separately recorded and final-reviewed.
- Optional accepted: explicitly include #1830's gate/attempt code in final candidate review.

## Superseded sequence trackers and preserved carryovers

The following earlier forward-looking sequence/plan issues will be closed as superseded, not as proof their historical QA ran: #1837, #1811, #1810, #1795, #1634, #1281, #1242, #1167, #1155. Historical `merge-batch` evidence/checklist issues and implementation issues remain open; they are not competing plans.

Unchecked items from superseded trackers are copied verbatim below as unverified historical carryovers, not automatically added to this run's execution scope:

### From #1281

- [ ] Establish clean, published, fast-forward-ready primary without losing peer work.
- [ ] Run merge-cleanup dry run for the five non-draft PRs, pin live heads and record the dependency/overlap order.
- [ ] Complete bounded independent strategy relay using a different model family; record identities, base/head SHAs, CI checkpoints and rollback boundaries.
- [ ] Have merge-cleanup create its script-owned merge-batch issue before first landing; link it here. This issue is the requested tracker, not a substitute for the driver record.
- [ ] Execute policy-selected merge commits in reviewed dependency order; reconcile, commit and push governance after each landing.
- [ ] Record actual merged range, shared-file interactions and repaired conflicts from the batch record.
- [ ] Run debug-mantra cross-PR regression analysis, including relay attestation/literal protection versus Bash help behavior and idea intake governance where paths overlap.
- [ ] Run the classified Small sweep in a disposable full clone when selected. Full qualification follows the repo promotion policy: gh workflow run wave-reconcile.yml --ref development. Record a truthful deferred verdict until that receipt exists; do not claim full regression success from focused checks.
- [ ] Record sweep clean/findings/deferred through merge_cleanup.py --record-sweep and link exact evidence/SHA.
- [ ] Copy post-deployment carry-over checklists verbatim and unchecked from landed PRs/origin issues into the batch issue and final chat.
- [ ] Safely retire only positively verified idle, fully recoverable task checkouts; preserve all unknown or active state.

### From #1242

- [ ] The #1241 agent has pushed `217707b2`, and the primary is clean with `HEAD == origin/development`.
- [ ] No wave-reconcile run queued or in progress.
- [ ] Operator go-ahead on the Group A / Group B split.

### From #1167

- [ ] #1163: refresh the deployed merge-cleanup through Skills Army HQ (`intake.py --apply update merge-cleanup`, then `sync.py --status`)
- [ ] #1161: deployed `skills-army-hq` changes on each device only when that device re-vendors it through intake. Downstream child publication goes through push-downstream.
- [ ] #1166: record the sweep verdict from this issue's QA

### From #1155

- [ ] Name one integration owner and an independent reviewer; coordinate existing workers before writes
- [ ] Record current development/main SHAs, live PR heads, observed timestamps, existing approvals and holds
- [ ] Compute the dependency/overlap-based order using the current merge-cleanup rules; distinguish staged batch work from writes to development
- [ ] Freeze the included/excluded list with reasons; keep drafts/held work excluded unless explicitly released
- [ ] Track each actual landing commit and any conflict repair; review combined behavior, not only individual green badges
- [ ] Verify exact landed commits for the Express policy and #1147 content; do not mark them delivered based on the still-open PR
- [ ] Confirm the blanket Markdown-skill exclusion is narrowed by actual risk, while review, scope, repository identity, concurrency protection and publication checks remain clear
- [ ] Distinguish policy text from executable admission: current express.py rejects skill paths and sets XYZ_SKIP_PREPUSH during its landing flow. The authorized one-off manual hotfix retains normal hooks and fast-forward/race checks; wording must not falsely claim automation was changed
- [ ] Confirm no new test cases, fixtures, scripts, workflows or runtime changes were smuggled into the documentation hotfix
- [ ] Review Radar/ATE/defect-campaign pointers and consumer flow; retain bounded discovery approval, reproducible evidence, deduplication, ownership and separately authorized remediation
- [ ] Preserve the held stateful pilot and peer ownership boundaries; no campaign execution or schedule activation implied by landing the skill
- [ ] Verify #1147 is closed with its real direct-hotfix landing reference, not falsely reported as GitHub-merged
- [ ] Review the complete baseline-to-candidate diff, including touched pre-existing seams and interactions between batch sequencing, review handoffs, receipts, hotfix rules and skill instructions
- [ ] Check ledger integrity and DB/SQL/generated-view consistency using canonical commands; preserve issue identity, accepted-start status and unrelated rows across conflict resolution
- [ ] Review stale-state refresh, dependency/veto completeness, pending QA, merge identity retention and recovery in any included batch changes
- [ ] Reuse valid exact-head review/check evidence. After integration changes, run only the applicable existing focused/documentation checks needed to establish correctness
- [ ] Follow #1131 and current policy: no repeated full development suite. Reserve required full qualification for the promotion boundary
- [ ] No individual new CI test/case/assertion/parametrization without explicit operator approval
- [ ] Report each failure by test name/purpose, severity, real-world impact, prior local evidence and cheapest useful focused diagnostic before proposing an expensive rerun
- [ ] Distinguish local full-suite evidence, hosted smoke, advisory portability, skipped jobs and release qualification; absence of evidence is unknown, never PASS
- [ ] Grade findings Critical/High/Medium/Low with source citations, affected scope and a falsifier. Critical/High block promotion; record lower-severity dispositions rather than expanding scope indefinitely
- [ ] Publish an overall PASS / BLOCKED / INCOMPLETE result with exact reviewed candidate SHA, evidence links, included changes and remaining risks
- [ ] Only PASS with resolved blocking findings signals the coordinated release owner to prepare/run development → main promotion under the current policy; incomplete or blocked review does not
- [ ] Verify the promotion candidate matches the reviewed code. If development moves, account for the new delta and refresh affected review/evidence
- [ ] Run the required pre-promotion qualification against the exact candidate without duplicating a valid reusable receipt contrary to policy
- [ ] Promote through the normal main PR/gates with no force push or skipped required checks; record the resulting main SHA
- [ ] Verify main's own required macOS checks on that exact SHA. Main merged is distinct from main qualified; declare stable only after passing evidence
- [ ] Publish a short operator handover: what landed, actual impact, qualification, remaining follow-ups and rollback references

## Current state

Primary ready and synchronized; no PR merged by this run. Grouped local strategy round 2 pending. No full gate or push has run for the group. No promotion or installed-skill deployment.
