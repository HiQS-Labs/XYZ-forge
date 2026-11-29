# GH-1714 evidence: the router files records under "Not queued", and each run can save replayable inputs

Base `b82a45bd5`. Manual checks only; no new suite (GH-831). The raw captures stay in scratch, because they hold issue and pull-request bodies and comments. This folder holds the receipts, redacted for the owner login and machine paths, and the hashes of the captures.

| Check | What it observes | Result | Receipt |
|---|---|---|---|
| A1 | Base router against candidate on the frozen 2026-11-19 inputs, committed arguments | Byte-identical. The same eight historical titles match "Not queued" in both. The base already differs from the committed 2026-11-19 replay, which is historical evidence only. | `a1-a2.txt` |
| A2 | Two live runs with `--save-inputs`, then a replay from each capture | Unscoped: four files, replay identical. Scoped with `--daily-goals 1695`: six files, a lookup log of two entries, replay identical. The repository is untouched. | `a1-a2.txt`, `capture-hashes.json` |
| A3 | Which issue IDs move, base against candidate | Exactly the nine record issues move from "Needs the operator" to "Not queued", on the live capture and on a synthetic bundle. Every other line is unchanged. | `a3-a6.txt` |
| A4 | Red controls | Six work titles stay parked. A hold beats the record rule. One record turned into a work title moves eight, not nine. Five refusals come before any fetch or write. One lookup removed from the log breaks the replay. The mixed-lookup and changed-state fixtures replay identically with the log and differ with one row per number. | `a3-a6.txt` |
| A5 | `test/gh280-jog-marathon-adapter.sh`, the existing suite that copies the router, in a disposable clone | see `suites-and-gate.log` | `suites-and-gate.log` |
| A6 | Smoke | The scoped version-1 run record built from the captured queue validates, exit 0. The documented resume line is unchanged. | `a3-a6.txt` |

## The nine that move

#1609, #1610 and #1611 (daily ledgers), #1657 (an engineering batch), #1658 and #1659 (Run A and Run B), #1695 (Run C), #1634 (a merge-sequence record) and #1616 (the fix-candidates list). The exact figure is the router's own replay, not a title match.

## How the capture works

`--save-inputs <folder>` writes, once, after a live run's last fetch: `pr_minder.json`, `pr_meta.json` and `issues.json` as fetched, `replay.json` with the arguments and the ready replay command, and, when a daily-goals issue scoped the run, `daily_goals.json` and `lookups.json`. The lookup log keeps every extra issue lookup in call order, with the row returned or null for a failure. `--lookups-json` hands each row back at the step that asked for it, so the replay follows the live code path with the live results.

It is refused before any fetch or write with a replay flag, on a non-empty folder, and when `--out` is the capture folder or lies inside it.

## Recorded limit

A record whose title carries a file extension, or a `documentation` or `bug` label, still lands in bucket F or E, because the order of the closed list is unchanged.

## Review state

Plan review: three rounds on the relay with Codex, each asking for changes; an Agy consult rated revision 2 ready with small guardrails; a GLM-5.3-Flash read agreed with the first round. The third round reached the cap with one blocker open. The agent's override at the cap is recorded on #1714: the open finding was folded into the build as the ordered lookup log, and A4's two scripted fixtures are the proof.

Final review: pending.
