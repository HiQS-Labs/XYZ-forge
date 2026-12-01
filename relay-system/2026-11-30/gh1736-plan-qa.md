---
Goal: Plan QA for GH-1736 (has() pipe-into-quiet-grep flake in two suites)
Date: 2026-11-30
NEXT: Reviewer
STATUS: Open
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

## Log

<!-- ▽ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK ▽ -->
▶ TAKE YOUR TURN (codex)
<!-- △ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK △ -->
