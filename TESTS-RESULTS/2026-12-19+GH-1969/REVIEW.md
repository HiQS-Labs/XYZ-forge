# PR #1970 review follow-up

The original QA receipt covers the original candidate. This follow-up compares
`8e2b95d1d` with `002058543` and records what changed after publication.

## Scenario 3

Two readers used the same fictional session and questions. The first read the original PR
skill (verified byte for byte against `8e2b95d1d`). The second read the intermediate
`review-draft.md` (blob `d0e1d8c781779d0532de9d0b602fe09c2d8bd87f`). Their answers are
`review-before-reply.md` and `review-draft-reply.md`. The final column is an author replay
on the committed text, including the clarifications prompted by the second reader.

| Question | Before | Decision on the committed text |
|---|---|---|
| Q14 | Reader had to infer the scope of “preview first” | No list, timer, GitHub write, driver preview or retirement. Report the route only. |
| Q15 | No promise about recovery | Tell the operator at list start that the CI wake cannot resume the list. Resume by hand after a stall. |
| Q16 | Bare issue 12 could replace a public body with private text | Both reads, the write and read-back use `--repo acme/widget-docs`. Require exact equality with the ticked copy. |
| Q17 | Reader would reapply the tick to T2 | Propose the tick on #61. Skip only that body for this run. The comment and audit can proceed. |
| Q18 | Absolute primary requirement implicit | Preview with `--primary /work/widget --retire-published-pr 70 --checkout /work/widget-gh61-retry-2026-12-21`. Execute only after live eligibility. |
| Q19 | No explicit instruction to refresh the marked comment | Replace the interim audit in the original start-task comment using the folder name and actual result. |

Additional manual controls on the final text:

- A successful write followed by the original unticked body is a mismatch. Report unknown
  and stop writes to that body. A matching response cannot reveal an edit overwritten after
  the last read. Expected contention is grounds to leave ticks proposed up front.
- A refused driver preview leaves F in place. An earlier CI hold cannot override fresh checks,
  and green checks cannot override a refusal.
- Compared the two Git revisions for the preview phrase, both repo-qualified edits, body-specific
  hold, exact match, absolute primary, interim audit replacement and watchdog disclosure.
  All eight were absent before and present after. Folded description measured 779 characters
  and 122 words against limits of 1,024 and 150.

This is a paper walkthrough. No live sibling body, checkout or timer was used for these controls.

## Teardown decision

The two consult responses (`consult-A.md` and `consult-B.md`) agree on leaving section 7
and the driver unchanged. A branch alone lacks published-PR proof. Consider a separate exact-path
route for a verified landing with a deleted branch if a real need arises. The repository setting
`delete_branch_on_merge` was false at review. Ordinary teardown skips reconciliation but can
select additional folders by substring and prune unrelated links. The plan records individual
dispositions, including why the owning start-task comment is updated directly.
