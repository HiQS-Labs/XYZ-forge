# GH-1714 evidence: the router files records under "Not queued", and each run can save replayable inputs

Code revision `47e9c3ec5`, on base `b82a45bd5`. Manual checks only; no new suite (GH-831). The raw captures stay in scratch, because they hold issue and pull-request bodies and comments. This folder holds the receipts, redacted for the owner login and machine paths, the hashes of the captures, and the scripts that produced them. `a1-a6.txt` is the full output of one run of `gh1714_evidence.py`.

| Check | What it observes | Result | Where |
|---|---|---|---|
| A1 | Base router against candidate on the frozen 2026-11-19 inputs, committed arguments | Byte-identical. The same eight historical titles match "Not queued" in both. The base already differs from the committed 2026-11-19 replay, which is historical evidence only. | `a1-a6.txt` |
| A2 | Two live runs with `--save-inputs`, then a replay from each capture | Unscoped: exactly four files, replay identical. Scoped with `--daily-goals 1695`: exactly six files, a lookup log of two entries, replay identical. The repository is untouched. | `a1-a6.txt`, `capture-hashes.json` |
| A3 | Which issue IDs move, base against candidate | Exactly the nine record issues move from "Needs the operator" to "Not queued", on the live capture and on a synthetic bundle. Each was `unclassified` before. The rest of both outputs is identical, the same comparison detects one altered queue line, and no existing "Not queued" ID is lost. On the live capture a tenth record moves too: #1719 (Run D), filed while this lane ran. | `a1-a6.txt` |
| A4 | Red controls, fifteen of them | Six work titles stay parked. A hold beats the record rule. One record turned into a work title moves eight, not nine. Six refusals come before any fetch or write. One lookup removed from the log breaks the replay. Two scripted fixtures replay identically with the log and differ with one row per number. A reversed log and a step-swapped log are refused without a queue. A capture folder that appears mid-run is kept byte for byte. The capture is owner-only, folder `0700` and files `0600`, for a new destination and for an existing private one. Under a parent that passes an everyone-read access entry to its children, the capture folder and its file carry none. | `a1-a6.txt` |
| A5 | `test/gh280-jog-marathon-adapter.sh`, the existing suite that copies the router, in a disposable clone, on `001241241` (code revision `47e9c3ec5`) | The suite's own summary line: 262 pass, 0 fail. `ci-local.sh --fast`, the fast tier, which does not run the full suite: all steps passed; PDDA no errors. Clone identity unchanged. | `suites-and-gate.log` |
| A6 | Smoke | The scoped version-1 run record built from the captured queue validates with `--require-landing-clone`, exit 0. The documented resume line is unchanged. | `a1-a6.txt` |

## The nine that move

#1609, #1610 and #1611 (daily ledgers), #1657 (an engineering batch), #1658 and #1659 (Run A and Run B), #1695 (Run C), #1634 (a merge-sequence record) and #1616 (the fix-candidates list). The exact figure is the router's own replay. The "moved" set is taken from the leading number of each parked line only, because titles quote other issue numbers.

## How the capture works

`--save-inputs <folder>` writes, once, after a live run's last fetch: `pr_minder.json`, `pr_meta.json` and `issues.json` as fetched, and `replay.json` with the arguments and the ready replay command. When a daily-goals issue scoped the run it also writes `daily_goals.json` and `lookups.json`. The lookup log keeps every extra issue lookup in call order, with its step, its number and the row returned, or null for a failure.

The files are written to a `.partial` folder beside the target and renamed into place in one step. A folder that appears after the preflight is kept, not overwritten. The staging folder is created `0700` and each file `0600`, before anything is written, so the capture is not readable by other accounts on the machine. On macOS, where a parent folder can pass access-control entries to its children, the staging folder's inherited entries are cleared before the first file is written, and publication is refused when they cannot be cleared.

`--lookups-json` hands each logged row back at the step that asked for it. A log that is out of step, or has unused entries when the run ends, is refused without a queue.

Refused before any fetch or write: with a replay flag; on a non-empty folder; when a stale `.partial` folder is there; when `--out` is the capture folder or lies inside it. `--lookups-json` is refused in a live run.

## Recorded limit

A record whose title carries a file extension, or a `documentation` or `bug` label, still lands in bucket F or E, because the order of the closed list is unchanged.

## Review state

**Plan review.** Three rounds on the relay with Codex, each asking for changes. An Agy consult rated revision 2 ready with small guardrails, and a GLM-5.3-Flash read agreed with the first round. The third round reached the cap with one blocker open. The agent's override at the cap is recorded on #1714: the open finding was folded into the build as the ordered lookup log, and A4's two scripted fixtures are the proof.

**Final review, round 1.** Codex and Agy, independently, asked for the same changes: the replay matched a logged lookup by number only; two scripted controls had passed on a crash; the suite receipt was missing; and the privacy log was a stale one from another issue. All were corrected. The evidence script was rewritten with stricter assertions, and every check was re-run on the code revision above.

**Final review, round 2.** Codex confirmed both round-1 blockers closed and raised one new one: the rename replaced a private destination with a folder at default permissions. It also asked for stricter evidence and scanner checks. Agy confirmed all its round-1 findings resolved. All were corrected; the capture is now written owner-only, and the evidence was re-run on the code revision above.

**Rule detail.** The merge-sequence shape requires at least one space after each comma. That is narrower than the regex the plan review proposed, which allowed none. A title without the space stays parked, which is the fail-closed side.

**Corrections made along the way, for the record.** The first evidence run counted issue numbers quoted inside titles as parked issues, and looked for clean pull requests on bullet lines only. Both were faults in the checks; the router behaved correctly. The first scanner exempted a whole pattern per file and reported a clean result when its own lookups failed; it now exempts exact occurrences only and reports an incomplete result. A redaction command of mine also rewrote 46 unrelated older records on this branch before commit; they were restored, and the branch changes only this lane's files.

Privacy: `gh1714_privacy_scan.py` scans every file the branch publishes. Result COMPLETE, 0 hits. A few strings in the reviewers' own text, including one made-up example path, are accepted only as exact occurrences in that one file. A failed lookup or an unreadable file would give an INCOMPLETE result. `privacy-scan.log`.

**Final review, round 3, the cap.** Agy approved the code revision, with two small nits in the receipts. Codex confirmed the round-2 fixes and raised one blocker: on macOS a folder can inherit access-control entries from its parent, so mode bits alone do not make the capture owner-only. It also asked for three scanner corrections and one wording fix.

**Override at the cap (agent decision, 2026-11-29).** Those four findings were fixed after the cap and are verified by the evidence script on the code revision above. They were not re-reviewed. The relay is not approved by Codex: it closed at its cap with changes requested. The operator can reverse this or ask for a fresh review before merging.

**After review.** `origin/development` was merged once: one paragraph of the Kickstart skill text had changed in a run-recovery fix (#1715), and both sides are kept. The router is identical to the code revision above. Every check was re-run on the merged revision.
