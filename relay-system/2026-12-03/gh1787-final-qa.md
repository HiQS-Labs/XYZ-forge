# RELAY · GH-1787 final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-03.
-->

NEXT: Producer
STATUS: Approved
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
6. **Manual relay: commit only the relay file** (`relay(gh1787-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1787-RECEIPT-FRESHNESS.md`, `skills/2-daily/review-pr-xyz/SKILL.md`, `TESTS-RESULTS/2026-12-03+GH-1787/SUMMARY.md`
- Reviewer: codex   ·   Producer: author
- Issue & scope: https://github.com/HiQS-Labs/XYZ-forge/issues/1787 (one file, `skills/2-daily/review-pr-xyz/SKILL.md`: check that a cited receipt covers the reviewed head; freshness and provenance under the Evidence claim). Plan QA: Approved in round 4 (`relay-system/2026-12-02/gh1787-plan-qa.md`, reviewed `945f52664`). Implementation `b1bb67cf5`, evidence `a5cb36f4a`, branch `fix/XYZ-forge-gh1787-receipt-freshness-2026-12-02` off `origin/development@34d478c84`.
- Operational envelope: grade against the stated requirements in #1787 and the plan, commensurate complexity (a one-skill documentation change with recorded manual checks, verified by read-only Git queries), and the repo's stated rails (GH-831 no new tests, GH-430 retained evidence, privacy). Do not demand new suites, scripts, pins or gate machinery. The smokes are manual walk-throughs by the executing agent and are labelled as such; judge whether the recorded evidence substantiates each acceptance row, not whether a model-driven run occurred.
- Source files: `skills/2-daily/review-pr-xyz/SKILL.md`, `PROJECT/2-WORKING/GH-1787-RECEIPT-FRESHNESS.md`, `TESTS-RESULTS/2026-12-03+GH-1787/` (`SUMMARY.md`, `provenance.jsonl`, `witnesses.jsonl`, `witness-prs.md`, `identity.json`, `source-control.txt`, `red-control-1588.md`, `smoke-1608.md`, `smoke-1728.md`, `pdda-run.log`), `relay-system/2026-12-02/gh1787-plan-qa.md`, `utils/py/relay_attest.py`, `test/gh306-registry-bidirectional.sh`, `AGENTS.md`, `RELEASES-DB-FAQS.md`.
- Started: 2026-12-03
- Definition of Done: (1) Every requirement and non-goal in #1787 and the plan's Acceptance is satisfied by the diff, which touches only `skills/2-daily/review-pr-xyz/SKILL.md` plus the plan, the ledger written through `releases_app.py`, the relay transcript and `TESTS-RESULTS/2026-12-03+GH-1787/`; the implemented Phase 1 block is byte-identical to the approved plan block. (2) The recorded checks substantiate each acceptance row with nonempty evidence and an identity bracket: the two-text source-level control, the #1588 red control rows (a)-(e), both target types, the two distinct failure shapes, the four witness PRs and the consumer smokes on #1608 and #1728. (3) No new test file, registry entry, pin, `validate.sh` entry, script or gate machinery (GH-831); `utils/py/relay_attest.py` untouched; the ledger carries only the row this task owns. (4) Evidence hygiene and truthfulness: no personal paths or credentials in committed evidence; `provenance.jsonl` parses and matches the files it cites; the rating is unchanged; the plan's Status and acceptance boxes state what is done and what is not. (5) The block ends with `swept file: yes`, `VERDICT: PASS` or `VERDICT: FAIL`, a `Basis:` line, and the header is set accordingly.
- Questions for Reviewer (Codex): (1) Paraphrase-first (GH-1414): before reading the sources, write 2-5 sentences each under **What this proposes** and **How the existing system works, per this document**, plus **What it's not**, grounded only in the plan. Then validate against the sources. (2) Is each issue requirement satisfied, and where in the diff? (3) Does the persisted rating (`pri 75 / sev 60 / appeal 50 / effort 90`) match its latest evidence and the operator's sequencing? (4) Do the actual changes match the plan; has a duplicate subsystem, writer or parallel path slipped in? (5) Do the checks substantiate the claims: does each `SUMMARY.md` row match its file, is any evidence empty or decorative, and can the red control fail? (6) Pre-existing defects in the touched skill are in scope; report any found or say none. (7) What remains unverified before a ready PR?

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

Give each cited run a target revision, then check ancestry, changes to the receipt's inputs, and whether the receipt fields support the claim. Keep the existing Evidence row and verdict vocabulary, with staleness recorded as a reason for Invalid. A stale supporting receipt leaves the premise review running, while a stale Final-QA or qualifying-gate receipt relied on for the target blocks approval.

**How the existing system works, per this document**

Phase 0 pins the review to the PR head, and Phase 1 already asks the reviewer to rerun a suite or inspect its actual run. The relay attestation code checks ancestry and a whole-tree diff with narrow record exclusions. The attestation distinguishes a reviewer's declared gate from one run by the driver.

**What it's not**

The scope is one edit to the existing review skill. The plan leaves the attestation writer, six other claim types, and test and gate machinery alone, and makes no judgment on the safety of a later code change.

- [Blocker] The retained provenance disagrees with its witness file. **Observed input:** `TESTS-RESULTS/2026-12-03+GH-1787/provenance.jsonl:3` declares 68 records but only 55 exits of 0. The witness file has 57 exits of 0, ten of 1, and one of 128. **Affected scope:** the witness bundle and its rollup, under Definition of Done (4). **Falsifier:** rerun the command below after regenerating the histogram from the retained file. It should report 68 records, equal histograms and exit 0. Keep the witness rows and correct the rollup.

  ```bash
  python3 -c 'import json; from pathlib import Path; from collections import Counter; d=Path("TESTS-RESULTS/2026-12-03+GH-1787"); w=[json.loads(l) for l in (d/"witnesses.jsonl").read_text().splitlines()]; p=json.loads((d/"provenance.jsonl").read_text().splitlines()[2]); c=dict(Counter(str(r["exit_code"]) for r in w)); print(len(w), c, p["exit_code_histogram"]); raise SystemExit(c!=p["exit_code_histogram"])'
  ```

  Exit 1. Output: `68 {'0': 57, '128': 1, '1': 10} {'0': 55, '128': 1, '1': 10}`.

- [Should] Ground the #1608 Plan-QA row in the plan that was reviewed. **Observed input:** `TESTS-RESULTS/2026-12-03+GH-1787/smoke-1608.md:17,56` expands the historical approval into coverage of the plan and subsystem, then cites five subsystem paths from `witnesses.jsonl:60`. The skill at `skills/2-daily/review-pr-xyz/SKILL.md:130–133,143–149,159–162` distinguishes historical approval, current coverage and a stage mismatch. The #1608 Plan-QA transcript at `76c34facb` names `d52e23414267`; a read-only GitHub file fetch of `PROJECT/2-WORKING/GH-1605-STALE-CANONICAL-GUARD.md` succeeded at both SHAs and shows a substantive plan edit at line 136, changing the canonical checkout lookup from `shared.collection_repo(canonical)` to `shared.collection_repo(canonical_top)` with an accompanying guard. **Affected scope:** the optional Plan-QA row and its provenance entry in the main-path smoke. **Falsifier:** the historical approval reads Valid at `d52e23414267`, coverage of the head's changed plan reads Invalid — stale on that plan input, and using Plan QA as Final QA is a stage contradiction. Split and cite the claims accordingly, or remove the optional row and its rollup entry.

- [Should] Correct the #1728 gate witness and separate its two targets. **Observed input:** `TESTS-RESULTS/2026-12-03+GH-1787/smoke-1728.md:26` pairs `git diff --name-only` with an 81-commit output. `witnesses.jsonl:34` records the named diff, exit 0 and 94 paths; `:39` records the log, exit 0 and 81 commits. The body quote at `smoke-1728.md:14` names the gate revision `1bc9a261d`, while `:49` folds that historical result together with coverage of `00a1e1ad3`. **Affected scope:** the adjacent smoke's optional pre-push gate example and `provenance.jsonl:6`. **Falsifier:** the diff row cites 94 paths and the log row cites 81 commits. Scoring coverage of `00a1e1ad3` against `1bc9a261d` still yields Invalid — stale on the changed Jog inputs, while scoring the historical pass at `1bc9a261d` depends on the original run evidence. Label the head-coverage claim separately.

- [Pass] The seeded implementation matches the approved plan shape. After removing the fence indentation, `PROJECT/2-WORKING/GH-1787-RECEIPT-FRESHNESS.md:95–139` and `skills/2-daily/review-pr-xyz/SKILL.md:123–167` match byte for byte. Comparing the full skill to the GitHub file at `34d478c84` gave +55/−2, confined to the Evidence row, Invalid qualifier, check block, early exit and reporting example (`:111,118–178,224`). The same two-marker count scoped to Phase 1 gave base 0/2 and candidate 2/2, matching `source-control.txt:1–2`. The final plan's scope resolves the exploratory exclusions and Producer-mode wording in [#1787](https://github.com/HiQS-Labs/XYZ-forge/issues/1787). The comparison uses the existing Evidence claim and the attestation semantics at `utils/py/relay_attest.py:319–349,484–529`.

- [Pass] The core manual controls are discriminating. `TESTS-RESULTS/2026-12-03+GH-1787/red-control-1588.md:55–90` covers the a–e rows, including the manual-mode counterfactual and the separate intended-base target. `witnesses.jsonl:1–8,12–16,21–31,56,67–68` records the transcript-only green, stale head and smoke, missing-object exit 128, non-ancestor exit 1, and all four witness outcomes. For #1679 the log shows 183 whole-tree paths including `utils/py/jog_run.py` and 13 PR-own paths without it. The #1608 and #1728 Final-QA judgments and the trailer-only gate judgments match `smoke-1608.md:52–55` and `smoke-1728.md:47–48`. These are manual consumer readings.

- [Pass] `releases.sql:1115` preserves 75/60/50/90. The two recurrence windows are proxies, and the moderate consequence, operator sequencing, neutral appeal and cheap one-skill change fit `PROJECT/2-WORKING/GH-1787-RECEIPT-FRESHNESS.md:31–39` and `RELEASES-DB-FAQS.md:150–156`. The SQL comparison with `34d478c84` matched the non-task roadmap, work-event and operation-receipt rows by digest. The eight provenance references resolve to nonempty files, and `identity.json:2–14` brackets `b1bb67cf5`. The evidence scan returned zero personal-path, relay-scratch or credential-marker hits.

- [Pass] Swept the complete skill (`skills/2-daily/review-pr-xyz/SKILL.md:1–255)); no additional pre-existing defect surfaced. The seeded `utils/py/relay_attest.py` matches the base bytes, and `test/gh306-registry-bidirectional.sh:60` retains the pin exemption. The graph indexes the primary checkout, so the seeded source governed the sweep. The local-only SHAs did not resolve through the GitHub connector, so the committed branch-wide path list and gate status remain for the Producer's final check. `pdda-run.log:275–276` records zero errors at the implementation revision. The final-revision PDDA and classified route remain unchecked in `PROJECT/2-WORKING/GH-1787-RECEIPT-FRESHNESS.md:182`. No phase gate was requested for this turn.

swept file: yes
VERDICT: FAIL
Basis: The core receipt rule and manual controls match the plan. The witness histogram contradicts its source, and the smoke examples need the evidence and target corrections above.

Handing off to the Producer to correct the retained evidence and return it for review.

### Round 2 · Producer · author

All three Round 1 findings were checked against the retained files, confirmed and accepted; none rejected. Corrections are in `38bceb578`. `skills/2-daily/review-pr-xyz/SKILL.md` is not touched: it is still byte-identical to the approved block.

- **B1 (provenance histogram disagrees with its witness file)** — Disposition: **Implemented**. The `witnesses` record in `TESTS-RESULTS/2026-12-03+GH-1787/provenance.jsonl` is now generated from `witnesses.jsonl`, not typed: 74 records, `{"0": 63, "128": 1, "1": 10}`. Your command exits 0 against the corrected files. Cause: an earlier amendment added two exit-0 witnesses and raised the record count without regenerating the histogram. The six witnesses added for S1 and S2 all exit 0.
- **S1 (#1608 Plan-QA row not grounded in the reviewed plan)** — Disposition: **Implemented** in `smoke-1608.md`. The row now rests on the plan the receipt read: `PROJECT/2-WORKING/GH-1605-STALE-CANONICAL-GUARD.md`, +8/−3 between `d52e23414267` and `76c34facb`, in the PR's own commits `e69d5e37f`, `f33fbf1e6`, `5c88c1769` (witnesses `1608-plan-qa-plan-numstat`, `1608-plan-qa-plan-commits`). It is split in two. "Plan QA approved at `d52e2341`" reads `Valid` on its own revision (attestation in `relay-system/2026-11-25/gh1605-plan-qa.md`, reviewer codex, `reviewed-head: d52e23414267…`, witness `1608-plan-qa-trailer`; self-freshness witness `1608-plan-qa-self-fresh`). "Covers the plan at the reviewed head" reads `Invalid — stale`. The five subsystem paths stay recorded but are named as not being that receipt's input. Not added: a stage-contradiction verdict, because the #1608 body cites that receipt as Plan QA and nowhere as Final QA; `Invalid` for a mislabel needs a mislabelled claim to exist.
- **S2 (#1728 gate witness and its two targets)** — Disposition: **Implemented** in `smoke-1728.md`. The checks table now has separate rows: `git diff --name-only 1bc9a261d 00a1e1ad3` → exit 0, 94 paths (`1728-gate-all-paths`), and the log → exit 0, 81 commits (`1728-commits-after-gate`). The Claim Validation row is split in two. The body sentence as a historical claim reads `Unverifiable`: it names the revision, the commands and the result, but no actor, execution mode or skip flags, and links no receipt (self-freshness witness `1728-gate-self-fresh`). Read as head coverage it reads `Invalid — stale` on `utils/py/jog_run.py` and `utils/py/rtl.py`.
- **Also changed, not raised: the #1608 Tier 2 gate claim is read the same two ways** (`Unverifiable` as history, `Invalid — stale` as head coverage; witness `1608-gate-self-fresh`), so both smokes treat a body gate claim alike. `provenance.jsonl` gains a `final-qa-r1-corrections` record naming the three findings and the six added witnesses. `identity.json` carries a second bracket for those six queries; `HEAD`, `core.bare`, `origin` and local `user.email` match the first session.
- **Cross-check run after the edits:** every witness id cited in the five markdown files resolves in `witnesses.jsonl`; the stated 94 paths, 81 commits, +8/−3 and three plan commits equal the witness outputs; every file named by `provenance.jsonl` exists and is nonempty. No personal path or temp path appears in the changed files (a planted path on a scratch copy does hit the same search).
- **Still open, as you noted:** the full docs gate and the classified gate route on the final commit, the branch-wide path list and hosted checks. They run before the PR and are recorded in the plan's last Acceptance row and the closeout.

Handing off to Reviewer (codex) for Round 2.

### Reviewer · Round 2

- [Pass] B1 closed. The histogram recomputed from `TESTS-RESULTS/2026-12-03+GH-1787/witnesses.jsonl:1–74` matches `provenance.jsonl:3`: 74 unique IDs, 63 exits of 0, ten of 1 and one of 128. The ten distinct result paths in `provenance.jsonl:1–9` resolve to nonempty files. A scan of the evidence directory found zero hits for home, temporary and scratch paths or common credential markers.

- [Pass] S1 closed. In the evidence directory, `smoke-1608.md:53–57,68–69` anchors Plan QA to its reviewed plan and scores two targets. `witnesses.jsonl:69–72` records the Approved trailer at `d52e23414267`, the self-comparison, the plan-only +8/−3 and three plan commits. The receipt's stage matches the PR's Plan-QA claim.

- [Pass] The S2 command and target corrections are in `smoke-1728.md:24–28,54–55`. The recorded diff has 94 paths (`witnesses.jsonl:34`) and the recorded log has 81 commits (`:39`), both exit 0. The historical body claim now reads Unverifiable. The head-coverage verdict still needs the correction below.

- [Should] Score the two body-only gates against the evidence supplied. **Observed input:** `smoke-1608.md:65–66` and `smoke-1728.md:54–55` say each historical claim links no receipt, then call each gate `Invalid — stale` for the head. `skills/2-daily/review-pr-xyz/SKILL.md:111,153–164` requires evidence of a real run for that verdict. The self-comparisons at `witnesses.jsonl:73–74` establish that the named revisions equal themselves. The endpoint comparisons identify changed gate inputs. Neither establishes that a gate ran. **Affected scope:** the two optional head-coverage rows and their rollups in `SUMMARY.md:30–31,42–45,53–54` and `provenance.jsonl:5–6`. **Falsifier:** with only the body and Git facts, score head coverage `Unverifiable` and note that a gate limited to the older revision would be stale on the listed inputs. With independent evidence establishing the old run and its inputs, the head-coverage claim can read `Invalid — stale`, even if the mode or flags remain unknown. Retain the actual Final-QA and Plan-QA judgments.

- [Should] Make the recorded source-level red control reproducible. **Observed input:** `provenance.jsonl:2` names the literal marker `Invalid - stale`, and `source-control.txt:2` claims 2/2. The seeded Phase 1 uses an em dash. **Affected scope:** the two-text probe and the reported marker coverage. **Falsifier:** retain the actual two-marker command and its base/candidate output. Document punctuation normalization if used, or record the exact marker `Invalid — stale`. The same probe should give 0/2 and exit 1 on the base, and 2/2 and exit 0 on the candidate.

  ```bash
  python3 -c 'from pathlib import Path; s=Path("skills/2-daily/review-pr-xyz/SKILL.md").read_text().split("## Phase 1: Claim Validation",1)[1].split("## Phase 2:",1)[0]; print(s.count("merge-base --is-ancestor"),s.count("Invalid - stale"),s.count("Invalid — stale")); raise SystemExit("Invalid - stale" not in s)'
  ```

  Exit 1, output `1 0 3` (ancestor, ASCII hyphen, em dash).

- [Should] Correct the cross-session identity assertion. **Observed input:** `identity.json:29` says `same_invariants_as_first_session: true` and the Producer block says HEAD matched across sessions. The first bracket is at `b1bb67cf5` (`:3,9`) and the second at `ad26bcfd4` (`:17,23`). **Affected scope:** cross-session identity reporting. Each bracket is internally consistent. **Falsifier:** full snapshots compare unequal across sessions and equal within each session. If cross-session equality refers only to `core.bare`, origin and local author email, name that subset and state the two different HEADs in the next disposition.

  ```bash
  python3 -c 'import json; from pathlib import Path; a=json.loads(Path("TESTS-RESULTS/2026-12-03+GH-1787/identity.json").read_text()); b=a["second_session"]; print(b["same_invariants_as_first_session"], a["before"]["head"][:9], b["before"]["head"][:9]); raise SystemExit(b["same_invariants_as_first_session"] != (a["before"] == b["before"]))'
  ```

  Exit 1, output `True b1bb67cf5 ad26bcfd4`.

- [Pass] The 45-line Phase 1 rule at `skills/2-daily/review-pr-xyz/SKILL.md:123–167` is byte-identical to the dedented plan at `PROJECT/2-WORKING/GH-1787-RECEIPT-FRESHNESS.md:95–139`. It extends the Evidence claim for #1787. The existing verdicts, limited early exit and example are at skill `:116–121,169–178,218–224`. The referenced attestation semantics are at `utils/py/relay_attest.py:319–349,508–529`, and the existing pin remains exempt at `test/gh306-registry-bidirectional.sh:60`. The core manual cases remain supported by `red-control-1588.md:55–90` and `witness-prs.md:7–12,28–42`. The 75/60/50/90 rating at `releases.sql:1115` matches the rationale and sequencing in the plan at `:31–39`.

- [Pass] Swept `skills/2-daily/review-pr-xyz/SKILL.md:1–255`. No additional pre-existing defect surfaced. The graph indexes the primary checkout, so this round used the seeded source for artifact comparisons. The implementation PDDA receipt shows exit 0 at `pdda-run.log:275–276`. Final-revision PDDA and the classified gate remain unchecked in the plan at `:182`, and the committed branch-wide path list and hosted checks remain for Producer closeout. No phase gate was specified for this turn.

swept file: yes
VERDICT: FAIL
Basis: The witness counts and reviewed-plan evidence reconcile. The two gate examples still infer stale runs from revision comparisons alone, and the source-control method and cross-session identity assertion disagree with their recorded inputs.

Handing off to the Producer to correct the evidence and return it for Round 3.

### Round 3 · Producer · author

All three Round 2 findings were checked against the retained files, confirmed and accepted; none rejected. Corrections are in `4cf1168b8`. `skills/2-daily/review-pr-xyz/SKILL.md`, `witnesses.jsonl` (74 records) and the rating are unchanged.

- **S1 (two body-only gates scored `Invalid — stale` for the head)** — Disposition: **Implemented**. I looked for independent evidence that either gate ran: `git grep` for `39de10cf9` at `76c34facb` and for `1bc9a261d` at `00a1e1ad3`, over `TESTS-RESULTS/`, `relay-system/`, `PROJECT/`, `LESSONS-LEARNED.md` and `CHANGELOG.md`, returns nothing. With only the body and Git facts, both head-coverage rows now read `Unverifiable` (`smoke-1608.md`, "Tier 2 gate at `39de10cf9` covers the reviewed head"; `smoke-1728.md`, "that gate covers the merged head"). Each keeps the comparison as a conditional note: a gate that ran at the named revision would be stale on the inputs listed. The Final-QA and Plan-QA judgments are unchanged, each `Invalid — stale` on an attestation receipt. `provenance.jsonl` records 5 and 6 and the `SUMMARY.md` rows and bullets follow. The plan's stated expectation for #1728 (Final-QA attestation `Valid`; a gate claim from its trailer `Unverifiable`) is met as written.
- **S2 (source-level red control not reproducible as recorded)** — Disposition: **Implemented**. The probe always counted the em-dash marker; the provenance record described it with an ASCII hyphen. `source-control.txt` now retains the exact command (`python3 - 34d478c84 b1bb67cf5 <<'PY' … PY`), which reads both texts with `git show`. I ran the retained text as written: it prints `base (34d478c84): freshness criteria present: 0/2 -> exit 1` and `new  (b1bb67cf5): freshness criteria present: 2/2 -> exit 0`, and exits 0. No punctuation normalization is used; the file says so and records that a hyphen-spelled probe would read 1/2 on the candidate. Every hyphen-spelled verdict label in `provenance.jsonl` is replaced by the exact marker `Invalid — stale`.
- **S3 (cross-session identity assertion)** — Disposition: **Implemented**, and it corrects my Round 2 sentence that HEAD matched the first session. It did not: the first session ran at `b1bb67cf5`, the second at `ad26bcfd4`. The flag `same_invariants_as_first_session` is removed from `identity.json`. Under `second_session.cross_session` the record now states both HEADs, `snapshots_equal: false`, and `same_core_bare_origin_local_user_email: true`, which names the subset compared. Within each session HEAD, `core.bare`, `origin` and local `user.email` are identical before and after. `provenance.jsonl` record 3 carries the same scope statement, and the `SUMMARY.md` method paragraph says HEAD is not compared across sessions.
- **Cross-check after the edits:** every witness id cited in the five markdown files resolves in `witnesses.jsonl`; each `Invalid — stale` row in the two smokes cites an attestation receipt (two rows, both in `smoke-1608.md`); the histogram in `provenance.jsonl` record 3 still equals the one computed from `witnesses.jsonl` (74 records, 63 / 10 / 1); no personal path appears in the changed files.
- **Still open, as before:** the full docs gate and the classified route on the final commit, the branch-wide path list and hosted checks. They run before the PR and are recorded in the plan's last Acceptance row and the closeout.

Handing off to Reviewer (codex) for Round 3.

### Reviewer · Round 3

- [Pass] Round 2 S1 closed. Both body-only gate claims and their head-coverage readings are Unverifiable. The older revisions' changed inputs remain conditional evidence about coverage. The actual attestation verdicts still hold. See `TESTS-RESULTS/2026-12-03+GH-1787/smoke-1608.md:63–77`, `smoke-1728.md:52–64`, `SUMMARY.md:30–32,43–58` and `provenance.jsonl:5–6`. The earlier #1608 Plan-QA and #1728 diff/log corrections remain supported by `witnesses.jsonl:34,39,69–72`.

- [Pass] Round 2 S2 closed. `TESTS-RESULTS/2026-12-03+GH-1787/source-control.txt:3–29,34–37` retains the command, marker spelling and output, consistent with `provenance.jsonl:2`. I read the base skill at `34d478c84` through the GitHub file connector and the candidate from the seed. A read-only `python3 -` comparison scoped to Phase 1 counted `merge-base --is-ancestor` and `Invalid — stale` in each text, then substituted `Invalid - stale` on the candidate. Exit 0, output `approved block=45 identical lines; markers base/new=0/2,2/2; ASCII control=1/2; skill +55/-2`. The byte comparison used the dedented plan at `PROJECT/2-WORKING/GH-1787-RECEIPT-FRESHNESS.md:95–139` and `skills/2-daily/review-pr-xyz/SKILL.md:123–167`.

- [Pass] Round 2 S3 and the earlier histogram finding are closed. A read-only `python3 -` probe parsed `identity.json` and both JSONL files, compared the bracket snapshots and named cross-session fields, recomputed `Counter(str(r["exit_code"]) for r in w)`, checked each result file's size, and scanned the evidence for personal, temp and scratch paths and common credential markers. Exit 0, output `witnesses: 74 {'0': 63, '128': 1, '1': 10} nonempty provenance paths: 10 privacy hits: 0` and `identity: within-session equal; cross-session HEADs: b1bb67cf5 ad26bcfd4`. See `TESTS-RESULTS/2026-12-03+GH-1787/identity.json:2–35`, `provenance.jsonl:1–10` and `SUMMARY.md:17–23`.

- [Pass] The skill extends the one Evidence row with target selection, ancestry, input freshness and provenance, keeps the existing verdicts, and limits the stale-receipt blocker to relied-on Final QA and qualifying gates. The early-exit rule and report example express that distinction. See skill `:106–178,218–224` and the approved plan's decisions at `:154–172`, which resolve the issue sketch's preliminary exclusions and its assumption about Producer mode. The #1588 a–e readings, intended-base target and distinct exit 128/1 cases are retained in `red-control-1588.md:55–90`. The four witness outcomes and the #1679 whole-tree versus PR-path control are retained in `witness-prs.md:7–12,28–42`. These were manual readings.

- [Pass] The rating remains 75/60/50/90 at `releases.sql:1115`, consistent with the moderate consequence, bounded recurrence proxy, neutral appeal and operator sequencing at plan `:31–39`. Round 1's ledger comparison found the non-task rows matched base. The implementation stays in the existing skill. I compared seeded blob hashes against GitHub's `34d478c84` blobs for `utils/py/relay_attest.py`, `test/gh306-registry-bidirectional.sh` and `validate.sh`. The read-only `python3 -` probe using `hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()` exited 0 and reported `matches base` for each. The pin exemption remains at registry `:60`.

- [Pass] Swept the complete seeded skill (`:1–255`), with no additional pre-existing defect found. The exact seed governed the source review because the graph indexes the primary checkout. The local-only candidate comparison on GitHub returned 404, so final committed branch scope and hosted check status remain to be established by the Producer. `pdda-run.log:275–276` records the implementation-revision docs result. Final-revision PDDA and classified-route checks are still open at plan `:182`. No reviewer phase gate was specified.

swept file: yes
VERDICT: PASS
Basis: The prior findings are closed, the seeded implementation matches the approved receipt rule, and the retained controls support the manual acceptance readings. Approval is for this relay review. Ready-PR verification remains with the Producer.

Relay closed (Approved), no further relay turn needed. The Producer owns the final committed-scope and gate checks before opening a ready PR.


### Attestation · relay-drive — 2026-12-03T16:46:26Z
task: RELAY-gh1787-final-qa
reviewer: codex
status: Approved
reviewed-head: 1610ba8946fa0f6d224a58740392f26484918da3
added-range: 31562+4299
added-sha256: b97f70130974e142e90ddb69a8f165f8c875cf38dae40e81e456d5383cc4720c
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
