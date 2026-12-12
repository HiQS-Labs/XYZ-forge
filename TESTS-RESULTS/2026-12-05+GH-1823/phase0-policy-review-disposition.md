# Disposition of consult findings — policy PR (declared sweep), run gh1823 Phase 0

Review receipt: record/consult/policy-sweep-1823-230350/policy-sweep-1823.codex.md
Reviewer: codex (OpenAI family) — different family from the run owner (GLM/Z.ai).
agy was requested in parallel and failed with RESOURCE_EXHAUSTED 429 (individual quota,
resets in ~71h — not retryable inside this run). The brief requires "Codex or agy": codex
satisfies it. The receipt carries the tool's own SINGLE-MODEL banner: one model's read, not
cross-verified.

## Findings and dispositions

1. [Blocker] "A healthy batch can record `findings` on an offline runner" (npm ci runs
   unconditionally in ci-local.sh --fast; a cold cache or registry outage fails the sweep;
   step() continues past a failed prerequisite). — Verified the factual claims: yes,
   `npm ci + acorn-extract` runs in --fast mode, and step() continues after a failed step.
   Two corrections to severity: (a) a failed step still fails the whole run (FAILED[] ->
   exit 1), so there is no false-green path — the worst case is an honest `findings`
   verdict, never a wrong `clean`; (b) the actual sweep runner is the landing tool on this
   machine (per_batch local sweep in a retained clone), not an offline hosted runner. It was
   proven green here: exit 0 in 283.31s with warm npm caches and all six prerequisites
   present (record/sweep-proof.log), 3.2x headroom under the 900s kill. DISPOSITION: no
   change. The sweep_command text is fixed by the granted run brief (acceptance contract);
   review advice cannot rewrite it. Residual availability risk recorded here: if the npm
   registry breaks mid-run, the batch records `findings` honestly via the exit-4 flow.

2. [Should] "Control the fast gate's environment" (PDDA live gh fallback, PDDA_LLM_BIN,
   npm user cache / TMPDIR writes outside the clone). — PDDA_LLM_BIN and npm_config are
   unset in the run environment (verified via env | grep). The proof run shows PDDA issue
   sync fell back to cache with advisory warnings only, exit 0 (record/sweep-proof.log).
   Runtime headroom (283s vs 900s) bounds the slow-lookup concern. npm's user-level cache
   is standard on this machine and outside the tool's blast-radius concern (the sweep clone
   is disposable; nothing writes INTO other checkouts). DISPOSITION: no change; recorded.

3. [Pass] Command fits the launcher (bash -c in a retained clone, 900s timeout,
   process-group kill; exit status drives the verdict; dropping the fixture assertions
   leaves that contract intact). — Noted, no action.

4. [Pass] Keep the ledger leg verbose (drop the >/dev/null) — already the case in the
   proposal; the launcher retains tails (1500/2000 chars). Noted, no action.

## Recommendation disposition

Codex recommended landing only the fixture removal and deferring `--fast` until an
offline-capable runner exists. DECLINED, with reason: the run brief (operator grant,
one-run plan §3 D8 and §9 step 0.3) fixes the sweep command as
`python3 utils/py/releases_app.py check && ./ci-local.sh --fast` on this declared testbed;
the runner is this machine, where the command is proven. The concern is recorded as a
PARKED observation for the operator: a future hosted/`per_batch` deployment of this
policy on a runner without registry access should either pre-warm npm or narrow the sweep.
