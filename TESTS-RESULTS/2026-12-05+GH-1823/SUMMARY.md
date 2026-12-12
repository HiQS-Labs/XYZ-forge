# TESTS-RESULTS/2026-12-05+GH-1823 — evidence for the gh1823 one-run (Part 1)

This directory holds the committed evidence receipts for the authorized one-run plan on issue
#1823 (HiQS-Labs/XYZ-forge#1823), recorded by the run-owner session while proving the OL-15 and
OL-16 credit-limit retirements on the disposable testbed `HiQS-Labs/xyz-forge-testbed`. The only
XYZ-forge change in this PR is the one Kickstart Step 7 sentence; everything here is evidence.

## What each file is

- `provenance.jsonl` — one line per evidence item (kind, command, sha, platform, result, log,
  identity), in the repo's existing provenance shape. Lines whose `log` ends in
  `.excerpt.txt` commit the first 40 + last 60 lines of a longer log; the full logs live in the
  run record outside the repository.
- Phase 0 (before the clock): `phase0-sweep-proof.log` (declared sweep proven green by hand,
  283.31s), `phase0-red-control.log` (the sweep exits 1 on deliberately broken input — red
  control run once), `phase0-merged-tip-sweep.excerpt.txt` (exit 0, 216.43s at the post-landing
  tip), `phase0-policy-review-codex.md` + `phase0-policy-review-disposition.md` (the policy PR's
  independent review receipt and finding dispositions).
- Run A (composed landing): `runa-a1-dry.excerpt.txt` / `runa-a1-execute.excerpt.txt` (dry run
  rc=0; execute rc=0 with the in-run B1 repair of #15: approved head `2e6c13b43b` → repaired
  head `8f899c03ef`, checks green on the repaired head, re-pinned, merged `9af8359b82`; the
  tool's own sweep clean), `runa-a2-dry.excerpt.txt` / `runa-a2-execute.excerpt.txt` (second
  landing rc=0), `runa-batch-issue-17-body.md` / `runa-batch-issue-19-body.md` (the script-owned
  batch records, including the sweep verdicts), `runa-a1-coordinator-sweep.excerpt.txt` /
  `runa-a2-coordinator-sweep.excerpt.txt` (coordinator re-runs of the declared sweep at both
  merged tips: exit 0 in 244.64s and 224.24s), `runa-sequence-review-codex.md` (independent
  sequence review receipt), `runa-independent-codex-sweep.excerpt.txt` (independent post-merge
  `./validate.sh --parallel 4` by a headless codex session: 407/408 passed, 17m51s — the single
  failure is `relay-self-sufficiency.sh`'s live agy call hitting HTTP 429 RESOURCE_EXHAUSTED,
  the provider quota outage, environmental rather than a regression), `runa-a2-headmove.log`
  (the A2 fault-injection marker).
- Step R (deterministic moved-head refusal): `step-r-dry.log` (the dry run's pin lines) and
  `step-r-execute-refusal.log` (the full startup refusal: exit 2, "REFUSING to merge: the --prs
  selection no longer matches the dry run: #20 head moved ed16a88b2a -> 2c35f6d703", before any
  mutation; PR #20 stayed open; development tip unchanged; no batch issue).
- Run B (live wake): `runb-wake1.log` / `runb-wake2.log` (supervised wakes refuse the held row
  before any lease, 0 attempts), `runb-dryrun-hold.log` (the held row's `hold:` reason in
  `--dry-run`), `runb-watch.log` / `runb-watch-clean.log` / `runb-resume-1.log` …
  `runb-resume-5.log` (two armed watch→wake→resume sequences: admitted events, refused
  `duplicate_event`, refused `stale_head`), `runb-resume-events.json` (the canonical event
  ledger), `runb-queue-snapshot.txt` (the queue row: parked, 0 attempts), `runb-pastdeadline.log`
  / `runb-pastdeadline-exactD.log` (the read-only expired-deadline refusal, including with the
  exact recorded deadline D=1796467554 past its time).
- `run-log.md` — the run's append-only log (scrubbed).
- `outer-loop-log.md` — the orchestrator session's decision log (scrubbed).

## Honest disclosures (mirrored in the PR description)

- The in-flight moved-head refusal was NOT witnessed: in landing A2, PR #16 merged at its
  approved pinned head before the injected head move reached the remote. The deterministic
  startup refusal WAS witnessed (Step R, exit 2, before any mutation).
- The first live-wake resume was agent-assisted: the testbed's vendored `releases_app.py`
  predates the OL-15 merge, so the resume ran on the sanctioned development harness from the
  tooling clone. The clean repeat used the sanctioned harness from the first call and needed no
  recovery.
- The independent post-merge sweep was 407 of 408 suites; the single red is
  `relay-self-sufficiency.sh`'s live agy call failing with the provider's 429 quota exhaustion
  (environmental; the same outage removed agy from this run's reviewer rotation).
- One push escaped the pre-push gate during Phase 0 setup (hooks are installed per clone; the
  fresh work clone had none). It was deleted from the remote within a minute and re-pushed
  through the full gate; the lane-cap accounting counted the wasted attempt.

## Scrubbing

Every committed file was scrubbed: the run folder is `<RUN>`, the home directory `<HOME>`, and
the git author identity `<author>`. No account identifiers are committed. Full unscrubbed logs
stay in the run record outside this repository.
