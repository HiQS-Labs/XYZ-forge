• I’ll compare the changed skill text against the cited implementations, then audit the full file for prepare-only and executing-mode consistency.

• **Review-PR Discipline:**
  1. **Ingest the PR (Phase 0).** Metadata, head SHA, diff, linked issues, CI, and a disposable full clone at the PR head.
  2. **Validate the claims before the code (Phase 1).** List every claim the PR and its linked issue make; verify each against live ground truth — reproduce the bug on the base, read the issue, check it has not already landed. An invalid core claim ends the review early.
  3. **Map the blast radius (Phase 2 /recon).** Run the review-code-xyz recon lanes, including Step N+1 and the DRY audit.
  4. **Test fixes and features (Phase 3 /debug-mantra).** Run review-code-xyz's Phase 2 ground-truth tests in the disposable clone: mutate to red, negative controls, measured outputs.
  5. **Report, never fix (Phase 4).** Grade findings with `file:line` citations, post to the PR with `--body-file`, verify the comment URL, and render the same report on-screen. Never push, approve, or merge.

  **Overall Goal:** A verdict on whether the PR should merge, grounded in verified claims and runnable proof, delivered without touching the author's branch.

• The delta fixes the four round-5 omissions. I’m now checking the remaining unqualified rating, pickup, and reporting instructions, which are the likeliest places for the prepare-only rule to diverge.

• The core preflight claims match the Python implementation so far: root selection, ref-based probes, gate parsing, acceptance handling, and packet-write timing. I’m checking the ledger JSON shape and the exact mode-wide wording before grading anything.

• Two documentation inconsistencies are now confirmed: the second root-selection paragraph still omits `SWARM_PREFLIGHT_ROOT`, and the generic reuse route still points all modes through write-producing Steps 5–6. I’m doing one last pass over dry-run side effects and report requirements so the findings stay limited to verified defects.

• The source audit is complete. The executing paths are intact, but the prepare-only reuse route and three mode/root wording gaps need correction before this is internally consistent.

• ## Paraphrase

  This PR repairs eight `/10days` friction points around ledger lookup, probe semantics, gate syntax, branch freshness, capture reuse, policy holds, acceptance checklists, and cross-clone preflight. The post-override delta redefines `remediate` as prepare-only: draft under `$TMPDIR`, dry-run that draft, and write only one research-draft issue comment—no repository capture, document move, ledger mutation, or commit. It also corrects the four previously disclosed preflight omissions concerning `SWARM_PREFLIGHT_ROOT`, `freshness.json`, unavailable issue criteria, and the explicit recheck command. Executing `serial` and `marathon` modes retain the capture, pickup, planning, branch-cut, and execution workflow.

  ## Findings

  - **[Blocker] The generic reuse route still sends `remediate` through write-producing Steps 5–6 — `skills/3-weekly/10days/SKILL.md:346`.**  
    **Evidence:** Step 5 uses `marathon-plan.sh --write` (`SKILL.md:469`), whose write path creates the plan at `utils/marathon-plan.sh:1200-1203`. Step 6 deliberately omits `--dry-run` (`SKILL.md:501-509`), and a ready live preflight writes JSON artifacts and `packet.md` at `utils/py/swarm_preflight.py:2068-2072` and `utils/py/swarm_preflight.py:2227-2228`.  
    **Failing scenario:** a prepare-only run finds a current `1-INBOX` capture with a contract. Following the unqualified instruction to “reuse applicable full preparation through … Steps 5–6” writes a marathon plan and live packet, contrary to the new rule that `remediate` writes only its issue comment.  
    **Suggested replacement:** “In executing modes, reuse applicable full preparation through the existing `1-INBOX` / `2-WORKING` `has_contract` freshness route and Steps 5–6; in `remediate`, copy the reusable document into the scratch draft and run only the Step 3.5 dry-run.”

  - **[Should] Provisional rating instructions still contradict the no-pickup rule — `skills/3-weekly/10days/SKILL.md:269` and `skills/3-weekly/10days/SKILL.md:387`.**  
    **Evidence:** `remediate` must include provisional ratings but no pickup (`SKILL.md:319`, `SKILL.md:455`), while line 387 permits rating fields “only from the post-pickup ledger read-back” and line 269 still says the parent writes the rating after a real capture exists. Pickup and rating are actual ledger writers at `utils/py/releases_app.py:3808-3822` and `utils/py/releases_app.py:3946-3975`.  
    **Failing scenario:** when no capture exists, a prepare-only agent must populate the required draft rating fields but cannot satisfy line 387 without performing the forbidden pickup; alternatively, it may create a real capture and ledger row to satisfy line 269.  
    **Suggested replacement:** “In executing modes, only the parent writes a selected item’s rating after its real capture exists, and rating display fields come from the post-pickup ledger read-back; in `remediate`, populate the draft from Step 3’s provisional assessment and keep `ratings_provisional: true`.”

  - **[Should] The second default-tree explanation still omits `SWARM_PREFLIGHT_ROOT` — `skills/3-weekly/10days/SKILL.md:328-329`.**  
    **Evidence:** preflight selects `root = SWARM_PREFLIGHT_ROOT` when set, then uses `args.target_root or root` at `utils/py/swarm_preflight.py:1438-1444`. Thus, without `--target-root`, the environment-selected tree takes precedence over the tool’s own clone.  
    **Failing scenario:** with `SWARM_PREFLIGHT_ROOT=/tmp/other-clone` set and no `--target-root`, the paragraph says preflight evaluates the tool’s clone, but it actually evaluates `/tmp/other-clone`. The guardrail was corrected; this repeated explanation was not.  
    **Suggested replacement:** “It evaluates the contract’s `target.ref` in the tree selected by `--target-root`, otherwise by `SWARM_PREFLIGHT_ROOT` when set, and otherwise in the tool’s own clone.”

  - **[Should] Step 8 still requires execution-only facts without scoping them to executing modes — `skills/3-weekly/10days/SKILL.md:630-642`.**  
    **Evidence:** `remediate` stops before execution and has no ledger read-back (`SKILL.md:319`), while only `marathon` proceeds through Steps 4–7 (`SKILL.md:324`). Nevertheless, the mandatory final report asks every mode for rating read-back, fired issues, execution branch and commits, wave gates, and worktree cleanup.  
    **Failing scenario:** a compliant prepare-only run reaches Step 8 with draft-comment URLs but no firing, execution branch, commits, waves, or worktrees; the current bullets either cannot be completed truthfully or invite an execution-shaped report for a run that never executed.  
    **Suggested replacement:** “In executing modes, include ledger rating read-back and the Execution Ledger below; in `remediate`, report provisional ratings, research-draft comment URLs, dry-run outcomes, and `not executed` instead of branch, firing, gate, and worktree results.”

  ## Checked and correct

  - `find-doc.sh` searches `1-INBOX`, detects a preflight contract, and returns its bucket and `has_contract` fields — `skills/3-weekly/10days/find-doc.sh:72-94`.
  - `roadmap list --json` returns all repositories’ rows with `issue_url`, `repo_slug`, `gh_number`, and rating columns — `utils/py/releases_app.py:4661-4685`.
  - No `roadmap show` subcommand exists; the roadmap parser and dispatcher contain `list` but not `show` — `utils/py/releases_app.py:7005-7024`, `utils/py/releases_app.py:7206-7212`.
  - The locator order is `XYZ_HARNESS`, `XYZ_REPO_ROOT`, vendored harnesses, current repository, script location, then configured/canonical clones — `skills/1-hourly/relay-xyz/find-harness.sh:177-253`.
  - Absolute `--project-doc` paths are honored; `--gh-issue` searches only `PROJECT/2-WORKING` under preflight’s selected root — `utils/py/swarm_preflight.py:1453-1475`.
  - `grep_present` treats a missing file as blocked and disappearance of the marker as landed; `grep_absent` requires its chosen regular expression to appear — `utils/py/swarm_preflight.py:250-305`.
  - Both dry and live runs resolve `target.ref` and evaluate probes in a detached temporary worktree at that commit — `utils/py/swarm_preflight.py:1590-1614`, `utils/py/swarm_preflight.py:2238-2248`.
  - JSON output exposes `freshness.evaluated_ref_commit` from the resolved ref commit — `utils/py/swarm_preflight.py:385-399`, `utils/py/swarm_preflight.py:1944-1946`, `utils/py/swarm_preflight.py:1990-1992`.
  - Nonzero outcomes exit before packet writing; dry-run exits before writing; only a ready live run reaches the `freshness.json` write — `utils/py/swarm_preflight.py:2031-2036`, `utils/py/swarm_preflight.py:2060-2072`.
  - With an Acceptance section, only that section’s checklist is inlined; without one, whole-document checkboxes are capped at 25 — `utils/py/swarm_preflight.py:820-884`, `utils/py/swarm_preflight.py:2087-2094`.
  - Acceptance-fidelity returns `unknown` before declaration reconciliation when the issue cannot be fetched or has no Acceptance section — `utils/py/swarm_preflight.py:1008-1021`, with declaration checks at `utils/py/swarm_preflight.py:1033-1075`.
  - Gate validation checks the script after `bash`/`sh`, rejects a leading assignment as an unavailable program, and with `env` checks only `env` itself on `PATH` — `utils/py/swarm_preflight.py:1849-1878`.
  - `QUEUE_PLAN_ROOT` controls the planner’s roadmap and output directory, and `--write` copies the rendered plan there — `utils/marathon-plan.sh:94-109`, `utils/marathon-plan.sh:1200-1203`.
  - The planner’s delegated deep dry-run passes a relative capture, no `--target-root`, discards output, and retains only the exit status — `utils/marathon-plan.sh:826-835`.
  - The explicit recheck command’s `--project-doc`, `--target-root`, `--dry-run`, and `--format json` flags all exist and have the described roles — `utils/py/swarm_preflight.py:1391-1399`, `utils/py/swarm_preflight.py:1438-1458`.
  - Preflight’s documented readiness exit mapping is implemented as ready 0, stale 4, not-ready 5, blocked 6, and ambiguous 7 — `utils/py/swarm_preflight.py:1970-1975`, `utils/py/swarm_preflight.py:2031-2035`.
  - Executing modes retain explicit capture creation/reuse, parent pickup and read-back, marathon planning, live preflight, branch-cut, and execution instructions — `skills/3-weekly/10days/SKILL.md:320-324`, `skills/3-weekly/10days/SKILL.md:380-464`, `skills/3-weekly/10days/SKILL.md:466-617`.

  ## Verdict

  Changes requested

