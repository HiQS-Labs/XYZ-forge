# Codex plan QA Form 2 clone probes (GH-1694, Round 1 and Round 2)

Both probes were read before running (no network, no credentials, nothing outside the disposable full clone) and run in a
disposable full clone of the task clone at `525c4cd91`, origin set to the canonical URL, on macOS. The rewrite probe applies
the Round 2 correction (`git = src['git']`). Neither probe changes code under test.

| Probe | Observed | Verdict |
|---|---|---|
| `probe-lock.py.txt` (two replacement launches reclaim one stale supervisor lock) | `(0, 'acquired', <pid>)` then `(1, 'acquired', <pid>)`; the assertion that the second launch refuses fails | Reproduced: two launches that both read the same stale numeric PID can both own the lock |
| `probe-rewrite.py.txt` (remote `development` rewound past an already-published admission, then a disjoint push) | `wake rc: 0`, `jog: reconciled wake checkpoint onto moved development ...`, `jog: published primary checkpoint ...`, then `fresh row 9002: None` (the landing clone has 9001 and 9005 but not 9002) | Reproduced: a history rewrite of `development` silently drops an earlier-published row at publication |

Disposition (relay Round 3): both hazards sit outside the recipe's normal path and outside #1694's approved scope (verify
first, build only a gap in the admission-then-wake procedure). They are recorded as recipe preconditions (one named
replacement observer, never two; never force-push or rewrite `development`) and filed as separate issues. No code change here.
