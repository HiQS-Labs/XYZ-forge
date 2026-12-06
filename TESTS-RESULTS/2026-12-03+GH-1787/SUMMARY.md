# GH-1787 verification summary

Cited receipts must cover the reviewed head: `skills/2-daily/review-pr-xyz/SKILL.md` gains a check under
its Evidence claim that dates each cited run against the claim's target revision and reads the receipt's
own fields. One file, +55/−2 against `origin/development`. No new test file, pin, `validate.sh` entry or
script (GH-831); `utils/py/relay_attest.py` is untouched.

- Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1787
- Plan: `PROJECT/2-WORKING/GH-1787-RECEIPT-FRESHNESS.md`
- Plan QA: Codex, Approved in the operator-authorized round 4 (`relay-system/2026-12-02/gh1787-plan-qa.md`;
  `reviewed-head 945f52664`, attested at `c323421c3`)
- Implementation commit: `b1bb67cf5` on `fix/XYZ-forge-gh1787-receipt-freshness-2026-12-02`
- Evidence directory: `TESTS-RESULTS/2026-12-03+GH-1787/`

## What was verified and how

The pin suite for this skill, `test/gh778-review-code-skill.sh`, is EXEMPT and runs in no runner, so
verification is a set of recorded manual checks. All Git facts come from read-only queries against
historical objects in the task clone. No suite or gate ran in that clone besides the docs gate.
`HEAD`, `core.bare`, `origin` and local `user.email` were compared before and after in each of two
sessions and are identical within each one (`identity.json`). The two sessions ran at different
commits (`b1bb67cf5`, then `ad26bcfd4`); HEAD is not compared across them. The second session added
the six witnesses that final QA round 1 showed were missing.

| Check | File | Result |
|---|---|---|
| Implemented text equals the approved plan block | 45-line Phase 1 block, byte-identical | pass |
| Source-level red control, same probe on both texts | `source-control.txt` | base `0/2` (exit 1), new `2/2` (exit 0) |
| Read-only witnesses | `witnesses.jsonl` (74 records) | all exit codes as expected |
| Red control on one input, PR #1588 | `red-control-1588.md` | rows a–e as expected |
| Consumer smoke, main path, PR #1608 | `smoke-1608.md` | Final QA and Plan QA `Invalid — stale` for the head (Plan QA `Valid` on its own revision); both gate claims `Unverifiable` |
| Consumer smoke, adjacent path, PR #1728 | `smoke-1728.md` | Final QA `Valid`; the body's gate claim `Unverifiable` |
| Docs gate `bash utils/pdda/pdda.sh run` at `b1bb67cf5` | `pdda-run.log`; `provenance.jsonl` record 7 | exit 0, no errors (85 pre-existing warnings) |
| Docs gate at the later pushed revisions | `provenance.jsonl` records 11–13 | `de1ce676c`: manual run in the push clone and the pre-push gate, exit 0 both; `8f4c65fd8`: pre-push gate, exit 0. Full outputs are local scratch and are not committed |
| Hosted checks at `8f4c65fd8` | `provenance.jsonl` record 14 | CI run `47163201806`: vendored smoke gate success; promotion boundary and portability canary skipped. No hosted job runs the docs gate on a pull request |

## What the checks show

- **The unchanged text cannot produce the finding.** On `origin/development` the Phase 1 section has
  neither the ancestry/freshness criteria nor the `Invalid — stale` reason. With the new text, one
  attestation trailer for PR #1588 yields five different verdicts: a historical approval is `Valid` on its
  own terms, the same receipt cited for head coverage is `Invalid — stale` at `9b7a90b53` and `Valid` at
  `ca92a0c02`, a gate claim from that trailer is `Unverifiable`, and a "driven Producer" label is
  `Unverifiable` rather than `Invalid`.
- **Real merged PRs carry both shapes.** PR #1608's Final QA is stale on its own later code commits
  (`scripts/sync.py` +18/−4, `scripts/intake.py` +6/−1). PR #1728's Final QA covers its head (one
  transcript change), while its body's gate claim cannot be established: no receipt shows that gate
  ran, and a gate at that revision would be stale (`utils/py/jog_run.py`, `utils/py/rtl.py` changed
  after it).
- **Failure shapes are distinct.** A missing object exits 128 with `fatal: Not a valid commit name`; a
  resolvable non-ancestor exits 1 with no output. Both read `Unverifiable` with different reasons.
- **A red-on-base receipt keeps its own target.** With the receipt SHA equal to the intended base, the
  ancestry and freshness checks exit 0 while this PR's head edits the skill file.
- **A Plan-QA receipt is dated against the plan it read.** PR #1608's Plan QA is `Valid` on its own
  revision and `Invalid — stale` for the head because the reviewed plan changed +8/−3 afterwards
  (`smoke-1608.md`); subsystem paths changed too, but they are not that receipt's input.
- **A body sentence that names a run is not a receipt.** Both PRs' gate claims read `Unverifiable`:
  as history, because no actor, mode or skip flags are named; as head coverage, because no receipt
  shows a run to date. The comparison with the head is still recorded, since it shows what a gate at
  the named revision would miss. `Invalid — stale` needs a receipt that shows the run was real.

## Corrections after final QA rounds 1 and 2

The reviewer found three errors in these records in round 1 and three in round 2, all confirmed against
the files and corrected; the skill text and the 74 witnesses did not change. Round 1: the witness
rollup said 55 exit-0 records against 57 in the file (it is now generated from `witnesses.jsonl`); the
#1608 Plan-QA row was grounded on subsystem paths instead of the reviewed plan; a #1728 table row
paired a `git diff` command with a `git log` output, and one row folded a historical gate claim
together with head coverage. Round 2: the two body-only gate claims read `Invalid — stale` for the
head without evidence the gate ran; the source-control record named an ASCII-hyphen marker while the
probe counts the em dash (the exact command and its replay from committed objects are now retained);
`identity.json` said the second session matched the first without saying that HEAD differed.

## After the PR opened

PR #1798 was opened at `8f4c65fd8`. Its hosted checks are the vendored smoke gate (success) and
CodeRabbit (success, two Minor findings). CodeRabbit's two findings were each checked against the
files:

- **Applied: the plan's gate checkbox named no revision.** It said the docs gate passed "on the final
  revision", while this directory held a gate record only for `b1bb67cf5`. The checkbox now names each
  tested revision, and `provenance.jsonl` carries one record per later run: `de1ce676c` (a manual run
  in the push clone and the pre-push gate) and `8f4c65fd8` (the pre-push gate). Their full outputs are
  local scratch and are not committed. The push that carries this correction is gated by the same hook,
  and that run has no retained record either.
- **Recorded, not changed here: the `relay-system/` exclusion can hide a changed record the receipt
  read.** The freshness diff excludes all of `relay-system/`, so a relay record named among a receipt's
  sources can change while the receipt still reads fresh. Checked on real commits on the GH-1790
  branch: with only a relay record changed between two revisions, the whole-tree diff exits 0 and the
  same diff on that file exits 1. No GH-1787 witness hits it. The skill text is the reviewed artifact
  and the final QA's three-round budget is spent, so the text is left as approved and the gap is filed
  as #1799.

One push attempt was refused by the attempt-accounting guard before any gate ran (the task clone was
one commit behind the candidate). The task clone was fast-forwarded and the push repeated.

## Limitations

- The two consumer smokes and the #1588 red control are manual walk-throughs by the executing agent
  following the new text. They are not a model-driven run of `/review-pr-xyz`, and they do not measure
  whether a future reviewer will apply the step unaided.
- Freshness is a committed-tree result. It says nothing about flags, untracked inputs, the working tree
  or the environment; those remain provenance questions, as the text states.
- Every docs-gate result is a self-reported local run on macOS. No hosted job runs the docs gate on a
  pull request: the CI job that carries it runs only on a push to `development` or by dispatch.
- The delivered rule has one known gap (#1799, above): a changed relay record that the receipt read
  does not make the receipt stale.
- No judgement is made about whether any post-receipt change was safe to merge.

## Files

| File | Contents |
|---|---|
| `provenance.jsonl` | 15 records (`gh1787-verification@1`): one per check, one per later gate or hosted run, and the post-open review |
| `witnesses.jsonl` | every read-only Git query with argv, exit code and output |
| `witness-prs.md` | expected readings for #1608, #1613, #1679 and #1728, and the base-merge falsifier |
| `identity.json` | identity brackets before and after each of the two witness sessions |
| `source-control.txt` | the two-text source-level probe: its command, output and marker spelling |
| `red-control-1588.md` | base text and new text on one attestation trailer |
| `smoke-1608.md` | consumer smoke, main path |
| `smoke-1728.md` | consumer smoke, adjacent path |
| `pdda-run.log` | full docs gate output |
