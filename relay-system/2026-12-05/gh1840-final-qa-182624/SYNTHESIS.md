# GH-1840 final plan QA — consult synthesis (coordinator: claude-a)

Candidate: `d74a355b9` (plan after r4 dispositions). Advisors: A and B (blind; attribution below).

**TLDR.** Both advisors say CHANGES NEEDED and agree the design is sound apart from narrow gaps. All four distinct findings are accurate and cheap to fix, so they are applied. With them applied, the plan counts as QA approved under the operator's recorded deviation.

## Disagree

- **Severity.** A rates its findings as Should; B rates its findings as Blockers. Adjudicated under criterion 1 (claims checked against source): B's three gaps each let a cell reach a Trash move with unshown local work (merge content, remote-only commit) or after an unbound change (mode). They are Blockers. A's live-head acceptance gap is a coverage gap, not a safety hole: Should. Runner-up defect: A under-rates the mode change, even though its own reasoning shows it survives the recheck.
- **Merge commits and remote-tracking refs** were raised only by B, with local probes (`planned patch bytes: 0`; `origin advertises private branch: False` with an allowed remote ref). Confirmed against the plan: the commit walk is `HEAD --not <base>` and patches use `git show`, which prints an empty combined diff for a clean merge. All `refs/remotes/origin/*` were whitelisted, and the scanner skips them (`scan_clones.py:717-718`). Accepted. A's defect: it missed both.
- **Live-head change acceptance case** was raised only by A. Accurate (no A-check moves `H`). Accepted as Should.

## Agree

- Working-file executable-mode changes are neither compared nor bound (`hash-object` hashes bytes only).
- The preview exit codes, the A5 cwd-scoped `MERGE_CLEANUP_GH_BIN` path, the live-head check and the r4 `--no-textconv --no-ext-diff` / `core.fsmonitor=false` guards match the source.
- A8's known baseline failure stays disclosed, not counted as passing.

## Sorted

- **Blocking (applied):**
  1. Bind and compare the working-tree mode.
  2. Make local-only merge commits binding.
  3. Treat a remote-tracking ref as related only when canonical origin can recover it; otherwise it is binding.
- **Worth doing (applied):** A7e moves `H` between presentation and recheck.
- **Skip:** none.

## Attribution (opened after the verdict above)

See `key.json`. A = Codex `gpt-6-astra` (effort high). B = Kimi `kimi-code/k3.1-pro`. B carries a NO-CITATION stamp from the harness, but its findings rest on local probes it quoted, which I re-checked against the plan text.
