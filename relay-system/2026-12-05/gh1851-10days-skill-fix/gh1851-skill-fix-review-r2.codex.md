<!-- Round 2 of the independent review of the 10days skill fix (GH-784).
Advisor: Codex CLI 0.172.0 through relay-automation/consult.sh, 2026-12-06 07:24Z to 07:26Z.
Recorded attestation: Model gpt-6.2-astra; Sandbox read-only; reasoning effort medium.
The operator asked for light effort. Round 1 ran at low. For this round the author dropped the explicit effort flag, and the local Codex default took over. That is recorded here as it happened.
Reviewed: the text after round 1, in three local commits on the author's machine (d6d24f68b, 996a176e5, 64b432a89). The branch was rebuilt on `development` before publication, so those commits are not in this history.
As in round 1, the consult wrote no answer file. This is the final message from its transcript, verbatim. The prompt is gh1851-skill-fix-review-r2.PROMPT.txt in this folder. -->

VERDICT: REQUEST CHANGES

**Round‑1 findings** — `SKILL.md` below is `skills/3-weekly/10days/SKILL.md`. `provenance.jsonl` is under `TESTS-RESULTS/2026-12-05+GH-1851/skill-fix/`.

1. **[Pass] Resolved.** `SKILL.md:241` matches the full `issue_url` or `(repo_slug, gh_number)`. The SQL has no repository filter and emits all three fields at `utils/py/releases_app.py:4671–4679`. The `roadmap show` mention only explains its removal.
2. **[Should] Unresolved.** `SKILL.md:325–327` fixes the checked-out-branch fetch and requests JSON, but never compares `freshness.evaluated_ref_commit` with the fetched SHA. Git’s `git-merge(1)` says an already-ahead checkout returns “Already up to date.” Also, preflight resolves the contract’s `target.ref`, which can differ from `$BASE_BRANCH` (`utils/py/swarm_preflight.py:1590–1614`). `provenance.jsonl:5` records fetch exits 0 and 128 in the expected cases, but its successful merge was already up to date.
3. **[Pass] Resolved.** `SKILL.md:355–358` puts the criterion in Acceptance and its reason in `[added]`. Preflight rejects an addition absent from the actual difference at `utils/py/swarm_preflight.py:1071–1075`. It renders the retained checklist into the packet at lines 2087 and 2205. `acc_dropped` counts items beyond the 25-item cap at lines 870–883.
4. **[Pass] Resolved for locator order.** `SKILL.md:48–53` identifies `XYZ_HARNESS` as a harness root. `skills/1-hourly/relay-xyz/find-harness.sh:180–249` checks explicit overrides, caller and main-checkout vendored copies, caller repo, script-relative root, then canonical clones via config or search. A separate target-selection defect remains below.
5. **[Pass] Resolved.** `SKILL.md:232–233` and `:333` route both buckets through freshness and research-adequacy checks. Lines 362–365 keep new prepare-only captures in `1-INBOX`, consistent with `PROJECT/PDDA.md:272` and `:306`. `skills/3-weekly/10days/find-doc.sh:72–89` establishes bucket and contract markers only.
6. **[Pass] Resolved.** `SKILL.md:401–410` gives the working `env` form and narrows the `bash -c` warning. `utils/py/swarm_preflight.py:1850–1878` checks the first non-option shell argument as a file and resolves bare program names on `PATH`. `provenance.jsonl:1` records exit 5 for the quoted command text and exit 0 for `bash -c ./validate.sh`.
7. **[Pass] Resolved.** All six records at `provenance.jsonl:1–6` identify `d6d24f68b` and describe the checkout. Line 6 records the document gate at the reviewed skill revision, exit 0 with 113 warnings. Line 2 sampled one repository slug. The SQL establishes the cross-repository behavior.

**New findings**

| # | Severity | File and line | What is wrong | Evidence |
|---|---|---|---|---|
| 8 | [Should] | `SKILL.md:51–53`, `:473` | An absolute `--project-doc` selects the capture, but a separate harness clone can still run probes against its own tree. Step 6 also switches back to `--gh-issue`, which can select a same-numbered capture in the harness. | `utils/py/swarm_preflight.py:1438–1458` defaults `target_root` to `root` independently of the doc path. Lines 1469–1475 search that root’s `PROJECT/2-WORKING`. Pass the absolute capture and `--target-root "$MARATHON_CLONE"` together in the per-issue invocation. |
| 9 | [Nit] | `SKILL.md:343–345`, `:355–356` | The prose says preflight never sees the issue and that constraints outside Acceptance never reach the builder. Both statements are too broad. | `SKILL.md:351` itself says preflight re-fetches the issue. `utils/py/swarm_preflight.py:2192–2208` also emits contract-derived gate, artifacts, and writable scope. Restrict the claim to acceptance criteria. |

The branch merge base is `1236155ed`. Local `origin/development` has advanced to `e776a2350`, so the two-tip diff includes upstream-only changes. The five-file branch diff preserves auto-fire, required gates, approvals, landing authority, and lane write scope. `SKILL.md:247–251` reserves `grep_absent` for issue-defined wording.

I found no literal personal home path, personal account identifier, or credential in the four added files at HEAD. The historical `gh1851-skill-fix-review.codex.md.transcript:9` and `:16` contain a per-user temporary path and a session ID. `64b432a89` removed the file from HEAD; it remains readable at `d6d24f68b`.

**Recommendation:** Require the evaluated SHA to equal the fetched contract-branch SHA, and bind every preflight invocation to the intended capture and sweep clone.
