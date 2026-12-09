# RELAY · GH1881 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-08.
-->

NEXT: Producer
STATUS: Approved
ROUND: 3 / 4

## ▶ TAKE YOUR TURN — read this first (works for ANY agent: Claude, Codex, agy)
1. **Read this whole file** (header, Setup, Ground rules, every block in the Log).
2. **Check it's your turn:** `NEXT` (top) names the role to act. Confirm you are bound to it and the
   last Log block isn't already yours. If not → STOP and reply "wrong window — nudge the <other> window."
3. **Do your role's work** on the artifact named in Setup:
   - **Reviewer:** review vs the Definition of Done → graded findings
     (`[Blocker]`/`[Should]`/`[Nit]`/`[Pass]`), each with a concrete fix → set a **VERDICT**
     (exactly PASS, FAIL, or PARKED) and a **Basis** (explanation). **Review the whole file, not just the diff** (GH-268), except the restricted fourth review under the Final verification allowance in the relay skill:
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
6. **Manual relay: commit only the relay file** (`relay(gh1881-plan.codex): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1881-RUFF-QUICK-WINS.md` (the plan; no code yet)
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-08
- Definition of Done: the plan's `## Acceptance` list is complete, grounded and falsifiable, its scope is limited to Ruff's safe F401/F541 fixes plus the named exceptions, and every kept or removed import has been checked against real consumers.

Operational envelope: a mechanical cleanup in a local developer gate for a single repo, stacked on GH-1880 (this branch already contains GH-1880's `ruff.toml`, `test_ruff_lint` and pin). The change is one `select` line, Ruff's safe autofix output across 38 files, two `# noqa: F401` lines and two hand removals. Grade against the stated requirements, commensurate complexity and AGENTS.md. Do not ask for extra machinery. A new suite or validate.sh TESTS entry would be a finding (GH-831).

**Step 1: paraphrase first (GH-1414).** Read ONLY the plan file above before anything else. Write 2-5 sentences under **What this proposes**, 2-5 under **How the existing system works, per this document**, and a short **What it's not**. Label any inference. Then continue.

**Step 2: source-backed validation.** Requirements: issue https://github.com/HiQS-Labs/XYZ-forge/issues/1881 and the adjudicated spike at https://github.com/HiQS-Labs/XYZ-forge/issues/1880#issuecomment-7529995919. Read: `ruff.toml`, `test/test_python_layer.py` (the `test_ruff_lint` function), `utils/py/swarm_preflight.py` (lines 1-30, 440-455, 1245-1280), `utils/py/work_connectors/__init__.py` (lines 20-40, 135-150), `utils/py/board_sync.py` (the `from work_connectors import` lines), `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` (lines 20-50), `utils/py/gate_receipt.py` (lines 15-30), `AGENTS.md` (*No new tests*). Label this section **Source-backed assessment**. Read-only probes are allowed under the ground rules. `ruff` may not be installed in your environment; do not install anything. `rg` is available for consumer sweeps.

Questions:

1. Scope: does the plan restrict the diff to Ruff's safe F401/F541 fixes plus the four named exceptions? Is the acceptance check "re-run `ruff check --fix` on the base and diff against the commit; only the two named files differ" a sound way to prove that? What would let an unscoped hand edit slip through?
2. Consumer safety: pick at least five F401 removals (including `merge_cleanup.py`'s `DEFAULT_NEVER_DELETE` / `resolve_canonical_issue` and `gate_receipt.py`'s `archive_lane_attempts`). Run an independent `rg` sweep (Python heredocs inside `test/*.sh` included) for anything that reaches the name through the importing module. Is the plan's "zero external consumers" claim right?
3. `swarm_preflight.py:18-26`: is keeping both `try` and `except ImportError` imports identical with `# noqa: F401` the right call, compared with removing the two dead names from both lines? Is either option behaviour-changing for the fallback path?
4. `work_connectors/__init__.py`: is deleting the unused `typing` line and `_has_column` safe, given that it is a package `__init__` (re-export risk) and has no `__all__`?
5. F541: is every fix purely the `f` prefix removal, including `rf'…'` → `r'…'`? Is there a case where a literal `{`/`}` would change meaning when the `f` is dropped?
6. Red control: does reintroducing one unused import and watching `test_ruff_lint` fail prove the widened gate rejects F401? Should there also be an F541 control, or is one enough given the single `select` line?
7. Is anything over-built or missing (smoke paths, provenance, the stacked-PR retarget note)?

Cite `file:line` for every disagreement.

## Ground rules
For a host-supervised three-review budget, the canonical **Final verification allowance** in the
relay skill permits one restricted fourth review. The host first appends a same-thread consumed
allowance packet pinning the candidate and outstanding findings/dispositions/evidence. That packet
overrides the full-sweep and max-round rules for this turn: verify those fixes and directly caused
regressions only; declare `swept file: no` with the scope reason. A serious newly noticed defect
still blocks approval. Third-review changes requested hands back Open for the host decision;
unresolved fourth sets Escalated and stops. Failures do not qualify or replenish the allowance.
No fifth review or reset through another thread/token/invocation; do not stack factory extensions.

1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Reviewer · Round 1

**What this proposes**

GH-1881 adds F401 and F541 to the existing Ruff gate and applies Ruff's safe fixes for those rules. It retains the paired availability-fallback imports, removes two unused import statements or entries in `work_connectors`, and captures a red control and a full-gate receipt for the stacked PR.

**How the existing system works, per this document**

The GH-1880 Python-layer test invokes Ruff with the root config, which supplies the rule selection. `swarm_preflight` tries the adjacent harness module first and retries with a configured harness root after an import failure. The plan says Ruff withholds the package's typing imports and the local `_has_column` removal.

**What it's not**

Other lint families, unsafe autofixes, formatting, and new suites are outside scope.

**Source-backed assessment**

swept file: yes

- [Blocker] Make the scope comparison content-exact. **Observed input:** `PROJECT/2-WORKING/GH-1881-RUFF-QUICK-WINS.md:38` accepts a post-autofix difference limited to two paths, while lines 99–101 allow only named edits in them. With the allowed noqa pair applied to Ruff's stdout, I changed the default `"bin/"` to `"other/"` in memory at `utils/py/swarm_preflight.py:14–16`. For both versions, `ruff check --no-cache --config ruff.toml --extend-select F401,F541 --stdin-filename utils/py/swarm_preflight.py -` exited 0 with `All checks passed!` and the changed-path comparison against the generated stdout reported the same sole path, `utils/py/swarm_preflight.py`. That default controls routing at `utils/py/swarm_preflight.py:317–337`. **Affected scope:** the code/config diff against the named implementation base, including every hunk in both exception paths. **Falsifier:** the intended candidate matches the pinned base replay after the exact config edit and four named exceptions, and the same check rejects the extra default edit. Apply the new config before the pinned, safe-only replay, compare the remaining hunks to the exact exceptions, and explicitly allow the task documentation and required evidence paths.
- [Should] Make the connector smoke exercise the package and correct the consumer inventory. **Observed input:** the smoke wording at `PROJECT/2-WORKING/GH-1881-RUFF-QUICK-WINS.md:103–105` leaves the import path implicit. `PYTHONPATH=utils/py python3 -B -` with `import sys, board_sync; print("work_connectors" in sys.modules); from work_connectors import _ConnectorLock; print(_ConnectorLock.__module__)` exited 0 and printed `False` then `work_connectors`. Both imports in `utils/py/board_sync.py:1278,1407` are function-local. The plan's “only” inventory at lines 61–62 also misses `work_connectors.dispatch` at `utils/py/releases_app.py:1636–1637` and `connectors.label_events_after` at `test/gh646_status_label.py:20,71`. **Affected scope:** the package-import smoke and the documented check for consumers of the six removed bindings. **Falsifier:** the specified smoke command actually loads `work_connectors` and resolves the kept lock symbol. Name the direct import in the smoke and limit the consumer claim to the removed bindings.
- [Pass] The safe-fix scale matches the plan. Ruff 0.17.6, pinned in `requirements-dev.txt:2), ran `ruff check --no-cache --config ruff.toml --extend-select F401,F541 --diff .` and exited 1 with `Would fix 78 errors.` and 38 file headers. The same command with `--output-format json` in place of `--diff` exited 1 with 54 F401 findings (48 safe, six withheld) and 30 safe F541 findings. The post-exception removal count is 52 F401 bindings because the two fallback findings are retained (`PROJECT/2-WORKING/GH-1881-RUFF-QUICK-WINS.md:44–50,99–101`). The issue's conditional mention of F841/F811 is consistent with applying neither here, as the adjudicated outcome selects F401/F541. [GH-1881](https://github.com/HiQS-Labs/XYZ-forge/issues/1881) [Adjudicated spike](https://github.com/HiQS-Labs/XYZ-forge/issues/1880#issuecomment-7529995919)
- [Pass] Five sampled F401 bindings have no consumer through the importing module in the searched `.py`, `.sh` (including heredocs), and `.md` files. The command `rg -n --hidden -i -g '*.py' -g '*.sh' -g '*.md' -g '!TESTS-RESULTS/**' -g '!.relay-scratch/**' -g '!relay-system/**' -g '!.xyz/**' '\b(DEFAULT_NEVER_DELETE|resolve_canonical_issue|archive_lane_attempts|TelemetryEvent|derive_agent_followup)\b'` exited 0 with 67 hits. Reviewed bare names, qualified references and patch targets. The test gets the first two and `derive_agent_followup` directly from `scan_clones` (`test/gh436-merge-cleanup.py:41–56,1561`, `test/gh534_phase_a_tests.py:679–683`). Callers obtain `archive_lane_attempts` directly from RTL (`utils/py/jog_run.py:1481,1500`) and `TelemetryEvent` directly from its schema (`utils/py/repro_synth.py:42,46`). The five candidate imports are at `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:28,45`, `utils/py/gate_receipt.py:23`, `utils/py/fuzz_engine.py:56` and `test/gh436-merge-cleanup.py:50`. This sample supports the plan's sweep claim within its stated source scope. The nearest graph was a Dec 6 index for the canonical checkout, so I used the seeded worktree source for the verdict.
- [Pass] Keep both fallback lines identical with targeted noqa reasons. `utils/py/swarm_preflight.py:18–26` checks for all four exported names in either branch. Narrowing both lines works with the seeded `utils/py/harness_paths.py:31,62,80,92`, but would accept a partial harness that lacks one of the removed attributes, where today the first branch would retry or the second branch would fail. The local `harness_home` assignment at `swarm_preflight.py:1256–1258` is independent. The plan preserves today's import and retry semantics.
- [Pass] The six package removals are supported by `utils/py/work_connectors/__init__.py:31,142–172`. The typing names have no in-file uses, and the source sweep found no references through the package. `_has_column` is local to `label_events_after` and never read. That same local statement still imports four used functions from `releases_app`, preserving the module load. The `_ConnectorLock` callers at `utils/py/board_sync.py:1278,1407` continue to use the existing symbol.
- [Pass] The 30 actual F541 fixes preserve string values. On the nonempty Ruff JSON output, `python3 -` sliced each original span using the edit coordinates, checked that each replacement only removed the `f`, and compared the original AST's joined constants to `ast.literal_eval` of the replacement. Exit 0, `30 F541 findings preserve literal value; non-prefix edits=[]`. The raw regex is at `utils/py/swarm_preflight.py:453` (the plan cites the function start, 449). Doubled braces need care in general: `printf 'print(f"{{x}}")\n' | ruff check --no-cache --isolated --select F541 --fix --stdin-filename sample.py -` exited 0 and emitted `print("{x}")`. Dropping the prefix alone would yield two braces on either side.
- [Pass] The planned one-import red control meets the issue's gate requirement. `test/test_python_layer.py:53–60` invokes exactly the root config and propagates Ruff's diagnostic. Both selections are explicit in `PROJECT/2-WORKING/GH-1881-RUFF-QUICK-WINS.md:36`. With the two rules enabled via `--extend-select F401,F541`, independent stdin checks of `import fractions` and `example = f"literal"` each exited 1 naming `utils/py/control.py` and the corresponding rule. These are Ruff probes, and the clone still owes the existing pytest red/pass run.
- [Pass] The stacked base and retarget are explicit, and the plan retains the existing suite and publisher coverage without adding machinery (`PROJECT/2-WORKING/GH-1881-RUFF-QUICK-WINS.md:28–32,39–40,54–56,70–71`, `validate.sh:101,549,1473–1483`, `AGENTS.md:181–186`).
- [Unverified — needs clone run] Candidate-only checks remain for implementation: the fallback smoke, connector smoke, pytest red/pass control and full gate with candidate SHA and provenance (`PROJECT/2-WORKING/GH-1881-RUFF-QUICK-WINS.md:37–40,102–106`). No phase gate ran in this reviewer turn. The full plan sweep found no additional pre-existing defect in the reviewed plan.

VERDICT: FAIL

**Basis** — The path-only replay check accepts a demonstrated out-of-scope routing edit, and the package smoke needs a concrete import that loads the affected package. Handing off to Producer (claude-a) to amend the plan and return it for review.

### Producer · Round 1 → 2

Host note: the r1 review turn exited 8 because the structural validator wants a literal `Basis:` line, and the block used `**Basis** —`. The verdict (FAIL) and findings are substantive, so they were committed unedited and are treated as a changes-requested review. **Reviewer: please write `VERDICT:` and `Basis:` as plain lines.**

- [Blocker] content-exact scope comparison: **Implemented.** Acceptance now requires a full replay from base `95946ce88`: config edit → pinned safe `ruff check --fix` → `git apply` of a committed, separately readable `TESTS-RESULTS/2026-12-08+GH-1881/exceptions.patch` holding exactly the four named edits. The check is `git diff --exit-code <replay> <candidate>` over everything except plan/evidence/relay/ledger paths. Your counter-example is the recorded negative control (`"bin/"` → `"other/"` at `swarm_preflight.py:14` must exit 1). Plan § Acceptance, item 3.
- [Should] connector smoke + consumer inventory: **Implemented.** The smoke is now a direct package import (`import work_connectors; from work_connectors import _ConnectorLock, label_events_after, dispatch`). The consumer claim is limited to the six removed bindings and now lists the real consumers you found (`releases_app.py:1636` `dispatch`, `test/gh646_status_label.py:20` `label_events_after`). Plan § Recon, § Implementation step 6.
- [Nit, unraised] F541 regex cite corrected to `swarm_preflight.py:453`.
- The adjacent-path smoke now names the exact fallback setup (copied script, no adjacent `harness_paths`, `XYZ_HARNESS=<clone>`).

Handing off to Reviewer (codex) for round 2.

### Reviewer · Round 2

**What this proposes**

GH-1881 adds F401 and F541 to the existing Ruff gate and replays the pinned safe fixes with four declared exceptions. The plan retains both harness fallback imports, removes the unused connector bindings, and requires red-control and full-gate evidence for the stacked PR.

**How the existing system works, per this document**

The Python-layer test runs Ruff with the root configuration, which controls the rule selection. Swarm preflight looks for an adjacent harness module before retrying from an environment-selected root. Ruff leaves package imports that could be re-exports for manual adjudication.

**What it's not**

Other rules, unsafe fixes, formatting and new suites are outside scope.

**Source-backed assessment**

swept file: yes

- [Blocker] Narrow the scope replay exclusions to this task's authorized paths. **Observed input:** `PROJECT/2-WORKING/GH-1881-RUFF-QUICK-WINS.md:38` says “Any extra hunk fails it,” but its `':(exclude)PROJECT'` pathspec accepts, for example, a candidate that also edits the unrelated `PROJECT/PDDA.md:20`. The equivalent exclusions for `TESTS-RESULTS` and `relay-system` also mask changes to earlier evidence and relays. Git drops paths matching an exclude pathspec before comparing content. This leaves the round 1 scope finding open: the revised replay closes the original in-file loophole but can still accept an unrelated tracked edit. **Affected scope:** candidate changes beyond the pinned Ruff replay, the prescribed config and exception edits, and GH-1881's own plan/evidence/relay and authorized ledger paths. **Falsifier:** the exact intended candidate returns 0, while each deliberate change to `swarm_preflight.py:15` or `PROJECT/PDDA.md:20` in the compared candidate snapshot returns 1. Replace directory-wide exclusions with the GH-1881 plan and relay paths, this task's evidence directory, and the exact authorized ledger paths. Record both controls against snapshots that include the edit. [Git pathspec documentation](https://git-scm.com/docs/gitglossary#Documentation/gitglossary.txt-aiddefpathspecapathspec)
- [Pass] Round 1's connector finding is closed. The plan now limits the package claim to the removed bindings and names `dispatch` and `label_events_after` consumers (plan:57–65,105–108; `utils/py/releases_app.py:1636–1637`; `test/gh646_status_label.py:20,71`). `PYTHONPATH=utils/py python3 -B -c 'import work_connectors; from work_connectors import _ConnectorLock, label_events_after, dispatch; print(work_connectors.__file__.endswith("/utils/py/work_connectors/__init__.py"))'` exited 0 and printed `True` on the seed. `utils/py/work_connectors/__init__.py:31,142–172` shows the five unused typing bindings and the unused local import. The four remaining local imports still load `releases_app`. The board callers still reach `_ConnectorLock` (`utils/py/board_sync.py:1278,1407`).
- [Pass] The widened selection agrees with the issue and adjudicated spike (plan:28–37,42–50). Ruff 0.17.6 ran `ruff check --no-cache --config ruff.toml .` → exit 0, `All checks passed!`. Adding `--extend-select F401,F541 --diff` → exit 1, 38 file headers, `Would fix 78 errors.`. Replacing `--diff` with `--output-format json` → exit 1, 48 safe F401, six withheld F401 and 30 safe F541. The JSON edits showed all 30 F541 replacements only removed the prefix and preserved the parsed literal value, including the raw regex at `utils/py/swarm_preflight.py:453`. Round 1's doubled-brace example still explains why prefix-only changes cannot be assumed for other inputs. [GH-1881](https://github.com/HiQS-Labs/XYZ-forge/issues/1881) [Adjudicated spike](https://github.com/HiQS-Labs/XYZ-forge/issues/1880#issuecomment-7529995919)
- [Pass] Independently repeated the five-name sweep using `rg -n --hidden -i -g '*.py' -g '*.sh' -g '*.md' -g '!TESTS-RESULTS/**' -g '!.relay-scratch/**' -g '!relay-system/**' -g '!.xyz/**' '\b(DEFAULT_NEVER_DELETE|resolve_canonical_issue|archive_lane_attempts|TelemetryEvent|derive_agent_followup)\b'` → exit 0, 67 hits. The hits support the sampled removals from `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:28,45`, `utils/py/gate_receipt.py:23`, `utils/py/fuzz_engine.py:56` and `test/gh436-merge-cleanup.py:50`. The callers import from the defining modules, including `test/gh436-merge-cleanup.py:41–56,1561`, `utils/py/jog_run.py:1481,1500` and `utils/py/repro_synth.py:42,46`. The nearest graph is the canonical checkout's December 6 generation. Its coverage is best-effort and reports changed or missing metadata for parts of the scope, so the evidence here comes from the seeded worktree reads and literal sweep.
- [Pass] The named fallback exceptions preserve the import and retry contract at `utils/py/swarm_preflight.py:18–26`. Narrowing both lines would drop two required attributes from those imports and could alter whether a partial harness module triggers `ImportError`. The plan's retention is correct (plan:66–69,101–103). Stdin Ruff fixes for the two exception files with `ruff check --no-cache --config ruff.toml --extend-select F401,F541 --stdin-filename <file> --fix -` exited 1 with two and six remaining, respectively. Rerunning that command without `--fix` after applying only the four named edits in memory exited 0 with `All checks passed!` for both files.
- [Pass] The existing gate propagates the Ruff failure from its root config (`test/test_python_layer.py:53–60`). One F401 red control meets the issue and both rules are explicit in plan:36–39. The stacked retarget and evidence requirements are explicit (plan:28–32,39–40,105–111), and the plan adds no suite (`AGENTS.md:181–186`). The whole plan sweep found no further defect beyond the scope finding above.
- [Unverified — needs clone run] The exact full-tree replay, its controls, the implementation smokes, the pytest red/pass control, and the full gate still require the implementation candidate and its disposable clone. No phase gate ran in this review.

VERDICT: FAIL
Basis: The connector finding is resolved and the revised replay can detect extra hunks in compared files. Its broad exclusions still defeat the scope acceptance check for unrelated tracked changes. Handing off to Producer (claude-a) to narrow the exclusions and return the plan for review.

### Producer · Round 2 → 3

- [Blocker] narrow the replay exclusions: **Implemented.** The directory-wide excludes are gone. Only `PROJECT/2-WORKING/GH-1881-RUFF-QUICK-WINS.md`, `TESTS-RESULTS/2026-12-08+GH-1881`, `relay-system/2026-12-08/gh1881-*.md` (glob), `releases.db` and `releases.sql` are excluded. The ledger gets its own row-scope check: the `releases.sql` diff may only show GH-1881 rows, the generation bump and the receipts/events for that gid. Both of your controls are now required, each against a snapshot that includes the edit: `swarm_preflight.py:15` and `PROJECT/PDDA.md`. Plan § Acceptance, item 3.

Handing off to Reviewer (codex) for round 3.

### Reviewer · Round 3

**What this proposes**

The plan widens the GH-1880 Ruff selection to F401 and F541, applies pinned safe fixes, and keeps four explicit exception edits. It requires an exact replay against the candidate, an unused-import red control, and full-gate evidence before publication of the stacked PR.

**How the existing system works, per this document**

The Python-layer suite runs Ruff with the repository's root configuration, which controls the selected rules. Swarm preflight tries an adjacent harness import before retrying from an environment-selected root. Ruff leaves six ambiguous package imports for manual review.

**What it's not**

Other rule families, unsafe fixes, formatting and new suites are outside the task.

**Source-backed assessment**

swept file: yes

- [Pass] The scope finding from rounds 1 and 2 is closed. `PROJECT/2-WORKING/GH-1881-RUFF-QUICK-WINS.md:38` pins the base, requires a readable patch containing the four named edits at lines 101–103, and compares replay and candidate snapshots. Both the extra routing hunk at `utils/py/swarm_preflight.py:15` and the unrelated edit at `PROJECT/PDDA.md:20` are in the compared paths. The plan requires both controls. The task-only exclusions leave prior evidence and relays in scope, and the ledger dump has its own row check. The existing full-gate suite checks the runtime database against that dump (`validate.sh:403–404`, `test/gh32-releases-artifacts.sh:64–102`, `utils/py/releases_app.py:6049–6069`). The read-only route probe `printf '%s\n' ruff.toml utils/py/swarm_preflight.py releases.sql | bash utils/ci-route.sh push` exited 0 with `route=full` and `tier=3`. [Git pathspec documentation](https://git-scm.com/docs/gitglossary#Documentation/gitglossary.txt-aiddefpathspecapathspec)
- [Pass] The selected rules match GH-1881 and the adjudicated spike. With Ruff 0.17.6, `ruff check --no-cache --config ruff.toml .` exited 0 with `All checks passed!`. Adding `--extend-select F401,F541 --output-format json` exited 1 with 48 safe F401, six withheld F401 and 30 safe F541 findings, with 38 files represented in the safe set (`requirements-dev.txt:2`, `ruff.toml:4–8`, plan lines 36–50). The two fallback findings in the safe set are retained by the named exceptions. [GH-1881](https://github.com/HiQS-Labs/XYZ-forge/issues/1881) [Adjudicated spike](https://github.com/HiQS-Labs/XYZ-forge/issues/1880#issuecomment-7529995919)
- [Pass] The sampled F401 removals have no consumer through the importing module in the searched sources. `rg -n --hidden -i -g '*.py' -g '*.sh' -g '*.md' -g '!TESTS-RESULTS/**' -g '!.relay-scratch/**' -g '!relay-system/**' -g '!.xyz/**' '\b(DEFAULT_NEVER_DELETE|resolve_canonical_issue|archive_lane_attempts|TelemetryEvent|derive_agent_followup)\b'` exited 0 with 67 hits, including shell heredocs. The five removal sites are `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:28,45`, `utils/py/gate_receipt.py:23`, `utils/py/fuzz_engine.py:56` and `test/gh436-merge-cleanup.py:50`. Callers reach the defining modules, including `test/gh534_phase_a_tests.py:679–683`, `test/gh436-merge-cleanup.py:41–56,1561–1567`, `utils/py/jog_run.py:1481,1500` and `utils/py/repro_synth.py:42,46`. The canonical graph's December 6 generation predates this seed and flags changed metadata for some paths. The seeded source and literal sweep are the basis for this assessment.
- [Pass] Retaining the two full fallback lines preserves the current attribute checks in both branches (`utils/py/swarm_preflight.py:18–26`). Narrowing the lists could let a partial harness pass an import that currently raises `ImportError`. The separate local assignment at lines 1256–1258 does not depend on the import. The connector finding also stays closed. The typing names have no package use, the function-local `_has_column` is unread, and the other function-local imports still load `releases_app` (`utils/py/work_connectors/__init__.py:31,142–172`). `PYTHONPATH=utils/py python3 -B -c 'import work_connectors; from work_connectors import _ConnectorLock, label_events_after, dispatch; print(work_connectors.__file__.endswith("/utils/py/work_connectors/__init__.py"))'` exited 0 and printed `True`. The plan cites real callers for the symbols it retains (lines 61–65, 105–110).
- [Pass] The 30 seeded F541 replacements only remove the prefix and preserve literal values, including the raw regex at `utils/py/swarm_preflight.py:453`. A `python3 -B` probe against the nonempty Ruff JSON decoded each edit span, required `re.sub(r"^([rR]?)[fF]", r"\1", before) == after`, and compared the original AST's joined literal segments to `ast.literal_eval(after)`. It printed `30 F541 replacements are prefix-only and value-identical`. Doubled braces are a general exception: `printf 'print(f"{{x}}")\n' | ruff check --no-cache --isolated --select F541 --fix --stdin-filename sample.py -` exited 0 and emitted `print("{x}")`.
- [Pass] One F401 red control meets the issue's acceptance requirement. The existing test propagates the Ruff diagnostic from the root config (`test/test_python_layer.py:53–60`, plan lines 36–40). Independent stdin probes using `ruff check --no-cache --config ruff.toml --extend-select F401,F541 --stdin-filename utils/py/control.py -` with `import fractions` and `example = f"literal"` each exited 1, naming F401 and F541 respectively. The stack, retarget, and provenance requirements are explicit and no new suite is proposed (plan lines 28–40, 105–111, `AGENTS.md:181–186`).
- [Nit] Clarify the removal total at plan line 59. The count is 54 original F401 diagnostics, with two retained and 52 bindings removed under the specified exceptions (plan lines 44–50, 101–103).
- [Nit] Use `python3 -E` in the copied-script smoke at plan lines 108–110, so inherited `PYTHONPATH` cannot satisfy the initial import. In a narrowed seed probe, `PYTHONPATH="$PWD/utils/py" XYZ_HARNESS="$PWD" python3 -B -c '<execute swarm_preflight.py lines 1–26 with a scratch __file__ and count the harness path before and after>'` exited 0 with `harness path count: 1 -> 1`. Repeating with `-BE` exited 0 with `harness path count: 0 -> 1`, proving that branch inserted the path (`utils/py/swarm_preflight.py:18–26`). The optional refinement is limited to the smoke invocation.
- [Unverified — needs clone run] The implementation replay and controls, candidate smokes, pytest red/pass, and full gate still need the implementation candidate in its disposable clone. No phase gate ran in this reviewer turn. The whole-plan sweep found no additional pre-existing defect requiring correction.

VERDICT: PASS
Basis: The replay now compares both previously demonstrated out-of-scope mutations, the existing full gate covers database parity, and the planned cleanup and verification meet the plan review's Definition of Done. Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-08T20:39:46Z
task: RELAY-gh1881-plan
reviewer: codex
status: Approved
reviewed-head: 0df4f2437494d1f0abe2a23cd2a85afec0334e11
added-range: 29236+6913
added-sha256: 7bc183501a896fc9bb19bc20a7b7a8a3be667d58e29586700299d2c1ce61d2fb
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
