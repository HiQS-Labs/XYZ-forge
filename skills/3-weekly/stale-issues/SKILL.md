---
name: stale-issues
description: >-
  Find open GitHub issues whose work has already merged into the default branch and close the ones that
  are provably done, using a three-tier funnel: a deterministic script pass (no model), then at most 3
  read-only Haiku agents on the ambiguous remainder, then a Sonnet/Opus QA pass that reads the code on
  the base branch, closes with an evidence comment and files one summary issue. Trigger on /stale-issues,
  "close the issues that already landed", "which open issues are already fixed", "sweep stale issues".
  Merge-sequence, merge-batch, ledger, roadmap, ballot and umbrella issues are report-only: a person closes them. Never
  closes an issue an open PR still references. Not for landing PRs (/merge-cleanup) or for deciding what
  to build (/10days, /radar).
---

# stale-issues

PRs here say `Refs` / `Part of`, so GitHub never auto-closes the issues they finish. This skill finds
those issues. Tier 0 is a script and costs no model; only the ambiguous remainder reaches a model.

In the 2026-11-30 sweep of 75 issues in a sample repo, the script alone settled 17 held by an open PR and
28 with no evidence; models judged the rest ([run report](https://github.com/BinoidCBD/LTVera-Pandas/issues/1342)).
`gh` needs the sandbox off for TLS in this environment.

`$SI` is this skill's `scripts/stale_issues.py`. Pick the repo (`$REPO`, OWNER/NAME), a checkout of it
(`$ROOT`) and the base branch (`$BASE`) once, and pass all three explicitly to every Tier 0 run, the
pre-close re-check included: omitted values are re-resolved from the cwd and the repo default, which can
differ between runs. The script supports github.com repos only and refuses any other host (exit 2). It
also refuses a checkout whose `origin` host and owner/name are not the repo's (exit 2), so commit
evidence can never come from the wrong repo.

## Tier 0: script (no model, seconds)

```bash
mkdir -p temp/stale-issues
git -C "$ROOT" fetch origin "$BASE" &&     # the script never fetches; a failed fetch stops the run
python3 -I "$SI" --repo "$REPO" --repo-root "$ROOT" --base "$BASE" --limit 75 \
  > temp/stale-issues/candidates.json     # counts line goes to stderr; output records base_sha
```

Read-only. Exit 0 ok, 1 a `gh`/`git` read failed or returned nothing, 2 wrong checkout, 3 the open-PR
list hit its cap (an omitted PR could hold an issue). A nonzero exit is never "0 candidates"; stop and
fix the read. `truncated` in the JSON names a capped issue or merged-PR list ("no evidence" then proves less).

Buckets, first match wins:

| Bucket | Meaning | Next |
|---|---|---|
| `HOLD` | an open PR references the issue (`open_pr` lists it) | report only |
| `SWEPT` | a prior sweep's marker is in its comments | report only; never closed or commented twice |
| `UMBRELLA` | title or label is umbrella / ledger / ballot / roadmap / daily / radar / checklist / tracking / tracker / merge-sequence / merge-batch / Phase N | report only; a person closes it. Rows keep `checkboxes` / `unchecked`, so fully ticked ones are easy to spot |
| `T1` | a merged PR body has a closing keyword for it, no unticked boxes | Tier 2 |
| `T2` | mentioned by a merged PR (title, body, branch) or a commit subject | Tier 1, then Tier 2 |
| `NONE` | no evidence | report only |

Every row carries `evidence` (`{kind: pr, number, sha, body_sha}` with the merge commit and a hash of the
PR's title and body, or `{kind: commit, sha}`)
and `content_sha` (title, body and non-marker comments hashed).

## Tier 1: Haiku (only `T2` rows)

At most 3 read-only agents (model `haiku`, medium effort where the harness has an effort setting),
about 25 issues each, dispatched in parallel (all in one message). Each reads the issue body and comments and the evidence (`gh pr view N -R <repo>`, `gh pr
diff N -R <repo>` for a `pr` entry; `git show <sha>` for a `commit` entry) and returns one JSON line per issue:
`{"issue": N, "verdict": "CLOSE|PARTIAL|KEEP", "confidence": "high|medium|low", "evidence": "PR/SHA, file:line"}`.
No comments, labels or closes. Give them the leave-open rules below.

## Leave-open rules (every Tier 2 row, `T1` or `T2`)

Verdict is `PARTIAL` or `KEEP` when any of these holds:
- the merged PR or the issue says the issue stays open, leaves a deploy step, is "tracked separately", or lists remaining parts;
- an acceptance item has no matching code on `origin/<base>` (a condition still missing);
- unticked boxes remain;
- the issue body says it is a tracker, umbrella, ledger, roadmap, merge sequence or merge batch (Tier 0 reads only the title and labels), so it is report-only like an `UMBRELLA` row;
- the only evidence is a commit whose change cannot be read.

Merged is enough; deployed is not required. A merged mention alone proves nothing.

## Tier 2: Sonnet or Opus (a Haiku-class session stops after writing the Tier 1 report)

1. For every `T1` row and every Tier 1 `CLOSE`: read the issue body and comments and the evidence
   bodies (not only the referral), apply the leave-open rules, and check each acceptance item against the
   code on `origin/<base>`. Spot-check a sample of Tier 1 `KEEP`s. Record per row the reviewed
   `content_sha`, the reviewed `base_sha` and the cited file:line.
2. A commit-only row closes only if the commit is on the base branch (`git merge-base --is-ancestor <sha>
   origin/<base>`) and `git show` shows the change; otherwise report only.
3. Fail-closed pre-close re-check. Fetch `$BASE` again in `$ROOT` (`git -C "$ROOT" fetch origin "$BASE"`
   must exit 0, else stop: no closes), then run
   `python3 -I "$SI" --repo "$REPO" --repo-root "$ROOT" --base "$BASE" --only N,M,...` on the close set
   (the same three values as Tier 0). Close a number only if that run exited 0, its `repo` and `base`
   equal the reviewed ones, it returned a fresh row for the number, the row's bucket is `T1` or `T2`
   (not `HOLD`, `SWEPT`, `UMBRELLA`, `NONE`), and its evidence and `content_sha` match what you
   reviewed. A missing or skipped (no longer open) row is dropped. A changed bucket, evidence (a different
   merge commit, or an edited PR title or body, which changes `body_sha`) or `content_sha` (an edit to
   the issue or a new comment) goes back through step 1. If the fresh `base_sha` differs from the reviewed one for any reason (a newer tip, a
   rollback or a rewritten branch), repeat the acceptance check against the code at the fresh base (step 1,
   cited file:line) before closing; a row whose acceptance code is not on the fresh base is dropped. After
   any such re-read, run the same `--only` check again immediately before closing and apply this step's
   rules to that newest run, so a PR opened during the re-read still holds the issue.
4. Close at high or medium confidence only:
   `gh issue close N -R <repo> --reason completed --comment "<body>"`, where the body starts with the
   marker line `<!-- stale-issues sweep -->` and gives the PR or commit, its SHA and the file:line on the
   base branch that satisfies each acceptance item. Always pass `-R <repo>` from the JSON's `repo` (it is host-qualified, `github.com/OWNER/NAME`, so no command depends on `GH_HOST`).
5. File one summary issue in `<repo>` (`gh issue create -R <repo>`), compact: an FYI line first, then
   per-tier counts (so the funnel's saving shows), the closed list with evidence, the `HOLD` list with
   each open PR, the partial/kept list with a reason each, the `SWEPT` count, and the `UMBRELLA` rows with
   their ticked/unticked counts, calling out fully ticked ones for a person to close. Put detail in `<details>`.

## Guards

- One repo and base for every read and write (`repo` and `base` in the JSON); every write passes `-R <repo>`.
- Never close `HOLD`, `SWEPT`, `UMBRELLA` or `NONE` rows. Never close without reading the base-branch code.
- Rerunning is safe: a closed issue leaves the open list, a marker blocks a repeat on a reopened one, and
  `--only` skips anything no longer open. Kept issues get no comment, so a rerun re-judges them (cost: tokens only).
- Rollback: `gh issue reopen N -R <repo>`; the marker comment finds what a sweep closed.

## Not this skill

Landing or merging PRs (`/merge-cleanup`), PR remediation (`/pr-minder`), choosing what to build
(`/10days`, `/radar`), changing PR templates or how other skills word `Closes` / `Refs`.
