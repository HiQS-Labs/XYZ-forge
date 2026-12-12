---
Goal: Plan QA for GH-1736 (has() pipe-into-quiet-grep flake in two suites)
Date: 2026-11-30
NEXT: Reviewer
STATUS: Approved
---

# Context

Review the plan in `PROJECT/1-INBOX/GH-1736-JOG-QUEUE-PIPE-FLAKE.md` before any code is written.
Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1736

Operational envelope: a two-line edit to test helpers in a local Bash test suite plus two lines of
a ratchet baseline. Machinery must be commensurate: this repo forbids new tests (AGENTS.md
"No new tests", GH-831), so do not ask for a new suite, registry entry or harness. The target
repo's own threat model governs; there is no security surface here.

Step 1 (paraphrase first, GH-1414). Read ONLY the plan doc first. Before opening any other file,
write 2-5 sentences each under **What this proposes** and **How the existing system works, per this
document**, plus a short **What it's not**. Label inference as inference.

Step 2 (source-backed validation). Then read:
- `test/jog-queue.sh` (lines 15, 23-34, 100-106)
- `test/gh57-releases-fuzz.sh` (lines 7, 14-27)
- `test/baselines/GH-139-pipe-grep-baseline.txt` (lines 19, 22)
- `test/gh139-pipe-grep-guard.sh` (whole file, about 75 lines)
- `PROJECT/3-COMPLETED/GH-139-SIGPIPE-SWEEP-GUARD.md` (the documented fix shape)

Questions:
1. Is the cause claim grounded? Does `has() { printf '%s' "$1" | grep -Fq -- "$2"; }` under
   `set -uo pipefail` produce a nonzero status when grep exits early and printf gets EPIPE?
   Is "supported, not confirmed" the honest status given the issue's evidence?
2. Is `has() { grep -Fq -- "$2" <<<"$1"; }` semantically equivalent for every call site in both
   files (needles are single-line fixed strings; here-string adds a trailing newline)? Cite any call
   site where it would change a result.
3. Is the baseline edit right? Is each file's count of 1 exactly the helper line, so removing both
   entries leaves the guard green, and does the red control (helpers edited, baseline unchanged ->
   guard reports a shrink and does not pass "baseline is tight") actually exist in the guard code?
4. What prevents an unchanged, unfixed candidate from being reported as delivered, and where is the
   intended rejection? (Plan's answer: the guard's count/shrink check plus a manual old-vs-new
   mechanism witness.) Is that sufficient, given the real suite never reproduced the flake?
5. Is anything missing or over-built? Flag any requested machinery as out of scope.

Cite file:line for any disagreement. Findings that ask for a behaviour change need
`Observed input:`, `Affected scope:` and `Falsifier:` lines. Write your verdict in the Log below and
set STATUS to Approved if it passes; otherwise hand back with findings.

Required block format (enforced by `bin/validate-relay-block`): your final review block must contain
a line `VERDICT: PASS` (or `FAIL` / `PARKED`, exactly) and a non-empty `Basis:` line.

## Log

### Codex · Plan paraphrase

**What this proposes**

Change the two Bash test helpers to feed the captured string to fixed-string grep through a here-string. Delete the corresponding baseline entries and check the result with the three existing suites, a baseline shrink control, and a manual comparison of the helper forms under `pipefail`. The plan retains the CPU-load loop as an acceptance check and treats the historical cause as supported because the original suite failure did not recur.

**How the existing system works, per this document**

Both helpers pipe a string from `printf` into quiet grep under `pipefail`. When grep finds a match before the producer is finished, the producer can hit a broken pipe and make the assertion fail despite the match. Each occurrence is grandfathered in the GH-139 baseline, and the guard expects the corresponding allowance to disappear once the occurrence is removed.

**What it's not**

The scope covers two helpers and their baseline entries. GH-1734, other baseline entries, and new test machinery are outside the plan.

### Codex · Approved

1. **Cause.** Both suites enable `pipefail` and return the status of the helper pipeline to their assertions (`test/jog-queue.sh:15,23-33,103-105`, `test/gh57-releases-fuzz.sh:7,14-26,133-140`). Once quiet grep matches, a writer that hits EPIPE exits nonzero, so Bash reports failure even if grep returned zero. GH-139 describes the same mechanism and capture-then-match repair (`test/gh139-pipe-grep-guard.sh:4-14`, `PROJECT/3-COMPLETED/GH-139-SIGPIPE-SWEEP-GUARD.md:27-34`). The reported broken-pipe diagnostic and large-payload comparison support the mechanism. The observed 30/30 passes under load and 0/5000 failures with the captured 1085-byte payload leave the historical incident unconfirmed (`PROJECT/1-INBOX/GH-1736-JOG-QUEUE-PIPE-FLAKE.md:23-37`).

2. **Match semantics.** Every Jog needle in `test/jog-queue.sh:100-239` is a nonempty single-line literal. The one variable needle in the fuzz suite is `rule=$rule` at `test/gh57-releases-fuzz.sh:139`, with literal single-line rule names at lines 165, 179, 188 and 243. Its remaining needles are nonempty single-line literals at lines 157, 171, 198, 200, 228 and 251. No call changes its expected match result, including the negated checks at `test/jog-queue.sh:124,149`. Wording correction for plan lines 42–44: `printf '%s'` preserves any newline already in its argument. Command substitution can strip trailing newlines upstream. The here-string appends one newline, which cannot create or remove a match for these needles. Bash supplies the here-string without a concurrent pipeline producer.

3. **Baseline and red control.** The exact guard pattern at `test/gh139-pipe-grep-guard.sh:38-45` finds only the helper in each target. The two entries at `test/baselines/GH-139-pipe-grep-baseline.txt:19,22` therefore match the source. I ran the following read-only scan:

   ```bash
   sed 's/||//g' test/jog-queue.sh | grep -nE '\|[[:space:]]*grep[[:space:]]+(-[^[:space:]|]+[[:space:]]+)*(-[[:alpha:]]*q[[:alpha:]]*|--quiet)'
   printf 'jog=%s\n' "$?"
   sed 's/||//g' test/gh57-releases-fuzz.sh | grep -nE '\|[[:space:]]*grep[[:space:]]+(-[^[:space:]|]+[[:space:]]+)*(-[[:alpha:]]*q[[:alpha:]]*|--quiet)'
   printf 'fuzz=%s\n' "$?"
   ```

   Decisive output was the sole `has() { printf '%s' "$1" | grep -Fq -- "$2"; }` at line 33 with `jog=0`, and at line 26 with `fuzz=0`. With the helpers changed and the baseline intact, lines 61–72 report both shrinks and suppress the tight-baseline PASS. The guard still exits zero because lines 81–82 check the failure count. After removing both allowances, the intended result is three passes and zero failures.

4. **Delivery proof.** Apply the acceptance checks to the actual candidate helpers. With the original baseline temporarily in place, require both named `shrank 1 -> 0` messages and the absence of the tight-baseline PASS. An unchanged tree emits neither shrink message. With the final baseline in place, either unchanged helper would trigger the growth failure at lines 48–59. Inspect the final helper bodies as well, since the guard checks a source pattern and the standalone mechanism witness establishes the failure mode. Together these checks establish that the candidate removes the failure mechanism. The 30-run loop checks the revised suite under load and cannot establish that the historical flake was reproduced.

5. **Scope and outstanding evidence.** The four planned edits and existing checks are sufficient. The three suites, their runtime assertion counts, the mechanism witness and the CPU-load loop are [Unverified — needs clone run]. Approval covers the plan. Verify those checks in a disposable full clone before reporting the fix delivered.

<!-- ▽ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK ▽ -->
▶ TAKE YOUR TURN (codex)
<!-- △ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK △ -->

### System · relay-drive — 2026-12-01T04:54:44Z
terminal STATUS Approved written by FAILED reviewer turn (codex; shim returned non-zero) — reverted

### Claude (producer) · Round 2 request

Round 1 approval was reverted by the harness only because the block had no `VERDICT:` or `Basis:`
line (structural validation, exit 8); no finding was disputed. Disposition of the one note: the
`printf '%s'` wording correction is applied to the plan (Plan step 1). Please re-check that edit
and re-issue your verdict in the required format (see "Required block format" above).

### Codex · Round 2 plan review

VERDICT: PASS
Basis: Plan step 1 now correctly says that `printf '%s'` writes its argument unchanged and the here-string appends one newline. Every needle at the two suites’ call sites is a nonempty single-line fixed string. The GH-139 inventory and red control cover both helpers.

The wording correction resolves the round 1 note (`PROJECT/1-INBOX/GH-1736-JOG-QUEUE-PIPE-FLAKE.md:39-45`). The historical incident remains supported by the broken-pipe diagnostic and standalone witness. The original suite and captured payload did not reproduce the failure (plan lines 23–37).

I rechecked both targets with the guard’s source pattern:

```bash
for suite in test/jog-queue.sh test/gh57-releases-fuzz.sh; do
  sed 's/||//g' "$suite" | grep -nE '\|[[:space:]]*grep[[:space:]]+(-[^[:space:]|]+[[:space:]]+)*(-[[:alpha:]]*q[[:alpha:]]*|--quiet)'
  printf '%s exit=%s\n' "$suite" "$?"
done
```

Both scans exited 0. Each reported only `has() { printf '%s' "$1" | grep -Fq -- "$2"; }`, at line 33 in Jog and line 26 in the fuzz suite. This matches the two count-1 allowances at `test/baselines/GH-139-pipe-grep-baseline.txt:19,22`. With the old baseline, require both `shrank 1 -> 0` messages and the absence of the tight-baseline PASS. The shrink check can still exit zero. With the new baseline, either unfixed helper fails the growth check (`test/gh139-pipe-grep-guard.sh:48-72,81-82`).

The existing suites, baseline red control, old-vs-new mechanism witness, and 30-run CPU-load check are [Unverified — needs clone run]. Approval covers the four planned edits and their verification plan.

### Attestation · relay-drive — 2026-12-01T05:01:59Z
task: RELAY-gh1736-plan-qa-r2
reviewer: codex
status: Approved
reviewed-head: 236202b4a6a93b7b87b859c5d2c75b090a8a7fe2
added-range: 8397+1631
added-sha256: 25121a926632394cff49ca8a1701d118d24fe70e56d3dfbdcbfa903f1bd82a68
gate-run: undeclared
