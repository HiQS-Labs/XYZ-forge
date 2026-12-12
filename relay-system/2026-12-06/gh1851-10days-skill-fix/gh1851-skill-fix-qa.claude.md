VERDICT: APPROVE

I read only the gate resolution (`swarm_preflight.py:1855-1878`), the `QUEUE_PLAN_ROOT` handling, and the `roadmap` subcommands in `releases_app.py`. I did not check the other cited lines.

**Findings**

- [Nit] Edit 2, the `roadmap list --json` line. `roadmap list` is registered at `releases_app.py:7021` with `--json`, and `issue_url` is a roadmap column (`:1252`, `:3594`). That makes the "match by `issue_url`" instruction workable. The new text should say that `list` may be a different subparser from the one at `:7021` if `roadmap` has more than one. I did not confirm which `sp_rl` belongs to `roadmap`, and I did not confirm that the listing spans repositories.
- [Nit] Edit 6, the gate paragraph. I confirmed that a bare program such as `env` falls through to the `shutil.which` check at `:1877`. The `env XYZ_PYTHON=0 bash validate.sh` form therefore passes preflight. It also means preflight no longer checks that `validate.sh` exists, because the script-existence check at `:1855-1862` only runs when the first word is `bash` or `sh`. A missing script then fails inside the lane instead of at preflight. The text could say so, but it isn't wrong as written.
- [Nit] Edit 5 is long and has several branches. It is consistent, and the `evaluated_ref_commit` check gives the runner a concrete stop condition.
- [Pass] Nothing else moved. The edits do not touch auto-fire, approvals, landing authority or lane write scope. The `1-INBOX` and `remediate` changes only decide where a prepared capture is stored.

**Per edit**

1. Right. It names both the capture and the tree, and it explains why `--gh-issue` is wrong from another clone. I did not re-check `:1442`, `:1454` and `:1469`.
2. Right. The `1-INBOX` case is consistent with the Step 4 reuse text. The `roadmap list --json` form exists. I did not verify that the listing spans repositories.
3. Right. It matches the stated probe semantics, and the guidance to write a bug marker is coherent.
4. Right. Holding policy forks before research is consistent with the existing HELD rules, and it carves out ordinary implementation choices.
5. Right. It is a stricter check than before, with a clear stop condition. I did not confirm that `freshness.evaluated_ref_commit` exists in the JSON output.
6. Right. The inlining note, the `1-INBOX` authoring in `remediate` mode, and the `env` gate rule are all consistent. The `env` rule matches `:1855-1878`, except for the script-existence caveat in the nit above.
7. Right. `QUEUE_PLAN_ROOT` is honoured at `marathon_plan.py:122` and `marathon-plan.sh:98`. The caveat about the delegated dry-run is honest.
8. Right. It loops over absolute `--project-doc` paths with `--target-root`, which matches edit 1.

**RECOMMENDATION:** Approve. Optionally add a note that the `env` gate form skips preflight's script-existence check.
