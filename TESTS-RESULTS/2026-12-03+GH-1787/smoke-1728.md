# Consumer smoke, adjacent path: PR #1728 read with the new text

Same method as `smoke-1608.md`, on a PR whose Final-QA receipt does cover its head. The point of the
adjacent path is that the rule returns `Valid` where the evidence is fresh and still separates the
claims that are not. Manual walk-through by the executing agent, not a model-driven review.

## The PR

- Title: `Preserve exclusive Jog supervisor lock ownership during initialization and recovery`
- Base `development`; `headRefOid` `00a1e1ad3b4844799bee602629c69a887bba2c0d`; merge commit `990f5bbd684276426ca078056a001733f488af73`; merged 2026-12-01T23:28:19Z.

## Claims

- PR body: "Exact published head `1bc9a261d6724881d5a782026e49efca7d121206` passed `ci-local.sh --fast --base origin/development` and the full macOS pre-push gate."
- Attestation in `relay-system/2026-11-30/gh1671-final3.codex.md` (witness `1728-trailer`): task `RELAY-GH1671-FINAL3`, reviewer codex, `status: Approved`, `reviewed-head: c83a1052d67a68402dc47f01b7000684bb913b6a`, `gate-run: undeclared`, no `driver-gate:` line.

## Checks

| Check | Command | Exit | Witness |
|---|---|---|---|
| Final-QA ancestor | `git merge-base --is-ancestor c83a1052d 00a1e1ad3` | 0 | `1728-final-qa-ancestor` |
| Final-QA freshness | `git diff --quiet c83a1052d 00a1e1ad3 -- . ':(top,exclude)relay-system'` | 0 | `1728-final-qa-fresh` |
| Every path, no exclusion | `git diff --name-only c83a1052d 00a1e1ad3` | 1 path | `1728-final-qa-all-paths` |
| Gate ancestor | `git merge-base --is-ancestor 1bc9a261d 00a1e1ad3` | 0 | `1728-gate-ancestor` |
| Gate freshness | same diff with `1bc9a261d` | 1 | `1728-gate-fresh` |
| Gate self freshness (historical claim) | `git diff --quiet 1bc9a261d 1bc9a261d -- . ':(top,exclude)relay-system'` | 0 | `1728-gate-self-fresh` |
| Gate paths, no exclusion | `git diff --name-only 1bc9a261d 00a1e1ad3` | 0, 94 paths | `1728-gate-all-paths` |
| Commits after the gate | `git log --format='%h %an %s' --date-order 1bc9a261d..00a1e1ad3` | 0, 81 commits | `1728-commits-after-gate` |

The one path after the Final-QA receipt is the Final-QA transcript itself,
`relay-system/2026-11-30/gh1671-final3.codex.md` (+40/−1), which the default exclusion covers.

After the gate revision the PR's own commits `8c72c6956` ("Address lock contention and governance review
findings") and `4e386d6b2` ("Verify distinct Jog lock refusal exits") changed code (witnesses
`1728-nonmerge-commits-in-pr`, `1728-code-paths-after-gate`, `1728-gate-vs-head-pr-own`):

```
3       3       utils/py/jog_run.py
4       5       utils/py/rtl.py
```

(witness `1728-numstat-code-after-gate`). Both commits are descendants of the gate revision, and both
are ancestors of the Final-QA reviewed head `c83a1052d` (four `1728-<sha>-*` witnesses, exit 0).

The 94 paths between the gate revision and the merged head are mostly upstream: `development` was
merged in after the gate, 81 commits in all (witness `1728-commits-after-gate`).

## Claim Validation

| Claim | Source | Verdict | Evidence |
|:---|:---|:---:|:---|
| "Final QA covers the reviewed head" | PR body, attestation | Valid | Receipt `c83a1052d`; head `00a1e1ad3`; ancestor exit 0; freshness exit 0; the one transcript change is listed above; the receipt names revision, stage, reviewer and result |
| "qualifying gate passed", read from the Final-QA trailer | attestation | Unverifiable | `gate-run: undeclared`, no `driver-gate:` line |
| "Exact published head `1bc9a261d` passed `ci-local.sh --fast` and the full macOS pre-push gate" | PR body | Unverifiable | A historical claim naming its own revision: fresh against it (witness `1728-gate-self-fresh`). The body names the revision, the commands and the result, but not who ran them, in which mode or with which skip flags, and links no receipt |
| "that gate covers the merged head `00a1e1ad3`" | PR body, read as head coverage | Unverifiable | No receipt establishes that this gate ran, so there is no run to date against the head. If it ran at `1bc9a261d`, it would be stale: freshness exit 1; PR commits after that revision changed `utils/py/jog_run.py` (+3/−3) and `utils/py/rtl.py` (+4/−5), and `development` was merged in (81 commits). A later gate at the final head is not established by the PR body; it goes under Unknowns |

## Result

Expected: the Final-QA attestation reads `Valid`, with the one transcript change listed, and a gate
claim from its trailer alone reads `Unverifiable`. Observed: the same. The body's own gate claim also
reads `Unverifiable`, both as a historical claim (no actor, mode or skip flags, no receipt linked) and
as head coverage (no receipt shows a run to date). The comparison with the head is kept because it
shows what a gate at `1bc9a261d` would miss; it does not by itself make the claim `Invalid — stale`,
which needs a receipt showing the run was real. One PR carries a fresh Final QA and a gate claim it
cannot establish at once.

## Scope note

No judgement is made about whether the two post-gate commits were safe or whether a later gate ran.
