# GH-1825 — review-merged-xyz: rebase landing must not pass the squash test

Refs #1825 (post-merge sweep of #1792, #1811 comment 7431365888, finding 1).
Change: wording only, `skills/2-daily/review-merged-xyz/SKILL.md` (round 1: commit 90c689819 on base c19505a77; rounds 2-4: see the PR head).
No new suite, no gate machinery (AGENTS.md GH-831).

## What was wrong

A single-parent landing tip counted as a squash when its files equalled the PR's files. A two-commit
rebase whose last patch touches the same paths as the whole PR passed that test, so only the last
patch was reviewed. The recorded batch range (`batch_record.py:530-533`) starts at the first landing's
immediate parent and loses the earlier patch the same way.

## Existing suites (run un-sandboxed, from this clone, at the round-4 wording)

See `existing-suite-exit-codes.txt` and `suite-*.log`: gh778-review-code-skill, gh798-status-skill,
path-integrity, gh620-skills-army-mini-sync, gh589-xyz-mini-sync, all exit 0. None names
review-merged-xyz directly (`grep -l review-merged-xyz test/*.sh` is empty); they cover the skill
tree, links and publisher paths.

## Manual falsifier (recorded, not a new suite)

1. `sweep-rebase-walk.out`: the sweep's retained `rebase-walk.py` (extracted from
   `flywheel-archive-20261203/qa-1792-sweep-evidence.tgz` into an empty scratch directory, run with
   `python3 -I -B` from this clone). It reproduces the defect on the OLD shape: both name-only diffs
   say `same.txt`, the `^1` range omits `+mode=regression`, and `finalize_sweep_inputs` starts at
   first landing `^1`. It tests git facts, not the skill wording, so it cannot pass or fail the NEW text.
2. `falsifier-old-vs-new.py` / `.out`: throwaway fixtures that apply the OLD rule (files-equal means
   squash) and the NEW round-4 rule: a merge commit or one-commit PR starts at `<landed>^1`; a multi-commit PR is a
   rebase (`<landed>~N`) only when the ordered `git patch-id --stable` values of the last N commits equal the PR's,
   and any pinned pre-landing OID equals `<landed>~N`; anything else (a multi-commit squash included) is UNKNOWN
   with a qualified GO. No diff-text comparison remains. Results (rc=0, 14 PASS):

   | Fixture | OLD | NEW |
   |---|---|---|
   | two-commit rebase, both patches touch `same.txt` (#1825), standalone | SQUASH, drops patch A | REBASE `~2`, both patches |
   | same, first landing of a batch (recorded `^1` range omits patch A) | drops patch A | classified `~2` keeps patch A |
   | two-commit landing whose patch ids differ from the PR | SQUASH | UNKNOWN |
   | genuine one-commit squash | SQUASH | `^1`, no UNKNOWN |
   | genuine two-parent merge | merge range | `^1`, no UNKNOWN |
   | multi-commit squash, base moved | SQUASH | UNKNOWN, qualified GO (accepted: repo lands with merge commits) |
   | two-commit rebase touching different files | rebase check | REBASE `~2` |
   | whitespace-blind-equal patch ids (Codex r1) | SQUASH | REBASE `~2` |
   | mode-only first patch, ordered match misses (Codex r2) | SQUASH | UNKNOWN |
   | binary payload variant (Codex r3 Blocker) | SQUASH, tip^1 (wrong base) | UNKNOWN |
   | ordered match spans prior history, pinned A' disagrees (Codex r3) | `~2` before A' | UNKNOWN; A' never attributed |
   | same, pin itself unconfirmed | n/a | UNKNOWN |
   | confirmed rebase, pin equals `~2` | n/a | REBASE `~2` |
   | rename-similarity squash (Codex r3) | n/a | UNKNOWN, qualified GO (accepted) |

   The harness models the rule text; it is not an executable form of it. Rounds 1-3 each added a clause to
   patch an edge of a diff-text squash comparison (whitespace, file mode, binary, rename similarity, pinned
   boundary); round 4 removes that comparison, so the section is shorter and has no such edge.

## Independent review

`codex-review.md`: Codex FAIL in rounds 1, 2 and 3 (round 3 comment 7433010416 on the PR: 1 Blocker, 2 Should). Round 4 is the simplification above and is **not re-reviewed by this change**; the operator's session runs round 4.

## Landing

Not landed through `/express`: the driver hard-codes `Closes #N` in the commit message
(`utils/py/express.py:1148`) and closes the issue (`:1212`), which the operator's Refs-only rule
forbids. Published as a draft PR instead because the final head is not re-reviewed; see the PR for the head SHA.

## Follow-up 2026-12-05: unpinned patch-id match is UNKNOWN (issue #1825 reopened)

The one post-merge review round on #1831 (https://github.com/HiQS-Labs/XYZ-forge/pull/1831#issuecomment-7433287332) found a silent over-attribution: with no pinned pre-landing OID, a matching ordered patch-id suffix was accepted as a rebase even when integration already held an equivalent of the PR's first patch. `skills/2-daily/review-merged-xyz/SKILL.md:133-138` now requires the pin as well: a match with no pin, or a pin that disagrees or is unconfirmed, is UNKNOWN (qualified GO). Operator approved the fix and one extra gate round on 2026-12-05; no further review round was run (operator instruction).

Existing suites re-run un-sandboxed at the edited wording, all exit 0: gh778 44/44, gh798 21/21, path-integrity 3/3, gh620 28/28, gh589 39/39. The older fixture script `falsifier-old-vs-new.py` still models the round-4 wording (it expects REBASE when no pin is present, lines 268-274); that expectation is superseded by this follow-up and is kept as history.
