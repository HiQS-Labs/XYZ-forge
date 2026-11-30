---
gh_issue: 1673
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1673
title: "Reserve the gate attempt for checkpoint publication"
status: "Proposed (1-INBOX — not yet active)"
created: 2026-11-29
updated: 2026-11-30
owner: Kickstart-checkpoint-owner
doc_type: bugfix
effort: 2
complexity: 2
risk: 3
phases: 1
goal: "Let a Kickstart checkpoint publish through the installed gate using its own canonical attempt reservation."
---

# GH-1673 · Reserve the gate attempt for checkpoint publication

## Status

| What was just completed | What's next |
|---|---|
| Grounded the capture and checked the proposed scope against the live issue. | Review and land the Conveyor preparation, then have Jog revalidate before any execution pickup. |

## Recon Map

Prepared against `origin/development` at `b257020386632a82638351bd5fa300d858219b08`. The indexed primary was at `e22fd2374b54af062cfc661f9eaa65d22aa85fba`. Its graph supplied leads, with exact source and test ranges read in the disposable clone. Selection was bounded to three open issues and one read-only research attempt, with a deadline of 21:06:39 UTC on 2026-11-29. Implementation starts with the named subsystem owner after pickup.

### Refresh (2026-11-30)

Jog parked this lane with `stale-evidence` (GH-1664) because `skills/1-hourly/kickstart/SKILL.md` changed after `prepared_commit` `b257020386632a82638351bd5fa300d858219b08`. The edits are in Section 1 (Parent item 2, `--save-inputs` guidance) and Section 6 Step 2 (items 2–4: `--save-inputs` guidance, shifted `build_queue.py` line references and three new `Not queued` classes from GH-1714). Step 5 (the cited booking recipe) is byte-identical (old lines 623–643, now 630–650). The other cited paths (`run_record.py`, `gate_receipt.py`, `rtl.py`, `jog_run.py`, `githooks/pre-push`, `test/lane-attempt-cap.sh`, `test/gh280-jog-marathon-adapter.sh` and both `TESTS-RESULTS/` files) have identical Git blobs at `e8b4670bf0bba6157eebd1bdf2b7da4e38820447`. The refresh updates only the line range, the `SKILL.md` evidence identity and `prepared_commit`. Scope, acceptance and probes are unchanged.

### Current behavior and boundaries

- `skills/1-hourly/kickstart/scripts/run_record.py:706–713,782–797` routes the CLI to `checkpoint_record`. Lines 519–588 enforce clone confinement and select the actual checkpoint branch. Lines 590–599 stage and commit only the redacted snapshot. Lines 602–609 compare exact remote and local heads, check hook wiring when they differ, then push without a reservation.
- `githooks/pre-push:90–98` checks admission before route selection. `utils/py/gate_receipt.py:110–187,190–206` validates branch, origin, candidate and context and exposes the canonical manual writer. `utils/py/rtl.py:69–114,149–190` writes consumed attempts under its lock and archives on completion. A retry sees the committed snapshot and existing consumed rows. Post-push accounting errors need truthful status and same-candidate recovery.
- `utils/py/jog_run.py:1374–1413` is the existing pattern for receipt publication. PR #1672 covers that producer. Kickstart's Step 5 at `skills/1-hourly/kickstart/SKILL.md:630–650` still requires manual booking on the chosen branch in the landing clone for this separate producer.
- GH-1576 retained a real hook refusal with an absent remote ref. The transcript did not capture the wrapper exit status. GH-1543 recorded confinement, redaction, retry and same-head controls. The Day 3 operator log is referenced by #1673. Its private path was unnecessary to establish the source and gate behavior.

## Acceptance

- [ ] A wired disposable checkpoint clone pushes to a local bare origin without a parent reservation. Its exact remote branch reaches the returned `head_sha` and one manual reservation is completed and archived through the existing writer. Book on the actual branch after its selection and the remote-head comparison.
- [ ] A failed gated push keeps the checkpoint commit recoverable and consumes the reserved attempt. A repeat under the same run identity observes the existing count. Exhaustion refuses without pushing or changing the remote ref. A later successful publication archives the current budget and supports the next distinct checkpoint.
- [ ] With the same published SHA, or without `--push`, book nothing. Preserve existing redaction, confinement, hook verification and result fields. If supporting the existing caller-owned reservation during rollout, validate that it matches before use and avoid double booking or closing another caller's attempt.
- [ ] Run the existing Python manual-writer coverage at `test/gh280-jog-marathon-adapter.sh:693–772` in a disposable full clone. The legacy cap suite is adjacent coverage. Replay the checkpoint-specific checks with the installed hook and retain the refused baseline, finished candidate row, failed retry and cap controls. GH-1576's synthetic wiring checks alone do not prove accounting admission.

### Scope and tolerances

Extend the checkpoint writer and align the Kickstart recipe. Use the documented `<run>-checkpoint-publish` convention or a compatible derivation stable across retries, with distinct runs separated and accounting rooted in the existing coordinator. Resolve identity derivation against the recipe at implementation time. Use `manual_attempt_start` and the matching finish API with scoped context handling. The source probe treats the absence of that reservation writer in the checkpoint module as unfinished. Keep current gate, cap, snapshot schema and storage. A failure after the remote advances must report that fact and keep accounting recoverable through the existing writer. Roll back the runtime and recipe together to restore manual booking, retaining attempt history.

### Rating rationale

Priority 92 and severity 82 reflect confirmed blockage of supervised checkpoint publication until a manual intervention, with a working recovery. Appeal is neutral 50. Cheapness 77 reflects reuse of the canonical writer plus a focused real-gate replay. GitHub title/body searches for attempt reservation in Nov 16–29 versus Nov 02–15 surfaced this checkpoint incident and the separately affected Jog receipt producer (#1653) in the recent window, and the accounting policy issue #1399 in the earlier window. Day 3 and Run D references are supporting context rather than independent counts. Other local checkpoint attempts are unknown.

## Evidence identities

- `skills/1-hourly/kickstart/scripts/run_record.py` · Git blob `d2a786c34caf3a8deb1ac7b152b66893fdee9617` · SHA-256 `479f48cbd83de4ecaa19a0dd6eddf95b1a20476a65b62e5a37cfdad22cbffa37`
- `skills/1-hourly/kickstart/SKILL.md` · Git blob `fbf8283a08cf474574636b795bb48e8161577199` · SHA-256 `9722bdf08ad1bf258fb95e7a4d23370ee0d39f8545c52b81241f1e1223a0e779`
- `utils/py/gate_receipt.py` · Git blob `dc08dfea9d78dd527e12a328a226f05a940458cc` · SHA-256 `95bd28add7e2240ae2d1d86071ce88e0d9324fb65fa520ba037d2ea75939114c`
- `githooks/pre-push` · Git blob `0ebffb81175f1779b9111f6cbd928a6f7da4f50f` · SHA-256 `062ada684bedf828b184b862d22e60e7944221a2622bdc542b4d3dbb801299e6`
- `test/lane-attempt-cap.sh` · Git blob `0367dfc0ddb34b94337139274ccd1c599718985d` · SHA-256 `146d4b62971033868c412ca171f7542610febb85d6c19256fa01ad1f5944fdc3`
- `test/gh280-jog-marathon-adapter.sh` · Git blob `072448107431b8759ddae2067ab9949d7b9a84a6` · SHA-256 `1eee008b1d3956f6dd10ba4fcd961c3477d349c1d6459c678aa8f615d994d616`
- `TESTS-RESULTS/2026-11-21+GH-1576/real-gate.log` · Git blob `d41a19416ba0d089935d24256537d8b4ed0b68a4` · SHA-256 `be43de986fff781475b480db2c92a8637aa6e0bfec8d9423a66c8fcc176e120e`
- `TESTS-RESULTS/2026-11-20+GH-1543/manual-check.md` · Git blob `27a5e59845de8d7fb444680e0194d9ed9c0cea9f` · SHA-256 `8c4ac7210e78aebc4e70937873b41a4e0c8719a54c1944127dfcc582aead9ae6`

## PRS

Ledger selection `rmi-01M8MHVDFZ4APA45KMRJ7DRWYF` · rated **92/82/50/77** · no override.

## Swarm Preflight Contract

```json
{
  "target": {
    "repo": ".",
    "ref": "development"
  },
  "prepared_commit": "e8b4670bf0bba6157eebd1bdf2b7da4e38820447",
  "gate": "bash test/gh280-jog-marathon-adapter.sh",
  "fix_probes": [
    {
      "type": "grep_absent",
      "path": "skills/1-hourly/kickstart/scripts/run_record.py",
      "pattern": "\\bmanual_attempt_start\\b"
    }
  ],
  "artifacts": [
    "skills/1-hourly/kickstart/scripts/run_record.py",
    "skills/1-hourly/kickstart/SKILL.md"
  ],
  "remediation": {
    "source": "https://github.com/HiQS-Labs/XYZ-forge/issues/1673",
    "criteria": "With a real installed gate and local bare origin, checkpoint --push reserves on the selected branch using stable run-scoped identity and canonical accounting, sends the context to the gated push, and completes the reservation only on publication. Failed push consumes an attempt, cap refusal leaves origin unchanged, and same-head/no-push path books zero."
  }
}
```

## Merge evidence

- PR #1721 merged 2026-11-29 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).

## Merge evidence

- PR #1699 merged 2026-11-29 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
