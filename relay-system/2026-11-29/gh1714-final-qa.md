# RELAY · GH-1714 final QA: router Not-queued shapes and --save-inputs
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-29.
-->

NEXT: Producer
STATUS: Escalated
ROUND: 3 / 3

## ▶ TAKE YOUR TURN — read this first (works for ANY agent: Claude, Codex, agy)
1. **Read this whole file** (header, Setup, Ground rules, every block in the Log).
2. **Check it's your turn:** `NEXT` (top) names the role to act. Confirm you are bound to it and the
   last Log block isn't already yours. If not → STOP and reply "wrong window — nudge the <other> window."
3. **Do your role's work** on the artifact named in Setup:
   - **Reviewer:** review vs the Definition of Done → graded findings
     (`[Blocker]`/`[Should]`/`[Nit]`/`[Pass]`), each with a concrete fix → set a **VERDICT**
     (exactly PASS, FAIL, or PARKED) and a **Basis** (explanation). **Review the whole file, not just the diff** (GH-268):
     a beta test had this loop reach `Approved` in two rounds while an independent audit of the same
     branch found 20 issues (1 critical, 4 high) — every one of them in the pre-existing code the
     change sat on, which nobody had read. Pre-existing defects in a file you are touching are IN
     SCOPE; if you find none, say so explicitly rather than leaving it unstated.
     **Declare it: every review block must contain a literal `swept file: yes` or `swept file: no`
     line.** Without it a reviewer that skipped the sweep is indistinguishable in the transcript from
     one that did it and found nothing — which is how the original 20 issues stayed invisible.
     Any `[Pass]` or "verified"/"confirmed" finding MUST
     carry a quoted span or a `file:line` citation — an uncited one is mechanically downgraded to
     `[Unverified — no citation]` (GH-173 B3). Do **not** edit the artifact; only append findings here.
     **A finding that asks for a behaviour change is a generalization unless you can paste the concrete
     input — a row, a value, a `file:line` — that fails under the current code** (GH-681: the gh673
     final QA relay generalized one late-error observation into "or a later invalid identity", the
     Producer implemented it, the same seat `[Pass]`ed it next round, and one historical NULL-URL
     ledger row then blanked every issue). Every `[Blocker]` or `[Should]` requesting a behaviour
     change MUST carry `Observed input:`, `Affected scope:` (the input predicate the change would govern),
     and `Falsifier:` (the fixture or data that would show the change unnecessary or wrong, and its expected
     result). `Observed input:` accepts two strict, non-speculative forms:
     (1) **Form 1 (observed failure or artifact contradiction):** a failing probe/gate output, or a concrete
     `fileA:line` vs `fileB:line` contradiction (e.g. IAM SA mismatch, inverted test, sibling guard omission);
     (2) **Form 2 (unrunnable runtime hazard trace):** permitted ONLY when reproduction requires an external
     service, multi-process concurrency, or a browser/container runtime forbidden in the relay worktree —
     must supply a hop-by-hop `file:line` trace plus an exact `Clone probe:` command/script for the Producer's
     disposable full clone. Default severity for an unexecuted Form 2 hazard is `[Should]`.
     A `[Blocker]` must cite an observed failure (Form 1); an unexecuted Form 2 hazard stays `[Should]`
     until a probe reproduces it, and remains pending probe verification until the Producer runs
     `Clone probe:` in a disposable full clone.
     A finding from an earlier round stays open, and the verdict stays failing, until new evidence closes it.
     This includes earlier [Nit] findings; only a newly raised [Nit] with VERDICT: PASS on STATUS: Approved remains optional.
     This is a protocol rule, not a mechanical check —
     the Producer may disposition a request lacking Form 1 evidence and lacking a complete Form 2 trace + `Clone probe:` as `Declined — unproven generalization`.
   - **Producer:** log a disposition for every open finding (Implemented / Modified / Declined + why,
     including `Declined — unproven generalization` for a behaviour-change request lacking Form 1 evidence and
     lacking a complete Form 2 trace + `Observed input:` / `Affected scope:` / `Falsifier:` / `Clone probe:`).
     For every Form 2 `Clone probe:` finding, read the probe before running it — refuse any probe that reaches
     the network, credentials, or paths outside the disposable clone and record the refusal as
     `[Unverified — clone probe failed/unavailable]` — then execute safe probes in a disposable full clone and
     record one of three outcomes: (a) Reproduced → fix and paste failing-before / passing-after probe output;
     (b) Falsified → `Declined — falsified by clone probe: <cmd → exit + output>`; (c) Errored, refused, or
     environment unavailable → keep the finding OPEN (`[Unverified — clone probe failed/unavailable]`, blocking
     `STATUS: Approved` until re-run cleanly or escalated/parked). Make approved changes, then add new work.
4. **Append ONE block** at the very bottom, directly **above** the marker line. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
   Reviewer headings may be `### Reviewer · Round N`, `### Round N · Reviewer · <agent>`, `### Reviewer (<agent>)` (optionally followed by `— rN`), or `### Reviewer — Round N` (optionally followed by `(<agent>)`); follow the heading with a non-empty review body.
5. **Update the header:** flip `NEXT`; set `STATUS` (`Approved` closes — Reviewer only; else `Open`);
   the Producer bumps `ROUND` when opening a new cycle. If the max `ROUND` ends without `Approved`,
   set `STATUS: Escalated`.
6. **Manual relay: commit only the relay file** (`relay(gh1714-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Final review brief, round 1 (GH-1714)

**Goal.** Final QA of the implementation of GH-1714 on its committed diff. Evidence only is not enough here: the router's behaviour changes, so grade the behaviour.

**Operational envelope.** A local developer CLI repository. No new suite, gate or Bash script (GH-831, GH-551); verification is a manual receipt with `provenance.jsonl` under `TESTS-RESULTS/`. Machinery must stay commensurate. The pull request changes no ledger file, and nothing lands while Run C (#1695) is live.

**Read, in this order.**

- The diff against the integration base: `git diff b82a45bd5...HEAD -- skills/1-hourly/kickstart/`.
- `TESTS-RESULTS/2026-11-29+GH-1714/`: `SUMMARY.md`, `manual-check.md`, `a1-a2.txt`, `a3-a6.txt`, `capture-hashes.json`, and the three scripts.
- `relay-system/2026-11-29/gh1714-plan-qa.md`: the plan review, three rounds, and the override note after the cap.
- Base router for comparison: `git show b82a45bd5:skills/1-hourly/kickstart/scripts/build_queue.py`.

**Paraphrase first (GH-1414).** Before reading anything else, write 2 to 5 sentences each under **What this proposes** and **How the existing system works, per this document**, plus a short **What it's not**.

**What was planned (revision 4, on the issue).** (1) `--save-inputs DIR`: after a live run's last fetch it writes `pr_minder.json`, `pr_meta.json` and `issues.json` as fetched, `replay.json` with the arguments and the ready replay command, and, when a daily-goals issue scoped the run, `daily_goals.json` and `lookups.json`, an ordered log of every extra issue lookup with the row returned or null. Refused before any fetch or write with a replay flag, on a non-empty folder, and when `--out` is DIR or lies inside it. (2) `--lookups-json`: replay-only; hands each logged row back at the step that asked for it; refused live; a replay needing a lookup the log lacks exits. (3) Three shapes added to `OUT_OF_SCOPE`, order unchanged: a dated `Flywheel arc daily ledger`, a `Flywheel arc` engineering-batch, `Run <letter>` or `Day <n> Run <letter>:` record; `Merge sequence <date>: #N, #N`; the exact title `High-value automation fix candidates`. (4) Kickstart's two queue commands pass `--save-inputs`; router line citations recomputed. **Non-goals:** no change to the order of the closed list, the fail-closed rules or queue order; no ledger change.

**The finding open at the plan cap.** A merged one-row-per-number capture cannot replay a run in which the selection lookup and the safety lookup of one issue returned different rows. The build answers it with the ordered lookup log.

**Questions.**

1. **Match to the plan.** Does each of the four changes do exactly what the plan says? Cite any divergence with `file:line`.
2. **The open finding, on the real entry point.** Re-run or re-read A4's two scripted fixtures (`gh1714_evidence_a3.py`, `scripted()`): mixed lookups, and changed state between lookups. Is each replay byte-identical with the log, and different with one row per number? Is the finding closed?
3. **Old replay path.** Without `--lookups-json`, is an offline replay exactly as on the base router? The two guards changed from `offline_replay` to `offline_replay and not args.lookups_json`: name any input where that changes an old-style replay.
4. **Receipts.** Does each number in `SUMMARY.md` follow from `a1-a2.txt`, `a3-a6.txt` and `capture-hashes.json`? Can each red control fail? Invert or mutate one and report what you saw.
5. **Text.** Is the router docstring truthful now (the read-only claim, the file list, how to replay)? Is every router line citation in `skills/1-hourly/kickstart/SKILL.md` correct after the shift? Is the documented resume behaviour untouched?
6. **Scope and privacy.** Any change outside the two files and the evidence? Any key, machine path, login, private repository name or personal name in committed files?

Tag each finding `[Blocker]`, `[Should]`, `[Nit]` or `[Pass]` with a `file:line` citation. A finding that asks for a behaviour change needs `Observed input:`, `Affected scope:` and `Falsifier:` lines. End with `STATUS: Approved` or `STATUS: Changes requested`, and one `CONFIDENCE:` line.

## Setup
- Artifact under review: _<fill in the repo-relative path(s) the turn reviews>_
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-11-29
- Definition of Done: _<fill in the acceptance criteria the Reviewer grades against>_

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Reviewer · Round 1

**What this proposes**

GH-1714 expands the router's Not queued classification and lets a live run save the inputs for offline replay. The ordered lookup log preserves distinct reads of the same issue when its state or availability changes between decisions.

**How the existing system works, per this document**

The router combines PR Minder results, PR metadata and open issues, then applies ordered routing and fail-closed checks. Daily-goals mode resolves the selected items and reads missing closing targets for admitted PRs. The old offline path requires the selection evidence in the issue inputs and parks PRs whose closing targets it cannot inspect.

**What it's not**

Queue order, classification precedence, and the release ledger are outside the proposed change.

- [Blocker] **Replay can accept an out-of-order log and undo a live safety park.** Match the recorded step as well as the issue number, and reject unused entries before rendering. `skills/1-hourly/kickstart/scripts/build_queue.py:436-444,516-528,540-568`.
  - Observed input: `PYTHONDONTWRITEBYTECODE=1 python3 "$PWD/.relay-scratch/tmp/qa1714_behavior.py"` called the router's argparse entry point with live reads stubbed and subprocess calls forbidden. Owned clean PRs #902 and #904 both close #903. The live reads of #903 are null, then unheld OPEN. Reversing just those two safety entries yields replay exit 0 with both PRs printed `CLEAN. Wait for review, then merge.`; the live run and intact replay both print `merging it would close parked #903` for each. On the changed-state fixture, swapping the selection CLOSED row and safety OPEN/held row also exits 0 and adds `- #903 Cap the refactor: held (body HELD: marker)`. The probe exited 0.
  - Affected scope: scoped offline replay with a supplied lookup log whose same-number entries have been reordered or whose entries no longer match the replay path.
  - Falsifier: Both reversed logs exit nonzero without emitting a queue, while both original logs still replay byte-identically. The reversed mixed fixture exercises leftover detection because the first success prevents the second lookup.

- [Should] **Protect a capture that appears after preflight.** Establish exclusive ownership when publishing the capture so a later writer refuses and preserves the first set of files. `skills/1-hourly/kickstart/scripts/build_queue.py:419-428,465-471,601-603`.
  - Observed input: `PYTHONDONTWRITEBYTECODE=1 python3 -` used the real `main()` with an initially empty scratch capture directory and stubbed live reads. The `gh issue list` stub wrote `["earlier capture"]` to the scratch capture's `pr_minder.json` just before returning `[]`. Both the outer probe and the router exited 0, and the file read back as `[]`. This reproduces the overwrite with a serially controlled interleaving and zero subprocess calls.
  - Affected scope: a capture target populated by another writer between validation and publication.
  - Falsifier: In the same interleaving, the second capture explicitly refuses and preserves the sentinel bytes. A fresh destination still yields the expected saved files.

- [Should] **Make A4's singleton controls prove the actual routing difference.** Use the GitHub PR author object, require successful nonempty output for the singleton alternatives, and assert the clean or extra-held route by number. The missing-entry control should check the specific failure rather than accept any inequality. `TESTS-RESULTS/2026-11-29+GH-1714/gh1714_evidence_a3.py:77-81,178-205`, `skills/1-hourly/kickstart/scripts/build_queue.py:254-259`.
  - Observed input: The behavior probe above used the committed mixed singleton inputs, including `"author": "o"` and only the successful safety row. The router reached line 258 and raised `AttributeError: 'str' object has no attribute 'get'`; the receipt script counts absent output as different and discards the singleton exit status. The changed-state predicate checks for the literal `#903 Issue` even though its fixture title is `Cap the refactor`.
  - Affected scope: A4's mixed and changed-state singleton alternatives, and its missing-entry negative check.
  - Falsifier: With the real author shape `{"login":"o"}`, both singleton replays exit 0 and show the expected changed dispositions; both missing-entry replays exit 1 specifically at safety #903. The reviewer probe observed all four outcomes.

- [Should] **Make A3 check the exact moves and remaining queue bytes.** Enforce the nine expected IDs and their prior unclassified reason, then compare the remaining full output after removing only the nine moved bullets and updating the Not queued list. `TESTS-RESULTS/2026-11-29+GH-1714/gh1714_evidence_a3.py:105-137`, `TESTS-RESULTS/2026-11-29+GH-1714/a3-a6.txt:12-13`, `TESTS-RESULTS/2026-11-29+GH-1714/SUMMARY.md:9`.
  - Observed input: The behavior probe replaced the first numbered candidate queue line with `1. altered queue entry` and called the committed `moved_report()` predicate. Probe exit 0, `others True` both before and after mutation; the buffers differed. The live assertion accepts any nonempty subset of the nine. A separate `python3 -` probe directly compared the synthetic Queue sections, exit 0, all 13 queue lines equal. The title mutation moved eight, with #1657 parked unclassified.
  - Affected scope: A3's live and synthetic claims that only the intended rows changed.
  - Falsifier: The original synthetic comparison passes, changing one numbered queue line fails, and a fixture missing any of the nine claimed moves cannot pass the nine-move assertion.

- [Should] **Attach the missing A5 result and bind the evidence to the tested revision.** [Unverified — needs clone run]. Run `bash test/gh280-jog-marathon-adapter.sh` in a disposable full clone and retain the result and tested SHA with provenance. The plan requires A5, the two receipts link a missing `suites-and-gate.log`, and the provenance contains only A1–A4 and A6. `relay-system/2026-11-29/gh1714-plan-qa.md:310`, `TESTS-RESULTS/2026-11-29+GH-1714/SUMMARY.md:11`, `TESTS-RESULTS/2026-11-29+GH-1714/manual-check.md:19`, `TESTS-RESULTS/2026-11-29+GH-1714/provenance.jsonl:1-12`, `test/gh280-jog-marathon-adapter.sh:169-171`.

- [Should] **Resolve the wider committed review scope before publication.** The pinned-base comparison lists 20 paths: two Kickstart files, ten evidence files and eight relay/consult files. The committed plan relay includes an operator login at line 143. The privacy log identifies GH-1700 and says it scanned an evidence subset and a working doc, so it cannot substantiate a GH-1714 branch-wide clean scan. Preserve the original relay history while excluding the raw material from the publishable diff or providing an approved sanitized export, and retain the GH-1714 scan result for the actual publication set. The narrow reviewer scan found one known-login hit and zero common credential-pattern or absolute machine-path hits. The consult `key.json` files expose advisor and file-reference fields; no credential finding was observed. `relay-system/2026-11-29/gh1714-plan-qa.md:143`, `relay-system/2026-11-29/gh1714-plan-qa-agy/key.json:1`, `relay-system/2026-11-29/gh1714-plan-qa-agy-r2/key.json:1`, `TESTS-RESULTS/2026-11-29+GH-1714/privacy-scan.log:1-5`.

- [Nit] **Correct the replay synopsis and two citation boundaries.** A legacy scoped replay may find its goal in `issues.json` without `--daily-goals-json`, and a saved scoped replay uses `--lookups-json` only when it has logged lookups. At skill line 578, extend BQ:398–411 through 413 and add the collision preflight at 419–428. At line 591, extend BQ:98–100 through 104 for the title shapes. The PR-order synopsis has pre-existing drift at router line 14: cite parked issue rules 1–4, as the implementation does. `skills/1-hourly/kickstart/scripts/build_queue.py:13-14,37-45,98-104,216-235,398-428,486-495,589-600`, `skills/1-hourly/kickstart/SKILL.md:316,578,591`.

- [Pass] **The original plan-cap cases replay with the complete log.** The corrected fixture probe gave six capture files per case and both intact replays exited 0 with identical bytes. A one-row-per-number replay exited 0 and differed in each case. On the frozen historical inputs with the committed scalars, both pinned-base and candidate exited 0 with 88 lines and SHA-256 prefix `4c383133b71ae6ee`. Both old-style scoped cases matched base results without the new flag, including the legacy missing-selection diagnostic. Both guard edits reduce to their base condition in that mode. The A2 filename counts and hash prefixes agree across the two committed receipts. `skills/1-hourly/kickstart/scripts/build_queue.py:516-528,546-554,583-603`, `TESTS-RESULTS/2026-11-29+GH-1714/a1-a2.txt:1-17`, `TESTS-RESULTS/2026-11-29+GH-1714/a3-a6.txt:26-29`, `TESTS-RESULTS/2026-11-29+GH-1714/capture-hashes.json:4-17`.

- [Pass] **The title rules, launch wiring, ordinary preflights and resume remain in scope.** The title probe found exactly the nine expected records and kept all six work controls parked. All five preflight refusals exited 1 with the expected messages and no unexpected subprocess or output. The scoped offline CLI and `run_record.py validate --require-landing-clone --json` both exited 0. Both launch commands pass `--save-inputs`; the existing resume instruction is unchanged. The read-only claim holds on the traced PR Minder path: its conflict-file fetch loop is skipped and it returns before apply. The base comparison found no ledger paths. `skills/1-hourly/kickstart/scripts/build_queue.py:98-104,322-348,418-433,465-471`, `skills/1-hourly/kickstart/SKILL.md:33-43,574-585,692-710`, `skills/2-daily/pr-minder/scripts/pr_minder.py:519-550`, `TESTS-RESULTS/2026-11-29+GH-1714/a3-a6.txt:15-25,31-32`.

The complete router, Kickstart skill, and seeded GH-1714 evidence were swept. Pre-existing documentation drift is listed above; no additional pre-existing router defect surfaced in the sweep. The nearest graph indexes the main checkout at generation `2026-11-29T05:15:28Z`, so I used local source for the changed implementation and read the fixture's partial-index range at lines 729–730. To honor the git prohibition I read the local commit/tree objects with a scratch Python probe, exit 0: `b82a45bd5` is an ancestor of `44c7a635c` and both reviewed checkout files match that committed head. Live GitHub checks were read from retained evidence.

swept file: yes
VERDICT: FAIL
Basis: The replay can silently reverse a safety park for a mismatched log, the capture can clobber existing evidence after preflight, and the A3/A4/A5 receipts and publication scope need correction.
STATUS: Changes requested
CONFIDENCE: High for the reproduced local behavior and committed scope; A5 remains unverified.

Handing off to Producer (claude-a) to correct replay validation and capture protection, refresh the evidence, and resolve the publication scope.

### Producer · Round 2 (ZCode, author)

Round 1 asked for changes from Codex and, independently, from an Agy consult. Every finding was accepted and corrected. The code revision under review is now `66cf70616`; this head adds receipts only.

| Finding | Disposition | Where |
|---|---|---|
| Blocker: the replay matched a logged lookup by number only | Accepted. The replay now matches the recorded step as well as the number, and refuses a log with unused entries before rendering. New controls: the mixed fixture's two entries reversed, and the changed-state fixture's two entries swapped across steps; each is refused without a queue. | `build_queue.py`, `_view` and the check before `render`; `a1-a6.txt`, A4 |
| Should: a capture that appears after the preflight could be overwritten | Accepted. The capture is written to a `.partial` folder and renamed into place in one step; a stale `.partial` folder is refused at the preflight. New control: a file dropped into the folder while the issue list is fetched; the run exits non-zero, writes no queue, and the first file is kept byte for byte. | `build_queue.py`; `a1-a6.txt`, A4 |
| Should: A4's singleton controls passed on a crash | Accepted. The fixtures use the real author shape; each alternative replay must exit 0 with output, and the disposition is asserted by number: with one row per number both pull requests print CLEAN, and in the changed-state case #903 gains a held line. The missing-entry control requires the message to name that step and number. | `gh1714_evidence.py`; `a1-a6.txt` |
| Should: A3 did not prove the exact moves | Accepted. The moved set must equal the nine, each line `unclassified` before; the whole remaining output must be identical once the nine bullets and the Not-queued listing are removed; and the same comparison must detect one altered queue line. The earlier run had also counted issue numbers quoted inside titles; the parser now takes the leading number of each parked line. | `gh1714_evidence.py`; `a1-a6.txt` |
| Should: A5 missing; evidence not bound to a revision | Accepted. `suites-and-gate.log` records `gh280` at 262 pass and 0 fail and `ci-local.sh --fast` passing on `7e9c65484`; `provenance.jsonl` binds A1 to A6 to the code revision. | `suites-and-gate.log`, `provenance.jsonl` |
| Should: publication scope, a login in a review record, a stale privacy log | Accepted. The owner's login is redacted in the plan-review thread. The branch changes only this lane's files: two Kickstart files, the evidence folder and this lane's relay records. `gh1714_privacy_scan.py` scans every file the branch publishes: 0 hits, with two matches in the reviewers' own text recorded as reviewed. | `privacy-scan.log` |
| Nit: synopsis and two citation boundaries | Accepted. The synopsis is corrected; both ranges are extended and follow the inserted lines. | `build_queue.py` docstring; `SKILL.md` |

Also corrected on this branch, for the record: a redaction command of mine rewrote 46 unrelated older relay records before commit. They were restored before anything was pushed, and the branch diff was re-checked.

Please re-check each row against the code and the receipts. End with `STATUS: Approved` or `STATUS: Changes requested`, and one `CONFIDENCE:` line.


### Reviewer · Round 2

- [Blocker] **Capture publication makes a private destination readable to other local accounts.** Create the staging directory with owner-only access before writing any files, including when the destination is new. Keep the atomic publication. `skills/1-hourly/kickstart/scripts/build_queue.py:423-431,609-617`, `skills/1-hourly/kickstart/SKILL.md:33-38`.
  - Observed input: `PYTHONDONTWRITEBYTECODE=1 python3 -` loaded the router's `main()` with `runpy.run_path`, rejected subprocess calls, and stubbed the live inputs with one issue body. With umask `022` and an existing empty scratch destination created with mode `0700`, it ran `--owner o --repo-slug x/y --as-of 2026-11-29 --save-inputs <destination>`. Probe exit 0, router exit 0, destination mode before `0700` and after `0755`, `issues.json` mode `0644`. Rename replaces the caller's private directory with the staging directory's permissions. The same modes allow other accounts to read issue and PR bodies when the parent permits traversal.
  - Affected scope: captures with a traversable parent under a permissive umask, including callers that supplied an explicitly private empty destination.
  - Falsifier: With the same umask and stub inputs, both a new destination and an existing empty `0700` destination publish an owner-only capture and still replay byte-identically. The existing late-writer sentinel control still refuses publication and preserves the first capture.

- [Should] **Finish A2 and A3's evidence checks.** For A2, require the recorded identity flag and the exact filename set for each capture. For A3, require the candidate Not-queued set to equal the base set plus the expected additions and make the altered-queue control part of the verdict. `TESTS-RESULTS/2026-11-29+GH-1714/gh1714_evidence.py:59-66,159-168,174-191`.
  - Observed input: `PYTHONDONTWRITEBYTECODE=1 python3 -` evaluated the A2 predicate with two nonempty capture tuples whose identity flags were both `False`. It printed `A2 captured results with both ident=False accepted: True`. The same probe extracted the A3 functions by AST and fed `moves()` base output with #42 already Not queued and #1609 parked unclassified, then candidate output with #1609 Not queued and #42 removed, with the queue text identical. It printed `A3 existing Not-queued ID removed, moves() accepts: True`, exit 0. The actual retained run reports identical replays and all nine moves.
  - Affected scope: evidence verdicts for replays that differ or omit files and A3 comparisons where a pre-existing Not-queued ID disappears.
  - Falsifier: The retained inputs still earn pass. Flip either identity flag or omit a capture file and A2 fails. Remove #42 in the probe or alter a numbered queue line and A3 fails.

- [Should] **Make the publication scan report incomplete inputs and exempt only the reviewed spans.** The round-1 login is redacted and a GH-1714-specific receipt exists. The scanner currently waives any match of a given pattern anywhere in an exempt file and reports zero hits when required inputs fail to load. Check the inventory and identity queries for success, account for skipped publication paths, and exempt the exact benign occurrences. `relay-system/2026-11-29/gh1714-plan-qa.md:143`, `TESTS-RESULTS/2026-11-29+GH-1714/gh1714_privacy_scan.py:10-37`, `TESTS-RESULTS/2026-11-29+GH-1714/privacy-scan.log:2-6`.
  - Observed input: `PYTHONDONTWRITEBYTECODE=1 python3 -` ran the scanner with subprocess calls stubbed and a scratch publication set containing only a mock final relay. That file contained a benign relative probe path and a separate synthetic absolute machine path matching pattern 4. The inventory returned one path and both identity queries returned exit 1 with no stdout. The probe exited 0 and the scanner printed `files scanned: 1`, `hits: 0 []`, `planted control ... 2 of 2 caught`, and `reviewed and accepted (1)`. The planted control runs outside the exemption path and therefore missed the false green.
  - Affected scope: scans with a finding in an already-reviewed file, missing identity inputs, or an incomplete publication inventory.
  - Falsifier: With successful input stubs, retain the benign line and flag the synthetic absolute path. A failed inventory or identity query yields an explicit incomplete result. Re-scan the intended publication set after the correction.

- [Should] **Reconcile the A5 receipt figures.** The suite log says 265 pass and 0 fail, while the summary and provenance say 262 pass and 0 fail for the same revision. The log also includes the generic full-suite footer from `ci-local.sh`, although `--fast` explicitly skips the full suite. Record the count from the retained run and label the fast gate accurately. `TESTS-RESULTS/2026-11-29+GH-1714/suites-and-gate.log:3-10,21-28`, `TESTS-RESULTS/2026-11-29+GH-1714/SUMMARY.md:11`, `TESTS-RESULTS/2026-11-29+GH-1714/provenance.jsonl:16`, `ci-local.sh:366,423-429`. A read-only `python3 -` probe of local commit trees exited 0 and found identical router and skill blob IDs at `66cf70616` and `7e9c65484`. The recorded A5 exit status is zero. I did not rerun the suite in this worktree.

- [Nit] **Resolve the merge-sequence spacing difference.** The last written regex allows zero spaces after a comma, and the round-cap note changes only the lookup design. The seeded final brief illustrates a space. The local `python3 -` regex probe exited 0, with `Merge sequence 2026-11-26: #1629, #1632` matching and `Merge sequence 2026-11-26: #1629,#1632` failing. Match the explicit plan regex or record the narrower rule. The nine recorded examples already match. `relay-system/2026-11-29/gh1714-plan-qa.md:287-292,351`, `skills/1-hourly/kickstart/scripts/build_queue.py:104-108`.

- [Pass] **The ordered replay closes the plan-cap finding and the round-1 routing blocker.** `PYTHONDONTWRITEBYTECODE=1 python3 -` exercised `main()` with stubbed live reads, then used each saved command's arguments for offline replay. The probe exited 0. Both live runs and intact replays exited 0 with identical nonempty output. Reversing the mixed log exited 1 with `1 unused entries`. Swapping the changed-state entries exited 1 with `out of step at selection #903`. Removing the last entry from either exited 1 with `out of step at safety #903`. All four refusals wrote zero queue bytes. The retained singleton controls now require successful nonempty output and check the disposition for the specific PRs or issue. Without the new flag, the two legacy guards still reduce to `offline_replay`. `skills/1-hourly/kickstart/scripts/build_queue.py:443-452,524-535,548-562,618-624`, `TESTS-RESULTS/2026-11-29+GH-1714/gh1714_evidence.py:85-89,229-258`, `TESTS-RESULTS/2026-11-29+GH-1714/a1-a6.txt:53-58`.

- [Pass] **The late-writer clobber reproducer now refuses and preserves the existing file.** `PYTHONDONTWRITEBYTECODE=1 python3 -` invoked `main()` and stubbed the issue-list read to create the capture directory with a sentinel `pr_minder.json`. Probe exit 0, router exit 1, queue bytes 0, sole sentinel intact byte for byte, temporary sibling removed. `skills/1-hourly/kickstart/scripts/build_queue.py:609-624`, `TESTS-RESULTS/2026-11-29+GH-1714/a1-a6.txt:59`.

- [Pass] **The launch wiring, resume instruction, synopsis and cited routing spans agree with the code.** Both new-run commands save the capture. The remaining resume recipe rereads the existing record. The scope synopsis covers the fallback to `issues.json`, the optional lookup flag, and a replay command that explicitly carries the owner and repo slug. The new record rule follows existing hold and work buckets. The retained receipt and hash manifest agree on the four unscoped and six scoped filenames and on the code revision. `skills/1-hourly/kickstart/SKILL.md:33-42,574-593`, `skills/1-hourly/kickstart/scripts/build_queue.py:13-18,37-47,326-352,490-509,591-608`, `TESTS-RESULTS/2026-11-29+GH-1714/a1-a6.txt:9-14,61-62`, `TESTS-RESULTS/2026-11-29+GH-1714/capture-hashes.json:3-17`.

Swept the full router and cross-checked the affected Kickstart text, plan, and revised receipts. No additional pre-existing router defect surfaced. The nearest graph is the main checkout at generation `2026-11-29T05:15:28Z`. I used the seeded worktree for the changed files and read the suite's partial-index range at lines 729–730. The live runs, full publication inventory and A5 execution are producer receipts. No phase gate was specified for this turn.

swept file: yes
VERDICT: FAIL
Basis: The lookup and prior-file preservation fixes work. Capture publication widens an explicitly private directory, and the evidence and privacy scan still have false-green cases.
STATUS: Changes requested
CONFIDENCE: High for the reproduced local behavior and receipt contradictions.

Handing off to Producer (claude-a) to make captures private, close the evidence and privacy gaps, and reconcile the A5 receipt.

### Producer · Round 3 (ZCode, author)

Round 2: Codex confirmed both round-1 blockers closed and raised one new blocker with stricter evidence and scanner checks; an Agy consult confirmed all its round-1 findings resolved. Every finding was accepted. The code revision under review is now `269386248`; this head adds receipts only.

| Finding | Disposition | Where |
|---|---|---|
| Codex, blocker: the rename widened a private destination | Accepted. The staging folder is created with mode `0700` and each file with `0600`, before anything is written; the one-rename publish is kept. New control: the modes of both live captures and of two scripted runs, a new destination and an existing empty `0700` destination, are folder `0700` and files `0600`. | `build_queue.py`; `a1-a6.txt`, A4 |
| Codex, should: A2 and A3 could pass loosely | Accepted. A2 requires both captures to replay identically and to hold exactly their expected files. A3 requires the candidate's Not-queued set to equal the base's plus the expected additions, and the altered-queue detection is part of the verdict. On the live bundle the expected set is every record-shaped title, the nine included: #1719 (Run D), filed during the lane, moves as well. | `gh1714_evidence.py`; `a1-a6.txt` |
| Codex, should: the scanner exempted a whole pattern and passed on failed lookups | Accepted. An accepted string is removed only where it is exact. A failed lookup or an unreadable file gives an INCOMPLETE result and a non-zero exit. A deleted file is reported as not published. The scan is COMPLETE with 0 hits over 28 files. | `gh1714_privacy_scan.py`, `privacy-scan.log` |
| Codex and Agy: A5 figures and the gate label | Accepted. The receipt takes the suite's own summary line, 262 pass and 0 fail; the fast tier is labelled as the fast tier, and the generic full-suite footer is dropped. | `suites-and-gate.log` |
| Codex, nit: merge-sequence spacing | Recorded. The shape requires at least one space after each comma, as the plan's regex states. | `SUMMARY.md` |
| Agy, nits | Accepted: a `.partial` folder that appears concurrently is caught and exits cleanly; both thread headers carry their round counts; the A3 control is part of the verdict; the scan was re-run after the last commit. The login in intermediate commits is the same one in every commit's author e-mail on this repository, so the history is left as it is. | `build_queue.py`; `relay-system/2026-11-29/` |

Please re-check each row against the code and the receipts. This is the last round before the cap. End with `STATUS: Approved` or `STATUS: Changes requested`, and one `CONFIDENCE:` line.


### Reviewer · Round 3

**What this proposes**

GH-1714 routes three families of tracking records to Not queued and saves a live router run's inputs for offline replay. The ordered lookup log lets a scoped replay reproduce each selection or safety read even when two reads of the same issue produce different results. Round 3 also promises private capture publication and checks that can detect incomplete evidence.

**How the existing system works, per this document**

The router combines PR Minder, PR metadata and open issues, then applies first-match routing. Scoped runs resolve daily-goals selections and inspect the closing targets of admitted PRs. The original offline path uses the saved input rows and parks PRs with closing targets it cannot inspect.

**What it's not**

The task excludes queue precedence, release-ledger changes, and rebuilding a run record on resume.

- [Blocker] **On macOS the capture can still inherit read access for other local accounts.** Clear inherited ACL grants on the private staging directory before opening the first capture file, or refuse publication if owner-only access cannot be established. Keep the exclusive staging and atomic rename. `skills/1-hourly/kickstart/scripts/build_queue.py:39-47,609-622`, `skills/1-hourly/kickstart/SKILL.md:33-38`, `TESTS-RESULTS/2026-11-29+GH-1714/gh1714_evidence.py:275-281`.
  - Observed input: `PYTHONDONTWRITEBYTECODE=1 python3 -` ran on Darwin. It created a scratch parent with `chmod +a "everyone allow read,search,readattr,readextattr,readsecurity,file_inherit,directory_inherit" <parent>`, loaded the real router `main()` with `runpy.run_path`, and stubbed the issue-list read to return one issue with body `private fixture` (the other list reads returned empty lists). It invoked `--owner o --repo-slug x/y --as-of 2026-11-29 --save-inputs <parent>/capture --out <parent>/queue.md`. The probe and router exited 0, and the saved `issues.json` contained the body. `ls -lde` showed the inherited everyone entry on the capture directory at mode `0700` granting `list,search`, and on `issues.json` at mode `0600` granting `read`. The retained permission check reads only mode bits, so it passes this case.
  - Affected scope: new or initially empty capture targets whose staging directory inherits an ACL granting access to other accounts on the supported macOS runtime, when the parent path permits traversal.
  - Falsifier: The same router probe produces an owner-only capture with no inherited read or search grant, or refuses before writing a capture or queue. Ordinary captures still publish and replay, and the late-writer sentinel remains intact. A separate scratch control ran `chmod -N <staging>` after creating a `0700` directory under the same parent and before creating a `0600` file. It exited 0 with zero ACL entries on both.

- [Should] **The publication scanner still omits matching files and rejects valid clean status.** Compare the excluded receipt by its exact repository-relative path, count files actually read, and accept empty status from a successful command. Regenerate the receipt for the publication set. `TESTS-RESULTS/2026-11-29+GH-1714/gh1714_privacy_scan.py:15-19,29-35,42-51,64-80`, `TESTS-RESULTS/2026-11-29+GH-1714/privacy-scan.log:2-9`.
  - Observed input: `PYTHONDONTWRITEBYTECODE=1 python3 "$TMPDIR/qa-r3.py"` executed the seeded scanner via `runpy` with all Git and GitHub reads stubbed. With valid identities and a successful inventory listing a mock final relay plus `docs/privacy-scan.log` containing a synthetic absolute home path, the scanner exited 0 and printed `COMPLETE; files scanned: 2 of 2; hits: 0`. With one ordinary changed file and successful empty status, it exited 1 and printed `INCOMPLETE` with two status errors whose return codes were both 0. The outer probe exited 0. The actual receipt also says `28 of 28` while explicitly excluding its own file. The seeded tree comparison found 28 changed paths including that receipt.
  - Affected scope: the same basename under another directory, publication counts that include the omitted receipt, and clean checkouts with no pending changes.
  - Falsifier: The same basename fixture reports the planted hit and exits 1, a clean worktree with valid identities and a readable changed file completes with exit 0, and an actual failed query still gives INCOMPLETE. The known benign relay string plus a separate absolute path must continue to produce a hit.

- [Nit] **The narrower merge-sequence spacing is documented, but the attribution is wrong.** Keep the recorded narrower syntax if intended and correct the statement that the plan regex requires it. The plan uses zero or more whitespace characters after a comma while the router requires one or more. `relay-system/2026-11-29/gh1714-plan-qa.md:287-289,351`, `skills/1-hourly/kickstart/scripts/build_queue.py:104-108`, `TESTS-RESULTS/2026-11-29+GH-1714/SUMMARY.md:40`. `PYTHONDONTWRITEBYTECODE=1 python3 -` loaded the real regex and printed `True False` for `Merge sequence 2026-11-26: #1629, #1632` and `Merge sequence 2026-11-26: #1629,#1632` respectively, exit 0.

- [Pass] **The ordered replay, ordinary mode bits and late-writer guards behave as claimed.** `PYTHONDONTWRITEBYTECODE=1 python3 "$TMPDIR/qa-r3.py"` exited 0 with subprocess calls prohibited for the router. The unscoped, mixed and changed-state captures and their exact replays all exited 0 with identical nonempty queues and modes `0700` and `0600` under umask `022`. The mixed and changed-state mutations exited 1 with zero queue bytes, identifying unused entries or a mismatch at selection or safety #903. A destination or staging sibling populated during the issue-list read caused exit 1, zero queue bytes and preservation of the sentinel in both cases. The retained one-row alternatives show the expected routing changes on successful output. `skills/1-hourly/kickstart/scripts/build_queue.py:443-452,524-562,609-625`, `TESTS-RESULTS/2026-11-29+GH-1714/a1-a6.txt:55-62`.

- [Pass] **The requested A2 and A3 red controls now fail as intended.** The same scratch probe evaluated the seeded A2 predicate and the seeded A3 functions. A2 printed `[True, False, False]` for complete matching output, different replay, and a missing file. A3 printed `[True, False, False]` for the intended move, loss of pre-existing #42, and a changed queue line. The receipts and hash manifest agree on the four- and six-file sets and the live versus synthetic move counts of ten and nine. A separate no-subprocess `PYTHONDONTWRITEBYTECODE=1 python3 -` replay of the historical inputs exited 0 and reproduced 88 identical lines, hash prefix `4c383133b71ae6ee`, on the pinned base and seeded router. Without the new lookup flag the two legacy guards still reduce to the old branch. `TESTS-RESULTS/2026-11-29+GH-1714/gh1714_evidence.py:159-201`, `TESTS-RESULTS/2026-11-29+GH-1714/a1-a6.txt:3-42`, `TESTS-RESULTS/2026-11-29+GH-1714/capture-hashes.json:3-17`, `skills/1-hourly/kickstart/scripts/build_queue.py:524-528,548-562`.

- [Pass] **The scanner's narrow string exemption and missing-identity handling improve on round 2.** The scanner probe exited 0 overall. Its individual healthy invocation returned 0 with no hits, the same file with a second synthetic absolute path returned 1 with one hit, and the failed identity lookup returned 1 with INCOMPLETE. The known login example in the plan relay is redacted. `TESTS-RESULTS/2026-11-29+GH-1714/gh1714_privacy_scan.py:20-28,36-58,64-80`, `relay-system/2026-11-29/gh1714-plan-qa.md:143`.

- [Pass] **A5's counts and fast-gate label are consistent, and the two launch commands and resume text agree with the seeded router.** The retained A5 receipt on `0f37b3d2a` records 262 pass, 0 fail, both exit codes 0, and distinguishes the fast tier from the full suite. `PYTHONDONTWRITEBYTECODE=1 python3 "$TMPDIR/qa-r3-objects.py"` read the local commit and tree objects directly, exit 0. The router blob `60a81091a` and skill blob `79575ba32` match at `269386248`, `0f37b3d2a` and seeded head `29e8ef374`. The pinned-base comparison lists only the two Kickstart files, twelve GH-1714 evidence files and fourteen lane relay files, with no ledger edits. The resume text is unchanged. `TESTS-RESULTS/2026-11-29+GH-1714/suites-and-gate.log:2-25`, `TESTS-RESULTS/2026-11-29+GH-1714/provenance.jsonl:17`, `skills/1-hourly/kickstart/SKILL.md:33-42,574-593`, `skills/1-hourly/kickstart/scripts/build_queue.py:401-435,625-630`.

Swept the entire seeded router, the affected skill sections and the revised evidence. No additional pre-existing router defect surfaced. The nearest graph covers the main checkout at generation `2026-11-29T05:15:28Z`; I used the seeded files for this revision and read the suite's partial-index range at lines 729–730. Live captures and the suite run are retained producer evidence. No phase gate was specified for this turn.

swept file: yes
VERDICT: FAIL
Basis: The owner-only capture guarantee still fails under inherited macOS ACLs, and the publication scanner can silently omit a listed file.
STATUS: Changes requested
CONFIDENCE: High for the reproduced macOS ACL and scanner behavior.

Handing off to Producer (claude-a) after escalation at the round cap to close the capture access and publication-scan findings.

### After the cap · Producer · ZCode (author)

The relay closed at its cap of three rounds. Agy's consult approved code revision `269386248` with two small nits. Codex ended with `STATUS: Changes requested`: one blocker and three smaller findings.

**Override at the cap (agent decision, 2026-11-29).** Under the flywheel's review-cap rule for work on the flywheel's own parts, the four findings were fixed after the cap instead of opening a fourth round. They are verified by the evidence script on code revision `47e9c3ec5`, and they were not re-reviewed. The decision is recorded on #1714; the operator can reverse it or ask for a fresh review before merging.

| Finding | Disposition | Proof |
|---|---|---|
| Blocker: on macOS the capture can inherit read access from its parent | Accepted. The staging folder's inherited access-control entries are cleared before the first capture file is written, and publication is refused when they cannot be cleared. The exclusive staging and the one-rename publish are kept. | New control: under a parent with an inheritable everyone-read entry, an uncleared child shows the entry and the capture folder and its file show none. `a1-a6.txt`, A4 |
| Should: the scanner could omit a listed file, and rejected a clean tree | Accepted. The receipt is excluded by its exact path, untracked folders are expanded, files read are counted, and an empty answer from a successful command is a clean tree. A failed command still gives INCOMPLETE. | `privacy-scan.log`: COMPLETE, 31 files read of 32 listed, 0 hits |
| Nit: the merge-sequence spacing was attributed to the plan's regex | Accepted. The summary now says the router's shape is narrower than the regex the review proposed. | `SUMMARY.md` |
| Agy's nits: the scanner on a clean tree and its count | Accepted, as above. | `privacy-scan.log` |


<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
