#!/usr/bin/env bash
set -euo pipefail
#
# new-relay.sh — scaffold a single-artifact review relay thread (GH-31 Phase 4).
#
# Emits a relay thread the harness can drive: NEXT:/STATUS: header, a "▶ TAKE YOUR TURN" block, a
# Setup that names the artifact under review, ground rules, and an empty Log with the next-turn marker.
#
# Two artifact modes:
#   (default, reference) — the Setup points at .relay-artifacts/<basename>, the read-only path that
#       `relay-drive.sh --artifact-file <source>` seeds into the isolated worktree (GH-31 Phase 2 / #15).
#   --embed              — inline the artifact's bytes in a FENCE-SAFE code block (GH-31 Phase 3): the
#       fence is chosen LONGER than the longest backtick run inside the file, so an artifact that itself
#       contains ```fenced``` markdown can't break out of the block.
#
# Usage:
#   relay-automation/new-relay.sh --title T --reviewer AGENT [--artifact-file P] [--embed]
#       [--producer AGENT] [--round-cap N] [--slug S] [--out PATH | --print]
#
# Exit: 0 ok · 2 usage.

die() { printf 'new-relay: %s\n' "$*" >&2; exit 2; }

TITLE="" REVIEWER="" PRODUCER="claude-a" ARTIFACT="" EMBED=0 ROUND_CAP=4 SLUG="" OUT="" PRINT=0
while (($# > 0)); do
  case "$1" in
    --title) TITLE="${2:-}"; shift 2 ;;
    --reviewer) REVIEWER="${2:-}"; shift 2 ;;
    --producer) PRODUCER="${2:-}"; shift 2 ;;
    --artifact-file) ARTIFACT="${2:-}"; shift 2 ;;
    --embed) EMBED=1; shift ;;
    --round-cap) ROUND_CAP="${2:-}"; shift 2 ;;
    --slug) SLUG="${2:-}"; shift 2 ;;
    --out) OUT="${2:-}"; shift 2 ;;
    --print) PRINT=1; shift ;;
    --help) sed -n '2,30p' "$0"; exit 0 ;;
    *) die "unknown argument: $1" ;;
  esac
done
[[ -n "$TITLE" ]]    || { die "--title is required"; }
[[ -n "$REVIEWER" ]] || { die "--reviewer is required"; }
(( EMBED == 0 )) || [[ -n "$ARTIFACT" ]] || die "--embed requires --artifact-file"
# --embed reads the file now, so it must exist. Reference mode only records the path (the artifact
# may not exist yet — relay-drive seeds it at turn time), so it is NOT required to exist at scaffold.
(( EMBED == 0 )) || [[ -f "$ARTIFACT" ]] || die "artifact file not found (required for --embed): $ARTIFACT"

# Fence longer than the longest backtick run inside <file>, min 3 (GH-31 Phase 3 — fence-collision safe).
fence_for() {
  local f="$1" longest=0
  longest="$(grep -oE '`+' "$f" 2>/dev/null | awk '{ if (length>m) m=length } END { print m+0 }' || true)"
  [[ -n "$longest" ]] || longest=0
  local n=$((longest + 1)); (( n < 3 )) && n=3
  printf '%*s' "$n" '' | tr ' ' '`'
}

slugify() { printf '%s' "$1" | tr '[:upper:]' '[:lower:]' | tr -cs 'a-z0-9' '-' | sed 's/^-//; s/-$//'; }
[[ -n "$SLUG" ]] || SLUG="$(slugify "$TITLE")"
TODAY="$(date +%F)"

art_base=""; [[ -n "$ARTIFACT" ]] && art_base="$(basename "$ARTIFACT")"

emit() {
  cat <<EOF
# RELAY · $TITLE
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on $TODAY.
-->

NEXT: Reviewer
STATUS: Open
ROUND: 1 / $ROUND_CAP

## ▶ TAKE YOUR TURN — read this first (works for ANY agent: Claude, Codex, agy)
1. **Read this whole file** (header, Setup, Ground rules, every block in the Log).
2. **Check it's your turn:** \`NEXT\` (top) names the role to act. Confirm you are bound to it and the
   last Log block isn't already yours. If not → STOP and reply "wrong window — nudge the <other> window."
3. **Do your role's work** on the artifact named in Setup:
   - **Reviewer:** review vs the Definition of Done → graded findings
     (\`[Blocker]\`/\`[Should]\`/\`[Nit]\`/\`[Pass]\`), each with a concrete fix → set a **VERDICT**
     (exactly PASS, FAIL, or PARKED) and a **Basis** (explanation). **Review the whole file, not just the diff** (GH-268), except the restricted fourth review under the Final verification allowance in the relay skill:
     a beta test had this loop reach \`Approved\` in two rounds while an independent audit of the same
     branch found 20 issues (1 critical, 4 high) — every one of them in the pre-existing code the
     change sat on, which nobody had read. Pre-existing defects in a file you are touching are IN
     SCOPE; if you find none, say so explicitly rather than leaving it unstated.
     **Declare it: every review block must contain a literal \`swept file: yes\` or \`swept file: no\`
     line.** Without it a reviewer that skipped the sweep is indistinguishable in the transcript from
     one that did it and found nothing — which is how the original 20 issues stayed invisible.
     Any \`[Pass]\` or "verified"/"confirmed" finding MUST
     carry a quoted span or a \`file:line\` citation — an uncited one is mechanically downgraded to
     \`[Unverified — no citation]\` (GH-173 B3). Do **not** edit the artifact; only append findings here.
     **A finding that asks for a behaviour change is a generalization unless you can paste the concrete
     input — a row, a value, a \`file:line\` — that fails under the current code** (GH-681: the gh673
     final QA relay generalized one late-error observation into "or a later invalid identity", the
     Producer implemented it, the same seat \`[Pass]\`ed it next round, and one historical NULL-URL
     ledger row then blanked every issue). Every \`[Blocker]\` or \`[Should]\` requesting a behaviour
     change MUST carry \`Observed input:\`, \`Affected scope:\` (the input predicate the change would govern),
     and \`Falsifier:\` (the fixture or data that would show the change unnecessary or wrong, and its expected
     result). \`Observed input:\` accepts two strict, non-speculative forms:
     (1) **Form 1 (observed failure or artifact contradiction):** a failing probe/gate output, or a concrete
     \`fileA:line\` vs \`fileB:line\` contradiction (e.g. IAM SA mismatch, inverted test, sibling guard omission);
     (2) **Form 2 (unrunnable runtime hazard trace):** permitted ONLY when reproduction requires an external
     service, multi-process concurrency, or a browser/container runtime forbidden in the relay worktree —
     must supply a hop-by-hop \`file:line\` trace plus an exact \`Clone probe:\` command/script for the Producer's
     disposable full clone. Default severity for an unexecuted Form 2 hazard is \`[Should]\`.
     A \`[Blocker]\` must cite an observed failure (Form 1); an unexecuted Form 2 hazard stays \`[Should]\`
     until a probe reproduces it, and remains pending probe verification until the Producer runs
     \`Clone probe:\` in a disposable full clone.
     A finding from an earlier round stays open, and the verdict stays failing, until new evidence closes it.
     This includes earlier [Nit] findings; only a newly raised [Nit] with VERDICT: PASS on STATUS: Approved remains optional.
     This is a protocol rule, not a mechanical check —
     the Producer may disposition a request lacking Form 1 evidence and lacking a complete Form 2 trace + \`Clone probe:\` as \`Declined — unproven generalization\`.
     When re-reviewing remediation changes (rounds 2+), also apply \`review-code-xyz\` Phase 2 §4 (resolve from repo root: \`skills/2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage\`): ask what new behavior the fix introduced and which named test (or target-repo equivalent under GH-831) covers it, flag folded coverage and any \`"0 net-new tests"\` outcome where no test named for that behavior turns red under mutation (wherever target-repo test policy permits/requires named tests), and verify Producer-supplied red-control evidence without running forbidden suites inside a driven relay worktree.
   - **Producer:** log a disposition for every open finding (Implemented / Modified / Declined + why,
     including \`Declined — unproven generalization\` for a behaviour-change request lacking Form 1 evidence and
     lacking a complete Form 2 trace + \`Observed input:\` / \`Affected scope:\` / \`Falsifier:\` / \`Clone probe:\`).
     For every Form 2 \`Clone probe:\` finding, read the probe before running it — refuse any probe that reaches
     the network, credentials, or paths outside the disposable clone and record the refusal as
     \`[Unverified — clone probe failed/unavailable]\` — then execute safe probes in a disposable full clone and
     record one of three outcomes: (a) Reproduced → fix and paste failing-before / passing-after probe output;
     (b) Falsified → \`Declined — falsified by clone probe: <cmd → exit + output>\`; (c) Errored, refused, or
     environment unavailable → keep the finding OPEN (\`[Unverified — clone probe failed/unavailable]\`, blocking
     \`STATUS: Approved\` until re-run cleanly or escalated/parked). Make approved changes, then add new work.
4. **Append ONE block** at the very bottom, directly **above** the marker line. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
   Reviewer headings may be \`### Reviewer · Round N\`, \`### Round N · Reviewer · <agent>\`, \`### Reviewer (<agent>)\` (optionally followed by \`— rN\`), or \`### Reviewer — Round N\` (optionally followed by \`(<agent>)\`); follow the heading with a non-empty review body.
5. **Update the header:** flip \`NEXT\`; set \`STATUS\` (\`Approved\` closes — Reviewer only; else \`Open\`);
   the Producer bumps \`ROUND\` when opening a new cycle. If the max \`ROUND\` ends without \`Approved\`,
   set \`STATUS: Escalated\`.
6. **Manual relay: commit only the relay file** (\`relay($SLUG): <role> r<N>\`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
EOF

  if (( EMBED )); then
    local fence; fence="$(fence_for "$ARTIFACT")"
    cat <<EOF
- Artifact under review: **$art_base** (embedded below — read it here).
- Reviewer: $REVIEWER   ·   Producer: $PRODUCER
- Started: $TODAY

### Artifact — $art_base
$fence
$(cat "$ARTIFACT")
$fence
EOF
  elif [[ -n "$ARTIFACT" ]]; then
    cat <<EOF
- Artifact under review: **.relay-artifacts/$art_base** — the read-only path that
  \`relay-drive.sh --artifact-file $ARTIFACT\` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: $REVIEWER   ·   Producer: $PRODUCER
- Started: $TODAY
EOF
  else
    cat <<EOF
- Artifact under review: _<fill in the repo-relative path(s) the turn reviews>_
- Reviewer: $REVIEWER   ·   Producer: $PRODUCER
- Started: $TODAY
EOF
  fi

  cat <<EOF
- Definition of Done: _<fill in the acceptance criteria the Reviewer grades against>_

## Ground rules
For a host-supervised three-review budget, the canonical **Final verification allowance** in the
relay skill permits one restricted fourth review. The host first appends a same-thread consumed
allowance packet pinning the candidate and outstanding findings/dispositions/evidence. That packet
overrides the full-sweep and max-round rules for this turn: verify those fixes, directly caused
regressions, and policy-appropriate named-test/red-control coverage for new behavior introduced by
those fixes per \`skills/2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage\`;
declare \`swept file: no\` with the scope reason. A serious newly noticed defect
still blocks approval. Third-review changes requested hands back Open for the host decision;
unresolved fourth sets Escalated and stops. Failures do not qualify or replenish the allowance.
No fifth review or reset through another thread/token/invocation; do not stack factory extensions.

1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if \`NEXT\` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
EOF
}

if (( PRINT )); then
  emit
  exit 0
fi

# GH-30 Phase 3: when XYZ_ARCHIVE_ROOT is set, default the thread location through the transcript-root
# resolver so a scaffolded thread lands in the archive ($XYZ_ARCHIVE_ROOT/relay-system/<slug>/…) — the
# same redirect the other transcript writers already honor (Phase 2). Unset var → byte-for-byte the
# prior relative "relay-system/$TODAY/$SLUG.md" default (kept so the default path stays cwd-relative).
# An explicit --out still wins (resolver not consulted). The resolver fails loud on a set-but-invalid
# archive, so a bad var never silently writes into the cwd.
if [[ -z "$OUT" ]]; then
  if [[ -n "${XYZ_ARCHIVE_ROOT:-}" ]]; then
    # shellcheck source=relay-turn-lib.sh
    source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/relay-turn-lib.sh"
    _nr_root="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
    _nr_base="$(rtl_transcript_root "$_nr_root")" || exit 1
    OUT="$_nr_base/$TODAY/$SLUG.md"
  else
    OUT="relay-system/$TODAY/$SLUG.md"
  fi
fi
mkdir -p "$(dirname "$OUT")"
emit >"$OUT"
printf 'new-relay: wrote %s (NEXT: Reviewer, reviewer=%s%s)\n' "$OUT" "$REVIEWER" "$( ((EMBED)) && printf ', embedded' || true )" >&2
printf '%s\n' "$OUT"
