# GH-1997: six-PR landing batch, 2026-12-23

Base `c8531ce5c4cabf6f65265323cffa4b56658186f4`; candidate `c786493b26f2e2ce18e6b33c6fd6db11df6ed66f`. All runs were in a disposable full clone. Timestamps in `provenance.jsonl` are when each evidence file was saved.

| Order | PR | Local merge | Focused checks |
|---|---|---|---|
| 1 | #1983 | `75ddfecb5` | gh620 28, gh589 39 |
| 2 | #1987 | `9a8121717` | gh257, gh423 8, rendered markers match the six rows |
| 3 | #1989 | `3e6940a7c` | gh534 phase A 46, B 117, C 129 |
| 4 | #1993 | `a3b90ff8b` | gh620 28, gh589 39 |
| 5 | #1996 | `99ddf7c74` | gh620 28, gh589 39 |
| 6 | #2002 | `c786493b2` | gh779 20 |

`releases_app.py check` passed after every merge.

## Full gate

1. `./validate.sh`: exit 1, 407 of 408 (`validate-1-red.log`). `relay-self-sufficiency.sh` makes a live Agy call, which answered 429, quota reached. The push hook, `ci-local.sh`, `ci.yml` and the hosted reconcile skip it by default; `relay-automation/README.md` asks for a live run only when the turn shims, `rtl.py`, `relay-turn-lib.sh` or the fixture change. This batch changes none of them. **No live run was made for this batch.**
2. `RELAY_SELF_SUFFICIENCY_SKIP=1 ./validate.sh`, same commit: exit 0, 408 of 408 (`validate-2-green.log`, `gate-receipt.json`). Parallel, 4 wide. The clone's identity did not change (`identity.txt`).

This is a local self-check, not promotion evidence.

## Ledger

Only `releases.db` and `releases.sql` conflicted (`fold.log`). #1987, #1993, #1996 and #2002 were replayed by merge-cleanup's `resolve_ledger_conflict`. It handed off #1989, because `status_label` has no replay verb, so that PR's one write was repeated with `roadmap update --accepted-start`. Compared with the base: five new rows, one changed (GH-1383), nothing else. Each row matches its PR apart from ids, timestamps and where the rating sits in `raw_text`.
