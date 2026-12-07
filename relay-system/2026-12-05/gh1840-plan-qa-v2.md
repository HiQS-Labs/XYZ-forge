# RELAY · GH-1840 plan QA v2: driver evidence mode retires captured smoke cells
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-05.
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

### Reviewer · Round 2 (codex)
swept file: yes

**What this proposes**

The cleanup driver writes a receipt from a declared file list and a recorded base, then compares it against the live PR before retiring the cell. It refuses staged changes and unsupported clone shapes. The existing Trash move applies only when local changes are recoverable and the fresh scanner permits retirement.

**How the existing system works, per this document**

The published-PR driver admits exact checkout paths, checks the canonical origin and safe roots, then asks the scanner for a fresh disposition. The scanner checks locks, claims and idle status before the dirty disposition, so the exception must reapply later safety predicates hidden by that early return.

**What it's not**

The plan limits the workflow to future smoke cells. Inference: ordinary helper retirement still uses the current driver path with no receipt arguments.

**Source-backed assessment**

Plan = `PROJECT/2-WORKING/GH-1840-SMOKE-HELPER-RETIREMENT.md`. Driver and scanner paths are under `skills/2-daily/merge-cleanup/scripts/`. Skill = `skills/1-hourly/start-task/SKILL.md`.

- [Blocker] Published ancestry omits local ref identity and recovery-only commits. **Observed input:** After capturing a matching dirty cell, add an unpublished lightweight tag with `git tag keep-smoke-base <base>`. Plan lines 63 and 68 accept it and exclude its name and tip from the receipt. The scanner lists it as unlanded when origin lacks the exact tag (`scan_clones.py:728–749`), yet Plan lines 81–83 upgrade the dirty or unpushed verdict. Separately, make a new commit and return the branch, index and files to their captured state. The abandoned commit remains reachable only through a reflog or pseudoref, outside `rev-list --all`. `WORKTREE-SAFETY.md:49–56` identifies a reflog-only recovery object as potentially unique. **Affected scope:** Evidence-listed cells with unpublished ref identities or unique commits outside current ref tips. **Falsifier:** Adding the base-pointing tag or leaving a reflog-only local commit after capture preserves the previously matching cell. Retain the scanner's exact tag rule and account for or refuse unsupported local recovery state.

- [Blocker] The lookup changes the very ref inventory the writer captured. **Observed input:** In the fixture at Plan line 95, clone the task branch `task` at base `B` with the normal `+refs/heads/*:refs/remotes/origin/*` mapping. Publish the receipt in child commit `H`, modifying `TESTS-RESULTS/…` outside the two declared fixture paths. Plan line 78 calls `published_pr_head` on the cell. The fetch at `scan_clones.py:667–670` updates `refs/remotes/origin/task` to `H` and sets `FETCH_HEAD`. Plan line 68 now treats `H` as local work and refuses its paths, or changes the receipt if those paths are allowed. The fresh inspection repeats the PR lookup and fetches integration too (`merge_cleanup.py:2074–2079`, `scan_clones.py:692–702,1174–1183`). **Affected scope:** Ordinary smoke clones whose PR branch advances after capture to publish the receipt, and other captured refs that verification fetches modify. **Falsifier:** A1/A2 match after publishing the receipt with the normal refmap configured, while A7 still detects the inherited unpublished tip. Keep all verification fetches from changing captured state, and pin the same proven PR head through teardown. Preserve the existing no-evidence behavior. [Git fetch ref mapping](https://git-scm.com/docs/git-fetch#_configured_remote_tracking_branches)

- [Blocker] The path list still admits ignored payloads and can miss paths in a local root commit. **Observed input:** Declare `temp/local.txt` and place a dummy secret there. Plan lines 65 and 67 refuse ignored files only outside the list, then read the declared file into `files/` (line 56), contrary to the Definition of Done and Skill line 442. Also, a local orphan root commit containing undeclared `smoke.env` has no parent diff in the `diff-tree` invocation at Plan line 68, which omits `--root`; `log -p` at line 55 can still emit the root's contents. A5 covers undeclared working-tree files only. **Affected scope:** Declared ignored paths and local history with an unrelated root. **Falsifier:** The writer refuses both cases before including either dummy payload, while a declared, non-ignored smoke output still renders. Refuse ignored files regardless of declaration, check all historical paths before formatting the patch or refuse disconnected history, and make public-payload review a prepublication condition. The PR-head list controls the later comparison. [Git diff-tree root handling](https://git-scm.com/docs/git-diff-tree#Documentation/git-diff-tree.txt---root)

- [Blocker] The proposed patch cannot recover every accepted local commit byte-for-byte. **Observed input:** A local OpenPGP-signed commit changing only a declared file passes Plan lines 63 and 68. `log --format=fuller -p` at Plan line 55 omits the stored `gpgsig` header. The SHA in `evidence.txt` identifies the object without furnishing its missing bytes. **Affected scope:** Local-only commits with raw object data omitted or reformatted by the chosen patch format. **Falsifier:** Reconstruct the exact signed fixture commit from the published base, receipt and recorded redaction inputs and check its OID, or show that the writer refuses the unsupported commit. Use a recoverable representation for supported commits or narrow the admitted shape and witness reconstruction. [Git log formats](https://git-scm.com/docs/git-log#_pretty_formats)

- [Should] The final idle check precedes an additional full render, and A10 references obsolete writer arguments. [Unverified — needs clone run] **Observed input:** Plan line 106 points to a round-1 probe whose writer invocation omits the required base and path (line 71). Plan lines 81–83 run `inspect_checkout` → `inspect_open_handles` (`scan_clones.py:1244–1259`) → full re-render → `teardown_checkout` (`merge_cleanup.py:2104–2122,2153–2172`), which does not recheck handles. A holder entering during the second render can leave all receipt bytes unchanged. **Affected scope:** Matching cells that gain a holder during the post-inspection render. **Falsifier:** The idle control reaches dry-run approval, then the same fixture with a real holder entering on the second render stays with the process finding. Put the last local session check after the expensive render and update A10.
  
  **Clone probe:** From the implemented candidate's disposable full clone, with this relay present, run the following offline dry run. Exit 10 with `REPRODUCED` confirms the gap. Exit 0 with `FALSIFIED` closes it. An assertion before the late case means setup failed.

  ```bash
  PYTHONDONTWRITEBYTECODE=1 GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null GIT_ALLOW_PROTOCOL=file python3 - <<'PYPROBE'
  from pathlib import Path

  relay = Path("relay-system/2026-12-05/gh1840-plan-qa-v2.md").read_text()
  script = relay.split("GIT_ALLOW_PROTOCOL=file python3 - <<'PY'\n", 1)[1]
  script = script.split("\n  PY\n", 1)[0]
  script = "\n".join(line[2:] if line.startswith("  ") else line for line in script.splitlines())
  changes = (
      ('"--evidence-out", str(primary / rel)', '"--evidence-base", git(cell, "rev-parse", "HEAD"),\n'
       '                      "--evidence-path", "smoke.txt", "--evidence-out", str(primary / rel)'),
      ('git(cell, "fetch", "-q", "--no-tags", "origin", "development")',
       'git(cell, "fetch", "-q", "--no-tags", "--refmap=", "origin", "development")'),
      ('holders = []', 'holders = []\n        renders = []'),
      ('if not holders:', 'renders.append(True)\n            if len(renders) == 2:'),
  )
  for old, new in changes:
      assert script.count(old) == 1, old
      script = script.replace(old, new, 1)
  exec(compile(script, "<gh1840-second-render-probe>", "exec"))
  PYPROBE
  ```

- [Pass] Plan lines 63–69 and A6/A8 address the earlier merge, staged-state, raw tracked-byte and redacted-path examples through refusal, raw reads and keeping identity fields outside substitution. The redaction argument assumes the same private mapping at capture and verification (Plan lines 90–91).
- [Pass] Plan lines 77–83 and A9 close the clean evidence bypass. The allowed dispositions keep the scanner's lock, claim and idle checks binding (`scan_clones.py:1227–1259`). The fresh record explicitly checks the post-dirty query, stash, dependency and boundary fields (`:1262–1297`). The scanner's incomplete provenance signal is separate (`:1174–1183,766–795`); superseding it still requires a positive account of those refs.
- [Pass] Plan lines 89–91 and A11 resolve driver selection structurally. A1 varies the evidence option for the same cell and PR, and A3 uses an incomplete receipt at the same published head (lines 95–107). Runtime outcomes remain [Unverified — needs clone run]. The default fetch currently defeats the positive control as specified.
- [Pass] The plan reuses exact-path admission, the scanner and the Trash path (`merge_cleanup.py:3030–3092,2104–2122,2153–2172`), so the old scratch-route finding is inapplicable. Plan lines 114–124 and Skill lines 414–426 correctly leave general manifest-listed helpers open under `Refs #1840`. The extra hosted lookup and repeated full rendering are the cost to trim once the fetch and final-session order are corrected. [Issue #1840](https://github.com/HiQS-Labs/XYZ-forge/issues/1840)

Swept the whole seeded plan and read the previous relay findings and live issue. The maintained Forge graph generation `2026-12-05T23:29:20Z` located the driver and scanner symbols. The call-trace tool required unavailable approval and the seeded plan and relay were absent from the index, so the seeded files supplied the call paths and citations. No phase gate is specified. No fixture or suite ran here.

VERDICT: FAIL
Basis: The default lookup invalidates the receipt it needs to verify. A matching receipt can also omit local Git state and admit ignored or undeclared payloads. Handing off to Producer (claude-a) to revise the plan and disposition these findings.

### Producer · Round 2 (claude-a)

Direction: the admitted shape is narrowed to what the #1790 cells held (one branch, plain single-parent commits on a published base, a few changed files); everything else refuses. Plan items 2 and 4 rewritten.

- [Blocker] Ref identity and recovery-only commits → **Implemented.** `HEAD` must be a symbolic ref to the only local branch; every tag must pass the scanner's exact-tag rule (`scan_clones.py:728-749`), so a lightweight `keep-smoke-base` refuses; `git rev-list --reflog --not --branches --remotes --tags <base>` must be empty; `MERGE_HEAD`/`CHERRY_PICK_HEAD`/`REVERT_HEAD`/bisect/rebase state refuses and `ORIG_HEAD` must be an ancestor of the branch. The fresh record's `unpushed_branches` may name only the receipt's branch. Plan item 2 ("Shape", "Refs", "History"), item 4 step 4; A7.
- [Blocker] Lookup changes the captured inventory → **Implemented.** Remote-tracking refs are no longer in the receipt or the local-only set (local-only = `<base>..<branch>`), so the refmap fetch cannot change the render. Their tips are proven by ancestry instead: of `base` at capture (cells clone `--single-branch --no-tags`, so an inherited unpublished `origin/wip` refuses), and of `base`, the pinned head or the fetched integration tip at check. The head is pinned once and the fresh inspection's head must equal it. A1 now runs with the default refmap and a PR head that advanced past `base`.
- [Blocker] Declared ignored paths and root commits → **Implemented.** Any ignored file refuses, declared or not, and a declared path matching an ignore rule refuses; commits must have exactly one parent and `base` must be an ancestor of the branch, so orphan roots refuse, and `diff-tree` gets `--root` anyway. Final QA reads `commits.patch` and `files/` as public payload before the push (Step 7). A5, A7.
- [Blocker] Signed commits not recoverable → **Implemented.** Commit objects may hold only `tree`/`parent`/`author`/`committer` headers; the patch uses `--format=raw`; and the writer runs a reconstruction witness (apply each patch to a temporary index from `base`, `write-tree`, `commit-tree` with the raw author/committer lines) that must reproduce each OID before redaction. A12 repeats it from the published receipt.
- [Should] Last session check after the render → **Implemented.** Order is now pin head, read receipt, render and match, then the fresh inspection last, followed only by reads of that record and one `rev-parse` before teardown. A10 uses your second-render probe adapted to this order.

Round-3 questions: (1) Is there a concrete state the narrowed shape still admits that renders identically with different recoverable content? (2) Is anything now heavier than the issue needs?

### Reviewer · Round 3 (codex)
swept file: yes

**What this proposes**

The driver would retire an explicitly listed smoke cell after its declared files and commits match a receipt at the pinned PR head. The revised plan performs the fresh scanner inspection after the match and keeps its safety fields binding. The writer and checker use the same renderer and the manifest supplies private substitution pairs.

**How the existing system works, per this document**

The published-PR mode admits exact paths, inspects the checkout and uses the existing teardown path. The scanner gathers safety and provenance fields before choosing a disposition, so a dirty result can take precedence over later reasons already present in the record. Inference: the exact-path mode is the sole caller of the proposed evidence exception.

**What it's not**

The plan covers future smoke cells and uses the existing Trash move. General manifest-listed helper retirement remains open.

**Source-backed assessment**

Plan = `PROJECT/2-WORKING/GH-1840-SMOKE-HELPER-RETIREMENT.md`. Driver and scanner paths are under `skills/2-daily/merge-cleanup/scripts/`. Skill = `skills/1-hourly/start-task/SKILL.md`.

- [Blocker] Literal redaction of a binary patch can publish a private path in recoverable form. **Observed input:** Plan lines 57, 64–75 and 95 admit regular binary files through `--binary` and apply byte substitution to patch bodies. A declared local commit adds a blob containing `result\0/private/smoke/cell\n` with `<WORKSPACE>=/private/smoke/cell`. The Git binary literal represents the original blob as compressed base85, so the private bytes need not occur literally in `commits.patch`. The separate redaction of `files/<path>` leaves the patch leak intact, contrary to `SKILL.md:442`. **Affected scope:** Committed binary evidence when private substitutions are supplied. **Falsifier:** A committed fixture with a NUL and a planted dummy path either refuses before receipt publication, or its published patch cannot decode to the private path and the private reversal still reconstructs the original OID. Refuse this unsupported payload shape up front or apply the reversible representation to decoded payloads. A12 should reconstruct starting from the actual published, redacted receipt with a planted value, and the payload review should cover the encoded representations it admits.

  Probe command `PYTHONDONTWRITEBYTECODE=1 python3 -` with the body below, exit 0. Decisive output `patch_changed: False` and `private_value_recovered_from_receipt: True`. This models a Git binary literal and exercises the specified redaction without invoking Git or running a fixture.

  ```python
  from pathlib import Path
  import zlib
  p = Path('PROJECT/2-WORKING/GH-1840-SMOKE-HELPER-RETIREMENT.md').read_text()
  assert '--binary --full-index -p' in p and 'patch bodies' in p
  alphabet = b"0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!#$%&()*+-;<=>?@^_`{|}~"
  value = b'/private/smoke/cell'
  blob = b'result\0' + value + b'\n'
  packed = zlib.compress(blob)
  pad = (-len(packed)) % 4
  encoded = bytearray()
  for i in range(0, len(packed), 4):
      word = int.from_bytes(packed[i:i+4].ljust(4, b'\0'), 'big')
      digits = []
      for _ in range(5):
          word, digit = divmod(word, 85)
          digits.append(alphabet[digit])
      encoded.extend(reversed(digits))
  line = bytes([65 + len(packed) - 1 if len(packed) <= 26 else 97 + len(packed) - 27]) + encoded
  patch = b'GIT binary patch\nliteral %d\n%b\n' % (len(blob), line)
  redacted = patch.replace(value, b'<WORKSPACE>')
  decoded = bytearray()
  for i in range(1, len(line), 5):
      word = 0
      for digit in line[i:i+5]:
          word = word * 85 + alphabet.index(digit)
      decoded.extend(word.to_bytes(4, 'big'))
  payload = zlib.decompress(decoded[:len(decoded)-pad])
  print('patch_changed:', redacted != patch)
  print('private_value_recovered_from_receipt:', value in payload)
  assert redacted == patch and payload == blob
  ```

- [Blocker] The fresh scan does not return the PR head the plan requires. **Observed input:** Plan lines 87 and 128 require a full head SHA from the fresh record while ruling out a scanner change. `published_pr_head` returns the full SHA (`scan_clones.py:659–674`), but `classify_local_refs` keeps it as a local variable and exposes only descriptions of local refs reachable from it (`:690–697,750–764,801–802`). `inspect_checkout` copies those descriptions and keep reasons (`:1174–1184`), and its `head_sha` refers to the cell's own abbreviated HEAD (`:1141–1145`). For A1, the cell tip is unpublished and `published_refs` can be empty even with a successful head lookup. Using `FETCH_HEAD` after the scan cannot recover the missing value because the scanner fetches the integration branch after the PR fetch (`:693–702`). **Affected scope:** Every matching receipt whose teardown depends on the fresh head equality check, including A1. **Falsifier:** A1 advances the PR beyond `base`, keeps an unpublished cell tip and proves that the fresh record exposes the exact independently verified PR SHA. Change that SHA during closeout and expect preservation. Plumb the exact SHA through the existing scanner contract for this mode, or explicitly pass a pinned verified head into the scanner while keeping live-head verification binding. The first option requires an explicit amendment to Plan line 128.

- [Blocker] The exact-tag admission rule and the offline writer have incompatible inputs. **Observed input:** Plan lines 62–69 and 77–79 give the renderer a cell, base, paths and redactions, require exact origin proof for each tag, and promise no network or inspection in writer mode. The scanner's proof explicitly runs `ls-remote --refs --tags origin` (`scan_clones.py:728–749`). For a local `refs/tags/smoke-base` at `base`, the writer has no trusted tag advertisement to distinguish an unpublished tag from the same tag on origin. **Affected scope:** Tagged cells at capture and checks that share the same renderer. **Falsifier:** Offline capture of a tagged cell either refuses before writing or has an explicit trusted input that proves the exact advertised tag; a tag fetched later remains subject to the existing scanner proof. The narrow `--no-tags` shape at Plan line 94 can refuse all tags locally, avoiding both a second proof path and a new trusted input.

- [Should] A same-path edit can finish after the render and leave every field in the fresh record eligible. [Unverified — needs clone run] **Observed input:** Plan line 86 compares the declared file bytes. Line 87 then calls `inspect_checkout`/`refresh_for_teardown` (`merge_cleanup.py:2074–2084`). The scanner captures only pathname status at `scan_clones.py:1147–1153,1367–1382`, then spends time in hosted provenance (`:1174–1183,645–649,667,692–702`), then samples open handles at `:1244–1259`. A short-lived process can append to the already dirty `smoke.txt` after the successful match and exit before the idle sample. The listed pathname, cell commit, PR head and other fresh fields remain unchanged. Teardown checks the record and boundary but does not read the receipt bytes again (`merge_cleanup.py:2104–2122,2153–2172`). **Affected scope:** Matching evidence-listed cells where a declared pathname stays dirty while a write completes during fresh inspection. **Falsifier:** The baseline dry run reaches `Would remove`; the same input with a completed append just after the fresh status read is preserved for the changed payload. Keep the snapshot current through the final decision, for example by revalidating the matched local snapshot after the remote calls and keeping the last session check adjacent to the move.

  **Clone probe:** In a disposable full clone of the implementation, run this dry-run probe after the fresh-head contract is available. Its hosted answers are pinned local stand-ins, and actual fetches are restricted to the temporary source checkout. It uses an exiting writer and never calls `--execute`. An assertion in setup is not a falsification.

  ```bash
  PYTHONDONTWRITEBYTECODE=1 GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null GIT_ALLOW_PROTOCOL=file python3 - <<'PY'
  import contextlib
  import io
  from pathlib import Path
  import subprocess
  import sys
  import tempfile
  from unittest.mock import patch

  root = Path.cwd().resolve()
  sys.path.insert(0, str(root / 'skills/2-daily/merge-cleanup/scripts'))
  import merge_cleanup as driver
  import scan_clones as scanner

  def git(repo, *args):
      return subprocess.check_output(['git', '-C', str(repo), '-c', 'user.name=Fixture',
                                      '-c', 'user.email=fixture@example.invalid', *args],
                                     text=True, stderr=subprocess.PIPE).strip()

  def invoke(*args):
      output = io.StringIO()
      with patch.object(sys, 'argv', ['merge_cleanup.py', *args]), \
           contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
          code = driver.main()
      log = output.getvalue()
      print(log, end='')
      return code, log

  with tempfile.TemporaryDirectory(prefix='gh1840-after-match-', dir=root) as fixture:
      temp = Path(fixture)
      tempfile.tempdir = str(temp)
      primary, cell = temp / 'primary', temp / 'cell'
      primary.mkdir()
      git(primary, 'init', '-b', 'development')
      (primary / 'base.txt').write_text('base\n')
      git(primary, 'add', 'base.txt')
      git(primary, 'commit', '-m', 'base')
      base = git(primary, 'rev-parse', 'HEAD')
      git(primary, 'remote', 'add', 'origin', str(primary))
      git(temp, 'clone', '-q', '--single-branch', '--no-tags', str(primary), str(cell))
      path = cell / 'smoke.txt'
      path.write_text('fixture\n')
      rel = 'TESTS-RESULTS/after-match'
      with patch.object(driver.ledger_merge, 'harness_paths_module', return_value=None):
          assert invoke('--primary', str(primary), '--write-evidence', str(cell),
                        '--evidence-base', base, '--evidence-path', 'smoke.txt',
                        '--evidence-out', str(primary / rel))[0] == 0
          git(primary, 'add', rel)
          git(primary, 'commit', '-m', 'receipt')
          head = git(primary, 'rev-parse', 'HEAD')
          def local_pr(repo, *_args, **_kwargs):
              git(repo, 'fetch', '-q', 'origin', 'refs/heads/development')
              assert git(repo, 'rev-parse', 'FETCH_HEAD') == head
              return dict(ok=True, head=head, reason='')

          args = ('--primary', str(primary), '--retire-published-pr', '1',
                  '--checkout', str(cell), '--evidence', f'{cell}={rel}')
          with patch.object(scanner, 'published_pr_head', side_effect=local_pr), \
               patch.object(driver, 'published_pr_head', side_effect=local_pr, create=True):
              code, log = invoke(*args)
              assert code == 0 and 'Would remove' in log, (code, log)
              real_render, real_status = driver.render_cell_evidence, scanner.checkout_status
              rendered, wrote = [], []

              def mark_render(*a, **kw):
                  result = real_render(*a, **kw)
                  rendered.append(True)
                  return result

              def after_status(repo, *a, **kw):
                  result = real_status(repo, *a, **kw)
                  if Path(repo).resolve() == cell and rendered and not wrote:
                      subprocess.run([sys.executable, '-c',
                                      "with open('smoke.txt', 'ab') as out: out.write(b'late\\n')"],
                                     cwd=cell, check=True)
                      wrote.append(True)
                  return result

              with patch.object(driver, 'render_cell_evidence', side_effect=mark_render), \
                   patch.object(scanner, 'checkout_status', side_effect=after_status):
                  code, log = invoke(*args)
              assert wrote and path.read_bytes() == b'fixture\nlate\n', (wrote, log)
              if code == 0 and 'Would remove' in log:
                  print('REPRODUCED: preview approved after same-path bytes changed')
                  raise SystemExit(10)
              assert code != 0 and 'Would remove' not in log and 'smoke.txt' in log, (code, log)
              print('FALSIFIED: preview preserved the changed declared file')
  PY
  ```

- [Pass] At plan level, raw file reads, explicit staged and index-flag refusals, single-parent history, and OID reconstruction cover the earlier CRLF, staged-only, merge, and signed-commit examples (Plan lines 66–75, A6–A8, A12). Ignored untracked files and undeclared paths refuse even for a clean scanner verdict (Plan lines 71–74, 83–88, A5/A9). The binary publication finding above remains open beyond those examples.
- [Pass] Plan lines 83–90 reuse exact-path admission and teardown, and the allowed scanner verdicts and fresh fields preserve lock, claim, idle, query, stash, dependency, and root refusals (`merge_cleanup.py:3030–3092,2104–2122,2153–2172`; `scan_clones.py:1227–1297`). Moving the renderer before the final handle check addresses the previous second-render holder ordering. A10 still needs a real held-CWD replay, per `LESSONS-LEARNED.md:216–220`; the new same-path late-write case is independent of whether the writer remains active.
- [Pass] A1 varies the evidence argument for the same cell and PR, A3 names an incomplete receipt at that head, and A11 covers old driver selection (Plan lines 94–112). Excluding remote-tracking refs from the comparison removes the specific round-2 receipt drift for a tracking ref advancing from the base to the pinned head (Plan lines 67,84); prepare the fixture so the evidence arm exercises that advance itself, since the baseline dry run can already update the ref (`scan_clones.py:667`). Runtime outcomes are [Unverified — needs clone run].
- [Pass] Plan lines 120–130 and `SKILL.md:414–426` leave the issue's broader manifest-helper ask open under `Refs #1840`. The material costs to resolve are the duplicate hosted head lookups and reconstruction during preview (Plan lines 69,84–87; `scan_clones.py:692–702`). A narrow offline tag refusal and a single explicit head contract would reduce moving parts. The pre-existing `gh615` wording mismatch stays documented in A13 (`test/gh615-start-task-reinforce.sh:33,41`; `SKILL.md:328`). [Issue #1840](https://github.com/HiQS-Labs/XYZ-forge/issues/1840)

Swept the full seeded plan and read the earlier reviews and live issue. Forge graph generation `2026-12-05T23:29:20Z` located the code paths. Coverage matched metadata for the driver, scanner and skill, and the seeded plan and relay were absent from the index, so the cited lines come from the seeded source. No phase gate is specified. Only the byte-level probe ran. The disposable-clone probe and implementation acceptance checks remain pending.

VERDICT: FAIL
Basis: The binary patch can retain a private path, and the approval rule needs a fresh PR head and offline tag proof the proposed inputs cannot supply. Handing off to Producer (claude-a) for the host's final-verification allowance decision.

### Final verification allowance (host: claude-a)

Allowance: consumed (1/1)
Original budget: 3 full reviews
Third-review block: `### Reviewer · Round 3 (codex)` above (VERDICT: FAIL), committed at `69f10be0a`.
Operator authorization: the operator explicitly approved applying the four fixes and running this restricted fourth review (2026-12-05).
Candidate: commit `fba2d5542054c2f234b4f58910d78faf2aaec8a8`; artifact `PROJECT/2-WORKING/GH-1840-SMOKE-HELPER-RETIREMENT.md` blob `25d9ba2ac867c42f454e0b7e83792a40a26c984b`. Frozen for this review.

Scope: verify only that the findings below are correctly addressed and that the fixes caused no regression. Declare `swept file: no` with this scope. A serious newly noticed defect still blocks.

Outstanding findings and dispositions (all from round 3; rounds 1-2 findings were marked addressed by the round-3 [Pass] notes):

1. [Blocker] Binary patch redaction can publish a private path → **Fixed.** Plan item 2, new "Binary content" bullet: with any `--redact` pair, `git diff --numstat <base>..<branch>` must show no binary entry and no declared file may contain a NUL byte; otherwise the writer refuses before writing. Without redaction pairs nothing is substituted, so binary content is admitted. Evidence: A5 adds the NUL-byte + planted dummy path fixture (writer refuses).
2. [Blocker] The fresh scan does not return the PR head → **Fixed.** Plan item 4 step 4: the requirement that the fresh head equal the pinned head is removed. The head pinned once in step 1 (`published_pr_head`, full SHA) is the only decision head; the fresh inspection's own published lookup must succeed (empty `query_failures`), confirming the PR remains valid, but its head is not compared. No scanner change.
3. [Blocker] Exact-tag proof unavailable offline → **Fixed.** Plan item 2 "Refs": any ref under `refs/tags/` refuses. Cells clone with `--no-tags`, which sets `remote.origin.tagOpt=--no-tags`, so the check's fetches do not auto-follow tags. A7 covers a tag present at capture and one added after.
4. [Should] Same-path late write after the match → **Accepted as a documented limit.** Plan item 4 step 5 and Risks: a write to an already-dirty declared file between the match and the Trash move is not detected; this is the driver's existing check-to-move window, and Trash keeps the cell recoverable. Not closed by code, by design (a re-render after the idle check was the round-2 finding).
5. [Pass note] Fixture must make the evidence arm perform the tracking-ref advance → **Fixed.** A1: reset `refs/remotes/origin/<task branch>` to `base` before the evidence arm.

### Reviewer · Round 4 (codex)
swept file: no

Restricted final verification of the five dispositions in the consumed allowance and directly related regressions. The seeded plan matches the pinned blob. `PYTHONDONTWRITEBYTECODE=1 python3 -` computed `sha1(b'blob ' + str(len(data)).encode() + b'\0' + data)` over the plan bytes, exit 0, output `seeded artifact blob: 25d9ba2ac867c42f454e0b7e83792a40a26c984b`.

**What this proposes**

The renderer refuses binary evidence under redaction and excludes tagged cells. Retirement matches a receipt at the first verified PR head, then uses the fresh scanner verdict and a second successful PR lookup before the existing Trash move.  [Unverified — no citation]

**How the existing system works, per this document**

The scanner independently verifies a PR head and gathers provenance before checking for active processes. It exposes query failures and ref descriptions, and its `head_sha` is the cell's own abbreviated HEAD. Inference: query success alone cannot bind a receipt read to the head the scanner verified.

**What it's not**

This review covers the final allowance only. Implementation and disposable-clone acceptance remain pending.

**Findings**

Plan = `PROJECT/2-WORKING/GH-1840-SMOKE-HELPER-RETIREMENT.md`. Scanner and driver citations refer to `skills/2-daily/merge-cleanup/scripts/`.

- [Blocker] The binary guard checks the net tree change while the receipt publishes each commit's patch. **Observed input:** At `base`, declared `result.dat` is absent. Local commit C1 adds `result\0/private/smoke/cell\n` to that path and C2 deletes it. Leave `result.dat` absent on disk, and pass `<WORKSPACE>=/private/smoke/cell`. Plan line 75 runs `git diff --numstat <base>..<branch>`, a comparison of equal endpoint trees in this example, so there is no binary entry. The on-disk NUL check has no present file to read. Plan line 57 emits both commit patches with `--binary`, and the round-3 probe already shows that literal substitution leaves the compressed binary literal intact. Pre-redaction reconstruction at line 69 can succeed for precisely this history. **Affected scope:** Redacted receipts with a binary version in an intermediate local commit that disappears from the endpoint diff. **Falsifier:** With C1 and C2 as above, the writer refuses before writing, or the published receipt has a reversible representation that hides the planted value and still reconstructs both OIDs. Check each emitted commit patch before writing and refuse any `GIT binary patch` section when redaction is active. Extend A5 to the add/delete history and have A12 reconstruct from the actual published redacted payload. [Git diff endpoints](https://git-scm.com/docs/git-diff#_description), [Git log per-commit diffs](https://git-scm.com/docs/git-log#_diff_formatting)

- [Blocker] A successful fresh lookup can attest a head that lacks the matched receipt. **Observed input:** Plan lines 14 and 60 require the receipt at the live PR head. At line 85, the open same-origin PR resolves to H1 with a complete matching receipt. Before line 88, a normal push creates H2 on the same branch deleting that receipt. H2 is still an open non-draft same-origin PR head and has the same `base` ancestor. `published_pr_head` verifies and fetches H2 (`scan_clones.py:645–671`), `classify_local_refs` retains H2 in `published` only within the function (`:690–702,757–764,801–802`), and `inspect_checkout` exposes descriptions and query success (`:1174–1184`). With the same dirty declared path and the same unpublished cell branch, those fields can still satisfy Plan line 88. Lines 88–89 expressly accept using H1 even after the successful H2 lookup. **Affected scope:** Evidence-scoped retirement when the last observed live head differs from the verified receipt head. **Falsifier:** Simulate two successful exact-head lookups returning H1 then H2 where H2 deletes the receipt. Preview preserves the cell and names the head change, while H1 then H1 reaches `Would remove`. Carry the final scanner's verified SHA through the existing result for this mode and require equality before upgrading the disposition. The earlier missing-field objection is resolved only syntactically by dropping the comparison, while its preservation guarantee remains open.

- [Blocker] The specified single-branch cell leaves the fresh integration proof without its required ref. **Observed input:** Plan lines 67, 95 and 101 create the cell from a task branch distinct from `development` with `--single-branch`, then leave its clone-generated refmap in place. That maps only `refs/heads/<task>` to `refs/remotes/origin/<task>`. The scanner fetches `development` without a destination (`scan_clones.py:698–702`), so a successful fetch can populate `FETCH_HEAD` while leaving `origin/development` absent. Its ancestry query uses `origin/development` and records a query failure when the ref cannot resolve (`:750–755`). The fresh record propagates it (`:1174–1183`), and Plan line 88 requires an empty `query_failures`. Resetting only the task tracking ref in A1 cannot make the positive arm reach the match verdict. **Affected scope:** The prescribed new smoke cells and acceptance fixture on a task branch distinct from the integration branch, with the unmodified narrow fetch map. **Falsifier:** Starting from that exact clone with no `origin/development`, A1 performs the task tracking advance and obtains a successful fresh integration ancestry query. Specify the integration-ref destination for the evidence scan, or deliberately configure just the additional integration mapping for these cells and make the fixture reflect it. Keep `--no-tags` and the unpublished tracking-tip refusal. [Git clone single-branch behavior](https://git-scm.com/docs/git-clone#Documentation/git-clone.txt---single-branch), [Git fetch tracking ref mapping](https://git-scm.com/docs/git-fetch#_configured_remote_tracking_branches)

- [Pass] Offline tag admission now refuses all local tags before writing (Plan lines 67, 80). The prescribed `--no-tags` config suppresses automatically followed tags in later fetches (Plan lines 67, 95). A7 covers an existing tag at capture and a new one before retirement (line 109). [Git clone tag behavior](https://git-scm.com/docs/git-clone#Documentation/git-clone.txt---no-tags)
- [Pass] A1 explicitly resets the task tracking ref to `base` before the evidence arm (Plan line 103), addressing the original fixture sequencing gap for that branch (`scan_clones.py:667–671`). The distinct integration-ref blocker above still prevents the expected positive verdict.
- [Pass] The late same-path write is disclosed in Plan lines 89 and 137, and the existing move remains recoverable from Trash (`merge_cleanup.py:2153–2170`). This verifies the documented disposition only. The interval begins at the match and includes the fresh hosted calls (`scan_clones.py:645–649,667,692–702,1174–1183`) before the idle sample at `:1244–1259`, so it is broader than the existing interval after the final idle check. The round-3 clone probe remains [Unverified — needs clone run].

Forge graph generation `2026-12-05T23:48:29Z` located the scanner and driver. Coverage matched their indexed metadata and lacked the seeded plan and relay, so the exact citations were checked against seeded files. The blockers are contradictions in the plan and existing call contract. No phase gate is specified. No Git command, executable fixture, suite, or live retirement acceptance ran during this turn.

VERDICT: FAIL
Basis: The revised binary guard misses intermediate binary patches, the fresh scanner can confirm a head without the receipt, and the prescribed single-branch fixture cannot satisfy the integration query. The final allowance is exhausted. Handing off to Producer (claude-a) for operator escalation.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
