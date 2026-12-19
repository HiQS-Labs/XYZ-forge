---
title: Radar Signal 10 — PR review/policy friction and governance-doc growth
status: Plan QA Approved (round 2/3); implemented and manually verified — awaiting final QA
created: 2026-12-18
updated: 2026-12-18
owner: Noel Saw
gh_issue: 1963
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1963
doc_type: feature
branch: feat/XYZ-forge-gh1963-radar-signal10-2026-12-18
goal: Give Radar Lens 2 a Signal 10 so recurring PR review/policy friction (10A) and disproportionate governance-doc growth (10B) surface while CI is green.
non_goals:
  - Break-it / mutation test-coverage audit
  - Step 2c CI-churn trigger (`E9`) or work pause
  - New Lens, runtime script, linter, CI gate or registered test suite
  - Auto-invoking `/sanity-check`; Sink B schema or `RADAR-*` target changes
---

# GH-1963 — Radar Signal 10

## Status

| What was just completed | What's next |
|---|---|
| Plan QA Approved in round 2 of 3 (F1 board marker, F2 gate-clone location accepted); skill edit, pin and manual receipts committed; pin suite 20/0 in a disposable clone. | Final independent Codex QA on the committed diff, then qualify and push from a separate clone. |

## Requirements and preflight bet

The full reconciled sketch, acceptance criteria and manual verification matrix live in the issue
(<https://github.com/HiQS-Labs/XYZ-forge/issues/1963>); this doc maps them to the plan and does not copy them.

- **Outcome sought:** a green-CI run in which the same governance rule is repeatedly disputed across PRs (or a
  governance doc grows sharply) is surfaced by Radar instead of reading as an all-clear.
- **Smallest viable bet:** one new Signal 10 (10A primary, 10B lightweight) inside Lens 2 of the existing
  markdown skill, plus the four persistence-gate clauses that would otherwise suppress it. Not built: a Lens 4,
  `E9`, any script or linter, any new test suite, any Sink B schema change.
- **Alternatives rejected:** (a) leave Radar as is — the observed failure is that process friction is invisible to
  it; (b) put it in Step 2c — that would let friction pause non-CI work, which the issue excludes; (c) a mutation
  coverage audit — Radar already detects regressions through signals 4 and 9.
- **Rollback / containment:** pure markdown and one test-pin string; `git revert`.

## Grounded recon and routing

Base `origin/development@afe985fab`. `skills/3-weekly/radar/SKILL.md` and `test/gh779-radar-ci-health.sh` are
unchanged since the issue's recon pin `7c0af98f1`, so every cited line still holds. Verified at base:

- `SKILL.md:36` recital says `Mine 9 evidence signals`; `test/gh779-radar-ci-health.sh:23` pins that literal
  string (skill text, not harness code, so it stays outside CI registry enforcement per GH-831).
- Board recognition `:693-695` rejects an open `radar` issue with neither a `RADAR-` target heading nor an
  `## Umbrellas — re-scored` section, so a Signal 10-only board would not be recognised next run (QA r1 F1).
- Persistence gates that would drop a Signal 10-only run: `SKILL.md:62-65` (principle), `:522` (Step 4 all-clear),
  `:624-626` (Step 5 skip), `:765-766` (Sink B). Signal 8 umbrella observations are the existing precedent for a
  non-target finding that still persists.
- Signal 9 ends at `:315`; the yield rule is `:325-329`; target score formula `:337-349`; Step 4.3 evidence bullets
  `:565-593`; degradation table `:840-856`; `Sibling: sanity-check` `:858-871`.
- The radar frontmatter `description` has a 1024-character limit (GH-942); the plan does not touch it.
- Prior-art scan: no matching open PR or fix. The `radar` hits are unrelated skills (`#1928` whack-a-mole ranking,
  `#1745` stale-issues funnel). `#293` is the live radar tracker issue and is left alone.
- No runtime path, state writer or DB is touched: the only consumer is an agent reading the skill.

Triangulate routing: known instruction-only change, no runtime or schema; focused instruction recon above, recon
fan-out skipped. Disproof pressure is on the persistence-gate claim — checked by reading the four gate clauses,
which all key on "no targets and no umbrella observations".

## Rating

`rated 40/30/50/75` (pri/sev/appeal/effort), read back from PRS after pickup. Severity is low: no data loss, the cost
is slower detection of a process cost. Priority is above severity because the observed pattern came from a real
repository and the friction compounded. Appeal is neutral 50 (no operator preference given). Effort 75: one
markdown file plus a pin. Recurrence: observed repeatedly in one private repository over two months; no trend
evidence exists for this repo, so the trend is unknown rather than zero. No operator override.

## Acceptance and bounded verification

Acceptance is the issue's checklist (issue #1963 → *Acceptance criteria*). Verification (no new tests, GH-831):

- `bash test/gh779-radar-ci-health.sh` passes with the pin moved to `Mine 10 evidence signals`.
- Existing PDDA docs checks and the classifier-selected gate pass on the final diff.
- **Manual walkthrough of the verification matrix.** Fixtures are synthetic. Each case is read from the edited
  skill and answered with the quoted clause: 2 PRs/2 days → fires; 2 PRs/1 day → silent; 2 PRs citing `AGENTS.md`
  for unrelated rules → silent; inline-only comment → inspected; bot-only → excluded; capped read → partial
  disclosure; two-run board check (a Sink B preview with only TL;DR, report link, Quick wins and a
  `## Process friction — Signal 10` section is recognised as the board on run 2 and updated in place, while an
  unrelated radar-labelled issue still is not); ≥30% and ≥2,048 B growth → 10B fires; new 100-line file → no percent spike; incomplete 10A →
  `justification unknown`; Step 2c count unchanged.
- **Red control:** replay the same walkthrough against the unedited base skill; every positive case (fires /
  persists / `/sanity-check` recommended) must be rejected there, and the input must be nonempty.
- **Smoke (main + adjacent):** read the edited skill once as Radar would on a run with 0 defect targets, 0 umbrellas
  and one confirmed 10A finding (must persist); then the same run with only neutral 10B growth (must write nothing).
  Receipts go under `TESTS-RESULTS/2026-12-18+GH-1963/`.

## Ordered implementation and verification

1. Commit this plan; run independent Codex plan QA with paraphrase-first comprehension → expect Approved.
2. Admit the task (`roadmap update --gid rmi-01MA5YDC3EF3Y49RM751QY98ZF --accepted-start`) and book the manual
   attempt lane → expect positive admission and an `XYZ_ATTEMPT_CONTEXT`.
3. Edit `skills/3-weekly/radar/SKILL.md`: Signal 10 after `:315`; recital `:36`; Lens 2 intro; four persistence gates;
   Step 4.3 bullet; degradation row; one `Sibling: sanity-check` sentence; extend the board-recognition rule (`:693-695`) so an actionable Signal 10
   section `## Process friction — Signal 10` (written only when actionable) is a third accepted board marker →
   expect `git diff --stat` limited to the skill and the pin.
4. Update `test/gh779-radar-ci-health.sh:23`; commit, then run `bash test/gh779-radar-ci-health.sh` in a
   separate disposable full clone `<folder>-gate` of that commit, bracketing HEAD/origin/`core.bare`/identity
   before and after (WORKTREE-SAFETY) → expect pass and a candidate-specific receipt; never run it in the task clone.
5. Run the walkthrough, red control and smoke; commit receipts → expect every case answered and the base rejecting.
6. Commit; final independent Codex QA → expect Approved.
7. Qualify the approved commit through the classifier from a separate disposable full clone, push, open the PR to
   `development` with `Closes #1963` only if the proof conditions hold; post closeout; audit and retire checkouts.

## Merge evidence

- PR #1964 merged 2026-12-19 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
