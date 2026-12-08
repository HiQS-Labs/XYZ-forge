# GH-1881 evidence: Ruff F401 + F541

Candidate `d9cffd1e2a2a2f52d45fc921921d0615fb98232f`, stacked on GH-1880 `95946ce88`. Ruff 0.17.6 from the gate venv. Every run used the disposable `-verify` full clone.

- `exceptions.patch`: the four hand edits on top of Ruff's safe autofix. Two `# noqa: F401` lines on the swarm_preflight try/except fallback pair, plus the unused `typing` line and `_has_column` removed from `work_connectors/__init__.py`.
- `replay.sh` → `scope-replay.txt`: content-exact replay from base (config, then safe `--fix`, then exceptions.patch). It is identical to the candidate outside this task's plan, evidence, relay and ledger paths (exit 0). All three negative controls exit 1: an extra hunk in an allowed file, an unrelated file, and an extra `ruff.toml` setting. The replay builds the planned config from base and does not copy it. The ledger diff shows only the GH-1881 row, its receipts and events, and the generation bump.
- `redsmoke.sh` → `red-smoke.txt`: red control (one unused import makes `test_ruff_lint` fail and name F401 and the file; restoring it passes) and smokes (main path and `XYZ_HARNESS` fallback path, with a negative run without it).
- `full-gate.txt`: the push-hook full gate on the approved commit (added at publication).
- `provenance.jsonl`: one line per run.
