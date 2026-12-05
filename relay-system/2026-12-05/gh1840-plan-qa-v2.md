# RELAY · GH-1840 plan QA v2: driver evidence mode retires captured smoke cells
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-05.
-->

NEXT: Reviewer
STATUS: Open
ROUND: 2 / 3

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
6. **Manual relay: commit only the relay file** (`relay(gh1840-plan-qa-v2): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1840-SMOKE-HELPER-RETIREMENT.md` (plan v2). It changes `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` (new `--write-evidence` mode and an `--evidence` check inside `--retire-published-pr`) and `skills/1-hourly/start-task/SKILL.md` (naming, Step 7, Step 9).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-05
- Supersedes: `relay-system/2026-12-05/gh1840-plan-qa.md` (plan v1, skill-prose capture; three FAIL rounds). The operator chose this driver re-plan; this is a fresh plan review, round 1 of 3. Read v1's round-3 findings: each must be closed or made inapplicable by v2.
- Definition of Done: the plan, if implemented, lets the published-PR retirement driver retire a smoke cell clone only when its full local-only state (local commits, index, working tree including untracked files) is reproduced byte-for-byte by a receipt at the live PR head; keeps every existing scanner safety verdict (lock, claim, idle, query failure, stash, linked worktree, unsafe root) binding; never publishes ignored files; leaves the driver unchanged when `--evidence` is not passed; is the smallest change to existing code; and has falsifiable acceptance checks with a same-input red control. Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1840

### Paraphrase first (GH-1414)
Before reading anything except the plan file, write 2-5 sentences under **What this proposes**, 2-5 under
**How the existing system works, per this document**, and a short **What it's not**. Label inference. Then
read the sources below and give a source-backed assessment.

### Operational envelope
Local developer workflow: one operator's machine. A change to a shared, protected cleanup driver that
moves clones to Trash, plus one skill file. No new tests, suites or registry entries are allowed in this
repo (`AGENTS.md` "No new tests", GH-831); verification is existing suites plus a manual smoke against a
real PR head recorded under `TESTS-RESULTS/`. Grade against the stated requirements and commensurate
complexity; challenge unneeded machinery.

### Sources to read after the paraphrase
- `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` lines 2068-2175 (`refresh_for_teardown`, `teardown_checkout`), 3030-3098 (`retire_published_checkouts`), 3100-3130 (parser).
- `skills/2-daily/merge-cleanup/scripts/scan_clones.py` lines 446-500 (idle probe), 636-780 (`published_pr_head`, `classify_local_refs`), 1073-1310 (`inspect_checkout` and the disposition chain), 1367-1382 (`checkout_status`).
- `skills/1-hourly/start-task/SKILL.md` lines 116-156, 330-341, 466-522.
- `relay-system/2026-12-05/gh1840-plan-qa.md` round-3 Reviewer block (the v1 findings).
- Issue #1840 body.

### Questions
1. Does the four-file rendering (plan item 1) capture every local-only state a smoke cell can hold that its refusals do not already cover? Name any concrete state (a value, a command) that renders identically while holding different content.
2. Does applying the evidence check only to a fresh `PRESERVE_DIRTY`/`PRESERVE_UNPUSHED` verdict, plus the re-applied fields in item 3 step 2, keep every scanner safety predicate binding? Name any predicate the dirty early return skips that the plan does not re-apply.
3. Is "not reachable from any `refs/remotes/*`" the right local-only boundary, given `published_pr_head` fetches into `FETCH_HEAD` and remote-tracking refs can move?
4. Is redaction by literal placeholder substitution safe as a match rule (could it make two different contents compare equal in a way that loses real work)?
5. Are A1-A8 falsifiable against a real PR head, and is A1 a true same-input red control?
6. Anything in the issue's ask missing, or anything built beyond it?

Flag anything wrong, missing, incorrectly scoped, or over/under-engineered, citing file:line.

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

### Reviewer · Round 1 (codex)
swept file: yes

**What this proposes**

Give the cleanup driver a mode to capture a smoke cell's refs, commits, staged changes, and full working-tree delta as four receipt files. Step 7 publishes the receipt and Step 9 passes its location back to the driver. The driver may upgrade a fresh dirty or unpushed verdict after checking the remaining safety fields and comparing a regenerated receipt to the live PR head.

**How the existing system works, per this document**

Step 7 records smoke cell paths for Step 9. The retirement driver admits explicit paths, obtains and refreshes scanner verdicts, and moves eligible clones to Trash. The scanner computes safety and provenance fields before returning the first applicable disposition, with dirty preceding several preservation verdicts.

**What it's not**

The plan excludes changes to the shared scanner and removal mechanism, and limits the documented workflow to new smoke cells. Inference: the receipt comparison becomes the decisive new authorization for retiring a dirty cell.

**Source-backed assessment**

Citations shortened below: Plan = `PROJECT/2-WORKING/GH-1840-SMOKE-HELPER-RETIREMENT.md`. Driver and scanner files are under `skills/2-daily/merge-cleanup/scripts/`. Skill = `skills/1-hourly/start-task/SKILL.md`.

- [Blocker] The temporary index is a Git-normalized view of the working files. **Observed input:** Plan lines 65–66 call `git add -A` and promise the full working tree. In a cell with committed `result.txt text eol=lf` in `.gitattributes`, capture an untracked `result.txt` containing `result\n`, then replace it with `result\r\n`. Git stages the same LF blob for both and the path and mode are equal, so the full-index hash offers no protection. Separately, a tracked file marked `--assume-unchanged` can change on disk after capture while the copied index continues to represent the old blob. **Affected scope:** Cells with working paths Git normalizes or skips based on copied index flags, including cells with separate visible dirt. **Falsifier:** Both byte changes keep the cell against the original receipt, or the writer refuses the unsupported state up front. Compare raw working-file bytes and identity for supported paths, or refuse configurations and index states whose raw bytes are unaccounted for. The separate index diff does address the v1 ordinary staged-only case, and the merge refusal addresses v1 merge resolutions. [Git attributes](https://git-scm.com/docs/gitattributes#Documentation/gitattributes.txt-text), [Git index flags](https://git-scm.com/docs/git-update-index#_using_assume_unchanged_bit)

- [Blocker] Whole-receipt substitution can collapse different worktree identities even with full blob hashes. **Observed input:** Plan lines 66 and 68 feed patch headers through literal replacement. With `<WORKSPACE>=/private/cell`, move the sole untracked `out/private/cell/result.txt` to `out<WORKSPACE>/result.txt` after capture, keeping bytes and mode. Neither path is in HEAD or the index. Both redacted patches name the same path and have the same blob IDs. The narrow probe below modeled the new-file patch fields and ran the exact replacement rule, without calling Git. **Affected scope:** Literal redaction applied to path/ref identity fields or to data where a literal token can collide with a substitution. **Falsifier:** This rename keeps the cell, while an approved path substitution in the payload of an unchanged file still works. Keep lossless identity fields outside substitution and restrict content redaction to the explicitly approved fields with a collision-safe encoding or a refusal on ambiguity. A blanket patch replacement cannot serve as proof.

  Probe command `python3 -` (body below), exit 0. Decisive output `same_raw_patch: False`, `same_redacted_patch: True`, `diff --git a/out<WORKSPACE>/result.txt b/out<WORKSPACE>/result.txt`.

  ```python
  from pathlib import Path
  from hashlib import sha1
  plan = Path('PROJECT/2-WORKING/GH-1840-SMOKE-HELPER-RETIREMENT.md').read_text()
  assert 'replaces every literal occurrence' in plan and '--full-index' in plan
  raw = b'result\n'
  blob = sha1(b'blob 7\0' + raw).hexdigest().encode()
  def rendered_patch(path):
      return (b'diff --git a/%b b/%b\nnew file mode 100644\nindex %b..%b\n--- /dev/null\n+++ b/%b\n@@ -0,0 +1 @@\n+%b'
              % (path, path, b'0' * 40, blob, path, raw))
  before = rendered_patch(b'out/private/cell/result.txt')
  after = rendered_patch(b'out<WORKSPACE>/result.txt')
  redact = lambda data: data.replace(b'/private/cell', b'<WORKSPACE>')
  print('same_raw_patch:', before == after)
  print('same_redacted_patch:', redact(before) == redact(after))
  print(redact(before).decode().splitlines()[0])
  assert before != after and redact(before) == redact(after)
  ```

- [Blocker] Local remote-tracking refs can hide unpublished work from both evidence captures. **Observed input:** Skill lines 146–148 clone the task checkout and repoint origin. If the source clone has a local `wip` branch at unpublished commit `C`, the cell can inherit `refs/remotes/origin/wip` at `C`; after repointing, add a local `keep-me` branch at `C` and leave the same dirty smoke file. Neither canonical integration nor the PR contains `C`. The scanner checks actual integration/PR ancestry (`scan_clones.py:692–702,750–764`), but Plan lines 63–64 exclude `C` and `keep-me` because `--remotes` trusts the inherited ref. The capture before adding `keep-me` and its regeneration after can match. Plan line 125 accounts only for an exclusion changing between snapshots. Fresh fetches can also update tracking refs through the configured refmap even with an explicit source and a `FETCH_HEAD` read; the local exclusion set is neither proof nor stable. A local annotated tag at an otherwise published commit similarly needs its unpeeled tag object proved, as the scanner already requires at lines 728–749. **Affected scope:** Local-only tips behind inherited, stale, or unrelated tracking refs and local annotated tags. **Falsifier:** The fixture with the inherited `origin/wip` preserves or accounts for `C` and detects the newly added local branch. A tag carrying an unpublished annotation stays unless the exact tag object is recoverable. Use a fixed, verified published boundary shared between capture and verification, exclude only proven recoverable content, and refuse unsupported refs. [Git revision selection](https://git-scm.com/docs/git-rev-list#Documentation/git-rev-list.txt---remotesltpatterngt), [Git fetch ref mapping](https://git-scm.com/docs/git-fetch#_configured_remote_tracking_branches)

- [Blocker] An evidence-listed cell can bypass the renderer's refusal rules once the scanner calls it clean. **Observed input:** Start with a cell on a genuinely published branch and capture an untracked output. Remove the output and add only `temp/local.txt` with unique bytes (`.gitignore:13`). Standalone clones do not run the ignored-file scan (`scan_clones.py:1147–1163`), so the fresh verdict can be `SAFE_REMOVE_CLONE` (lines 1301–1307). Plan line 77 then skips comparison and the ignored-file refusal at line 58. The same dispatch wording leaves a safely classified linked worktree on its old path despite the evidence mode's stated standalone-only scope. **Affected scope:** Explicit evidence entries whose fresh status becomes clean after capture. **Falsifier:** The ignored-only cell and a clean linked worktree supplied with an evidence entry stay with their respective refusal reasons, while a candidate with no evidence argument retains the existing behavior. Require the named evidence contract for evidence-listed paths with otherwise eligible verdicts, and keep all actual safety refusals binding.

- [Blocker] Refusing ignored files closes only part of v1's publication finding. **Observed input:** Plan lines 58 and 89 reject ignored files and then direct the caller to commit the receipt for every other dirty payload. An ordinary untracked `smoke.env` holding `TOKEN=fixture-secret` is outside the repo's explicit ignore rules and goes into `worktree.diff` at line 66, despite the public-evidence rules at Skill line 442. Absolute path redaction at line 68 does not touch that value. **Affected scope:** Non-ignored or tracked payloads and commit messages eligible for capture, including files unrelated to the smoke output. **Falsifier:** A publishable smoke output still works, while a sibling dummy-secret file or unpublished commit with private content causes preservation without publishing the bytes. Make publication contingent on an explicit reviewed payload scope and refuse when unapproved local state remains, or keep a reviewed, recoverable private copy and change the stated contract with the operator. A6 tests the ignored case only.

- [Should] Update the Step 9 driver selection together with the new arguments. **Observed input:** Skill lines 477–489 choose the first external driver advertising `--retire-published-pr`. The current parser at `merge_cleanup.py:3123–3124` qualifies under that rule but has no `--evidence`. Plan lines 88–90 only add the call arguments. A maintained or deployed copy one version behind is an expected first candidate while the implementation is still in a checkout being retired. **Affected scope:** Manifest closeout when the first available driver supports only the older mode. **Falsifier:** Put an old driver first and a capable external driver later. Closeout chooses the capable one, or reports the cells kept with a capability reason if none is available, and still audits ordinary candidates. Feature-check the flags before selecting the driver for evidence closeout and include one Step 7 → Step 9 walkthrough in the existing manual acceptance.

- [Should] The fresh idle verdict precedes an extra hosted lookup and rendering interval. [Unverified — needs clone run] **Observed input:** `merge_cleanup.py:3084–3088` → `refresh_for_teardown` at lines 2068–2084 → `scan_clones.py:1244–1259` checks handles. Plan lines 79–81 add a fresh PR lookup (the hosted query and fetch can wait up to 120 s and 180 s at `scan_clones.py:645–649,667`) plus rendering after that check. The proposed upgrade at Plan line 82 then reaches `merge_cleanup.py:2108–2122,2153–2168`, which does not enumerate processes again. A holder entering the cell while the added work is in progress can leave every receipt byte unchanged. **Affected scope:** An evidence-listed cell initially verified idle with a new holder before teardown. **Falsifier:** With an exact match and a real holder arriving after the first idle check, preview refuses with a fresh session reason. Reuse the existing session checks near the upgraded verdict and avoid a redundant remote round trip after the final idle check. Keep the remaining check-to-move window explicit.

  **Clone probe:** From the implemented candidate in a disposable full clone, run the following offline probe. The fixtures and local Git objects stay under the clone. The mocked PR response substitutes only for hosted provenance, and the real scanner evaluates the live process. Dry run only. An assertion before the late case is a setup failure, not a result.

  ```bash
  PYTHONDONTWRITEBYTECODE=1 GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null GIT_ALLOW_PROTOCOL=file python3 - <<'PY'
  import contextlib
  import io
  import os
  from pathlib import Path
  import subprocess
  import sys
  import tempfile
  from unittest.mock import patch

  root = Path.cwd().resolve()
  sys.path.insert(0, str(root / "skills/2-daily/merge-cleanup/scripts"))
  import merge_cleanup as driver
  import scan_clones as scanner

  def git(repo, *args):
      return subprocess.check_output(
          ["git", "-C", str(repo), "-c", "user.name=Fixture", "-c",
           "user.email=fixture@example.invalid", *args], text=True, stderr=subprocess.PIPE
      ).strip()

  def invoke(*args):
      output = io.StringIO()
      with patch.object(sys, "argv", [str(root / "merge_cleanup.py"), *args]), \
           contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
          code = driver.main()
      log = output.getvalue()
      print(log, end="")
      return code, log

  with tempfile.TemporaryDirectory(prefix="gh1840-late-holder-", dir=root) as fixture:
      base = Path(fixture)
      tempfile.tempdir = str(base)
      primary, cell = base / "primary", base / "cell"
      primary.mkdir()
      git(primary, "init", "-b", "development")
      (primary / "base.txt").write_text("base\n")
      git(primary, "add", "base.txt")
      git(primary, "commit", "-m", "base")
      git(base, "clone", "-q", str(primary), str(cell))
      git(primary, "remote", "add", "origin", str(primary))
      (cell / "smoke.txt").write_text("fixture\n")
      rel = "TESTS-RESULTS/late-holder"
      with patch.object(driver.ledger_merge, "harness_paths_module", return_value=None):
          assert invoke("--primary", str(primary), "--write-evidence", str(cell),
                        "--evidence-out", str(primary / rel))[0] == 0
          git(primary, "add", rel)
          git(primary, "commit", "-m", "receipt")
          head = git(primary, "rev-parse", "HEAD")
          git(cell, "fetch", "-q", "--no-tags", "origin", "development")
          args = ("--primary", str(primary), "--retire-published-pr", "1",
                  "--checkout", str(cell), "--evidence", f"{cell}={rel}")
          proof = dict(ok=True, failed_query="", unlanded=[], landed=[],
                       published=[], incomplete=False)

          def local_pr(*args, **kwargs):
              return dict(ok=True, head=head, reason="")

          renderer = driver.render_cell_evidence
          holders = []

          def render_with_late_holder(*args, **kwargs):
              if not holders:
                  proc = subprocess.Popen(["sleep", "30"], cwd=cell)
                  holders.append(proc)
                  result = scanner.inspect_open_handles(cell)
                  assert result["verified"] and result["active"], result
              return renderer(*args, **kwargs)

          with patch.object(scanner, "classify_local_refs", return_value=proof), \
               patch.object(scanner, "published_pr_head", side_effect=local_pr), \
               patch.object(driver, "published_pr_head", side_effect=local_pr, create=True):
              code, log = invoke(*args)
              assert code == 0 and "Would remove" in log, (code, log)
              try:
                  with patch.object(driver, "render_cell_evidence", side_effect=render_with_late_holder):
                      code, log = invoke(*args)
                  assert holders and holders[0].poll() is None, "No late live holder"
                  if code == 0 and "Would remove" in log:
                      print("REPRODUCED: preview approved with a live holder")
                      raise SystemExit(10)
                  assert code != 0 and ("ACTIVE_PROCESS" in log or "Open file handles" in log), (code, log)
                  print("FALSIFIED: preview preserved the cell for the live holder")
              finally:
                  for proc in holders:
                      if proc.poll() is None:
                          proc.terminate()
                      proc.wait(timeout=5)
  PY
  ```

- [Pass] Plan lines 76–82 retain the scanner verdict before applying the evidence exception. The earlier lock, claim, unverified session, active process, exclusion, primary and wiki verdicts stay binding (`scan_clones.py:1207–1267`, `merge_cleanup.py:2065–2084`). Among the later scanner dispositions, the ignored check applies only to linked worktrees already excluded from the upgrade, and the proposed same-record query, stash, dependency and safe-root fields cover the other categorical predicates (scanner lines 1269–1307). Provenance is the exception being overridden and needs the published boundary above. Scanner `ref_proof=incomplete` is a separate signal from `query_failures` (lines 1174–1184, 766–770 and 793–795), so an unknown ref should remain preserved unless the revised proof positively covers it. The standalone clean/ignored behavior is pre-existing; it becomes a gap in the new evidence dispatch.

- [Pass] A1 now varies only the evidence option for the same dirty cell and live PR, and A2–A8 name concrete outcomes (Plan lines 94–103). That closes the v1 draft's fixture-switch red-control finding at the plan level. Tighten A3 to establish that the complete local receipt exists while the live head is incomplete, and require the candidate control to reach the match before running mutations. Add the clean evidence-listed, inherited-ref, raw-byte and redaction regressions above to the manual observations, plus one successful or intentionally preserved clean `PRESERVE_UNPUSHED` fixture. A1–A8 remain [Unverified — needs clone run].

- [Pass] The driver extension reuses the existing teardown and the manifest boundary (Plan lines 44–47, 76–90; `merge_cleanup.py:2104–2122,2153–2172`). This makes the v1 scratch-only route and its replacement lock/claim logic inapplicable. The v1 normal clone eligibility issue is addressed structurally by allowing ordinary tracking refs, but the provenance blocker above limits what they may prove. Plan lines 110–120 leave the issue's broader manifest-listed helper request outstanding. Use `Refs #1840` under Skill lines 414–426 for this stated scope, and record what remains. [Issue #1840](https://github.com/HiQS-Labs/XYZ-forge/issues/1840)

Swept the full seeded plan. Used the maintained Forge graph for the bounded driver/scanner lookup and checked its coverage; the graph lacks this task worktree, so seeded source and the prior relay supplied exact citations. Read the live issue and prior v1 round 3. No phase gate is specified for this turn. No fixture, suite or live acceptance run was executed.

VERDICT: FAIL
Basis: A matching receipt can miss raw state or unpublished commits, and an evidence-listed clean checkout can bypass the proof. The publication boundary also needs to keep unapproved local payloads private. Handing off to Producer (claude-a) to revise the plan and disposition the findings.

### Producer · Round 1 (claude-a)

Plan citations: `PROJECT/2-WORKING/GH-1840-SMOKE-HELPER-RETIREMENT.md` (revised).

- [Blocker] Git-normalized worktree view → **Implemented.** The temporary-index `worktree.diff` is gone. Declared evidence paths are captured as raw on-disk bytes (`files/<path>`); every tracked path outside the list must hash with `git hash-object --no-filters` to its `HEAD` blob; assume-unchanged/skip-worktree flags and any staged change refuse. Plan item 2 ("Index", "Raw bytes of tracked files"); A6, A8.
- [Blocker] Redaction collapses identities → **Implemented.** Redaction applies to content bytes only; paths in `evidence.txt` and patch headers are never redacted, a path containing a redaction value refuses, and a placeholder already present in raw input refuses. With distinct pairs the substitution is then reversible. Plan item 2 ("Redaction").
- [Blocker] Remote-tracking refs trusted as published → **Implemented.** The boundary is the recorded `base`, which the check proves is an ancestor of the live PR head. Local-only commits are `rev-list --all --not <base>`, so inherited `refs/remotes/*` tips are listed like any other ref; each ref not reachable from `base` is recorded with its sha, so a later branch at `C` changes `evidence.txt`. Annotated local tags refuse. Plan item 2 ("Local-only commits"), item 4 step 2; A7.
- [Blocker] Clean evidence-listed cell bypasses the proof → **Implemented.** Every path with an `--evidence` entry goes through the proof whatever its verdict; the renderer's ignored/undeclared-path refusal runs for standalone clones; linked worktrees refuse. Plan item 4 (opening sentence); A9.
- [Blocker] Undeclared payloads published → **Implemented.** The receipt holds only a closed declared path list, read from the receipt at the PR head at check time. Any modified, deleted, untracked or ignored path outside the list refuses without its bytes being read, and every local-only commit may touch only declared paths. Plan items 1 and 2 ("Undeclared state"); A5.
- [Should] Driver selection → **Implemented.** Step 9 feature-checks `--evidence` and reports cells kept with a capability reason when no capable driver exists. Plan item 5; A11.
- [Should] Late holder after idle check → **Implemented.** The order is now: hosted lookup, render and match, then the fresh inspection (lock, claim, idle), then a local re-render against the bytes already read, then teardown. No network call follows the idle check. Your clone probe is A10.
- [Pass] notes → **Implemented.** `ref_proof`/`query_failures` stay binding through the fresh-record requirements; A3 now starts from a complete local receipt; every check first shows the control reaching the match; expected link `Refs #1840`.

Round-2 questions: (1) Is there a concrete cell state that renders identically under the revised contract while holding different content? (2) Is the declared-list-at-PR-head rule a sufficient publication boundary? (3) Is anything now heavier than the issue needs?

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
