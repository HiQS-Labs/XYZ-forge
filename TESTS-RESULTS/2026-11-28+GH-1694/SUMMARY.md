# GH-1694 manual checks: Kickstart section 6 "Start and Resume Recipe (OL-17)" (docs only, no suite, GH-831)

Changed: `skills/1-hourly/kickstart/SKILL.md` (new section 6; startup step 2 now builds the queue to a separate file and composes the
run record; the `LANDING_CLONE` pin cite and the exit 4 text corrected). Base `50c426ce2`.

| Check | Observed | Verdict |
|---|---|---|
| `cite-check.py.txt` (`cite-check.log`): every `file:line` cite in section 6, and 24 content anchors | 92 cites in range, 0 out of range; 24 anchors checked, 0 missing | PASS |
| `smoke.log` main path: step 2.2 composed record, `run_record.py validate --require-landing-clone` | `OK v1 landing_clone=... unresolved=0`, rc 0 | PASS |
| `smoke.log` adjacent (resume) path: step 6.3(a) `PARENT_NOTE` then step 8.2 `check-amendments` | rc 2 with `unresolved PARENT_NOTE SWEEP-47`, then after the matching `APPLIED:` rc 0 | PASS |
| `smoke.log` step 6.3 failed run: `GATE: wave-reconcile head <sha> full red` | accepted, record still validates | PASS |
| `smoke.log` step 5.2: `eval "$(exit 3)"` vs plain assignment | eval status 0 (masks), assignment status 3 with 0 bytes | PASS |
| `utils/pdda/pdda.sh run` | no errors, 49 warnings (same count as before the change) | PASS |
| `test/path-integrity.sh`, `test/skill-extract.sh` | 3 pass 0 fail; 4 pass 0 fail | PASS |

No existing suite greps `kickstart/SKILL.md`: `rg -l -i kickstart test` finds only `test/gh280-jog-marathon-adapter.sh`, which copies
`scripts/build_queue.py`, not the skill text, and no file under `skills/1-hourly/kickstart/` changed other than `SKILL.md`.
`utils/ci-route.sh pull_request` on the final diff reports `docs_only=true`, `route=docs`, so `pdda.sh run` is the classified gate.

Not shown: a live run, the real pre-push gate for the checkpoint clone, and a real hosted `wave-reconcile` receipt. The `attempt-start`
exhaustion case (exit 3, no export) is read from `utils/py/gate_receipt.py:360-368`, not forced.
