# GH-1825 — review-merged-xyz: rebase landing must not pass the squash test

Refs #1825 (post-merge sweep of #1792, #1811 comment 7431365888, finding 1).
Change: wording only, `skills/2-daily/review-merged-xyz/SKILL.md` (round 1: commit 90c689819 on base c19505a77; round 2 after Codex review: see the PR head).
No new suite, no gate machinery (AGENTS.md GH-831).

## What was wrong

A single-parent landing tip counted as a squash when its files equalled the PR's files. A two-commit
rebase whose last patch touches the same paths as the whole PR passed that test, so only the last
patch was reviewed. The recorded batch range (`batch_record.py:530-533`) starts at the first landing's
immediate parent and loses the earlier patch the same way.

## Existing suites (run un-sandboxed, from this clone, at 90c689819)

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
   squash) and the NEW rule (merge commit; one-commit PR; ordered `git patch-id --stable` rebase check;
   squash only if the literal `+`/`-` lines of `git diff -U0` equal the PR's; else UNKNOWN). Results:

   | Fixture | OLD | NEW |
   |---|---|---|
   | two-commit rebase, both patches touch `same.txt` (#1825) | SQUASH, drops patch A | REBASE, both patches |
   | two-commit landing whose patch ids differ from the PR | SQUASH | UNKNOWN (no unqualified GO) |
   | genuine one-commit squash | SQUASH | SQUASH (no false unknown) |
   | genuine multi-commit squash, base moved | SQUASH | SQUASH (no false unknown) |
   | genuine merge commit | merge range | merge range (unchanged) |
   | two-commit rebase touching different files | rebase check | REBASE |
   | two-commit rebase whose patch ids are equal only because patch-id ignores whitespace (Codex round 1) | SQUASH | REBASE |
   | two-commit rebase, mode-only first patch, ordered patch-id misses on moved context (Codex round 2) | SQUASH | UNKNOWN (no unqualified GO) |

   The harness models the rule text; it is not an executable form of it. A first version compared
   full-context diffs and returned a false UNKNOWN for the multi-commit squash with a moved base, so
   the wording compares changed lines (`-U0`). Codex round 1 (FAIL, see `codex-review.md`) found that the
   classified start was not carried through selection, attribution, the pre-landing SHA and the verdict
   table, and that a patch-id squash check is whitespace-blind; round 2 fixes both. Codex round 2 (FAIL) then found the squash comparison dropped file-mode lines, and two Shoulds (boundary, UNKNOWN start reporting); the final wording addresses all three.

## Independent review

`codex-review.md`: Codex FAIL in round 1 and round 2; the final head carries fixes for round 2 and was **not re-reviewed** (review budget of one round plus one re-review). One more Codex round is required before landing.

## Landing

Not landed through `/express`: the driver hard-codes `Closes #N` in the commit message
(`utils/py/express.py:1148`) and closes the issue (`:1212`), which the operator's Refs-only rule
forbids. Published as a draft PR instead because the final head is not re-reviewed; see the PR for the head SHA.
