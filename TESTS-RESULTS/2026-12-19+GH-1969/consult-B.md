**ANSWER:** Keep teardown changes out of #1970. Fix its two text defects, then merge the explicitly narrowed sequencer. Leave branch-only retirement disallowed; defer deleted-branch support until there is a concrete need.

1. **[Pass] Q1 — Separate scope.** The single deciding factor is **whether the sequencer requires expanded teardown authority to operate safely**. It does not: it preserves unsupported cases and reports the next action (`8e2b95d1d:skills/2-daily/end-session-xyz/SKILL.md:155-175`). Changing destructive driver behavior is independently reviewable work; it also changes qualification requirements (`skills/1-hourly/start-task/SKILL.md:333-339`). Gate cost reinforces separation but is not the deciding factor.

2. **[Should] Q2 — Do nothing now for case (b).** Assuming fact 6 holds, the common merged-PR case already works. The deleted-branch gap is real but safely handled by preservation.

   If actual use warrants a follow-up, extend the existing targeted mode to accept a verified MERGED PR landing when its branch is confirmed absent. Reuse landing-only classification for **every** local ref/HEAD; never treat a failed fetch as sufficient proof or reuse the unavailable PR head as publication proof (`scan_clones.py:692-702,750-800`). This is smaller in conceptual scope than introducing another ordinary-cleanup mode.

   Section 7 needs a narrow clarification: “or an already verified landing” permits landing evidence for local refs, but the preceding sentence still mandates binding the PR to its fetched origin head (`WORKTREE-SAFETY.md:300-303`). It does not currently waive that prerequisite.

3. **[Pass] Q3 — Keep case (a) disallowed.** A pushed branch supplies a mutable remote reference; a PR adds a numbered, discoverable work record, intent to integrate, and recorded head identity. **Inference:** a PR also offers a recovery route through hosting-service PR references after branch deletion, whereas an otherwise unreferenced pushed branch can eventually become unrecoverable. Neither should be described as an unconditional backup guarantee.

   The narrower alternative is already delivered: open a non-draft PR, then use targeted retirement (`8e2b95d1d:skills/2-daily/end-session-xyz/SKILL.md:169`). Accepting bare publication would let deleting or force-pushing the sole remote branch erase the remaining recovery route and leave no review item advertising the work. The current rule deliberately rejects that (`WORKTREE-SAFETY.md:298-305`).

4. **[Should] Q4 — Correct the reconciliation claim.** Ordinary `--teardown-only` **skips merge/post-merge reconciliation**: both execution paths are guarded by `not args.teardown_only` (`merge_cleanup.py:4881-4884,4937-4941`). Thus fact 4 and skill row 168 overstate that side effect. It **does** unconditionally reach global dangling-link pruning, which alone exceeds session scope (`merge_cleanup.py:2505-2523,4995-4996`).

   **No supported CLI path meets the requested combination today.** Exact `--checkout` selection requires published-PR mode (`merge_cleanup.py:4447-4456`); that mode performs fresh inspections with the PR requirement (`merge_cleanup.py:3489-3495`), and publication fails before landing classification when the branch cannot be fetched (`scan_clones.py:667-670,692-696`). Ordinary `--prefix` is a substring filter, not an exact-path selector (`skills/2-daily/merge-cleanup/SKILL.md:159-165`).

   I verified the source behind facts 1–5 and 7–8. `gh pr view 1970 ...` confirmed OPEN, non-draft, MERGEABLE, targeting `development`, at the stated head. Fact 6’s branch-retention measurement remains unverified: its setting query failed, and escalation returned `approval request failed`. This checkout has no codebase-memory index, so driver conclusions use direct source inspection.

5. **[Blocker] Q5 — Fix the existing text defects before merge.** Bind reads and writes to the same `--repo OWNER/REPO`, since sibling targets are allowed (`8e2b95d1d:skills/2-daily/end-session-xyz/SKILL.md:102-119`). Explicitly include “preview first” in the sequencer-wide preview rule, matching its delegated skill (`end-session-xyz/SKILL.md:57-63` at that head; `skills/1-hourly/current-session/SKILL.md:31-37`).

**RECOMMENDATION:** Merge #1970 after those text fixes and the reconciliation correction, retaining its disclosed teardown limits. If deleted-branch retirement becomes needed, implement the narrow landing-proof extension in a separate PR, verified through existing coverage or recorded manual controls (`AGENTS.md:181-186`).
