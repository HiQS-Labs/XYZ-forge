---
gh_issue: 1834
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1834
title: "docs: map the complete factory workflow in README"
status: "Proposed (1-INBOX — not yet active)"
created: 2026-12-05
updated: 2026-12-05
owner: maintainer / docs owner (README front door)
doc_type: documentation
effort: 2
complexity: 2
risk: 1
phases: 1
ratings_provisional: true
goal: "Rewrite the README Flywheel - Beta section as a linked projection of the owning skills covering intake through evaluation, including the R9 viable-PR handoff and receiving-side landing, without duplicating a runbook or claiming unattended operation."
rating: "pri/sev/appeal/effort 55/35/50/85 · calc 225"
rating_ovr:
is_manual_override: false
---

# GH-1834 · README Flywheel section

## Status

| What was just completed | What's next |
|---|---|
| Research receipt and proposed spec written; README Flywheel section gap verified at prepared_commit with present/absent probes; all prospective link targets confirmed to exist. | Parent authors the capture; builder rewrites README.md lines 169-188 per the issue scope; PDDA doc gate plus plan QA and Codex relay QA run on the final commit. |

## Recon Map

Prepared against `origin/development` at `85b517e965002bab422dd7e95579fedb06564024` by a `/10days` prepare-only
sweep. Research receipt: `TESTS-RESULTS/2026-12-05+GH-1851/research/GH-1834.md`.

### Current behavior and boundaries

README.md `## Flywheel - Beta` (lines 169-188) links only flywheel, conveyor, idea, close-the-loop and todo-list. L171-172 folds "landing" into Flywheel itself: `Flywheel connects task intake, queued execution, independent review, landing, and continuation...`. L176-177 compresses execution/review/landing into one unlinked clause: `using Jog, relay review, and merge-cleanup within their existing authority.` Confirmed absent at baseline (grep, 0 matches each): kickstart link, jog link, relay-xyz SKILL link, workhorse/anti-stall/unstuck links, radar link, `viable PR`, `receiving-side|receiver`, `#1400|#1833`, `conveyor refresh`. The Beta limitation lives at L185-188: `**Beta limitation:** two useful tasks advancing end to end without intervention remain unproven.` All link targets a fix needs exist at HEAD: skills/1-hourly/{idea,conveyor,kickstart,relay-xyz,anti-stall,unstuck}/SKILL.md, skills/2-daily/{flywheel,jog,workhorse,close-the-loop,todo-list,merge-cleanup}/SKILL.md, skills/3-weekly/radar/SKILL.md. No open PR touches this section.

## Acceptance

- [ ] README distinguishes preparation, supervision, execution, recovery, viable-PR handoff, receiving-side landing, and evaluation.
- [ ] README links the owning skills and does not become a duplicate runbook.
- [ ] Planned lookahead is not described as shipped behavior and no unattended-operation claim is added.
- [ ] Existing PDDA documentation checks pass on the final commit.
- [ ] Plan QA and final Codex relay QA approve the scoped diff.

## PRS

Ledger selection `rmi-01M94HTNB6M3Y809XWG9FT1SGC` · rated **55/35/50/85** · no override.
Read back from the ledger after pickup. `ratings_provisional: true` keeps this row out of automatic selection until the rating is confirmed.

## Swarm Preflight Contract

```json
{
  "target": {
    "repo": ".",
    "ref": "development"
  },
  "prepared_commit": "85b517e965002bab422dd7e95579fedb06564024",
  "gate": "bash utils/pdda/pdda.sh run",
  "fix_probes": [
    {
      "type": "grep_present",
      "path": "README.md",
      "pattern": "Flywheel connects task intake, queued execution, independent review, landing, and"
    },
    {
      "type": "grep_present",
      "path": "README.md",
      "pattern": "using Jog, relay review, and merge-cleanup within their existing authority"
    },
    {
      "type": "command",
      "cmd": "python3 -I -B -c 'import os, re, sys\nt = open(\"README.md\").read()\nm = re.search(r\"^(#{1,3}) .*Flywheel.*$\", t, re.M)\nif not m:\n    print(\"no Flywheel heading in README.md\")\n    sys.exit(1)\nsection = t[m.end():]\nnxt = re.search(r\"^#{1,%d} \" % len(m.group(1)), section, re.M)\nsection = section[:nxt.start()] if nxt else section\n# definitions may sit anywhere in the document; only the ones the section uses count\ndefs = {k.lower(): v for k, v in re.findall(r\"^\\s*\\[([^\\]]+)\\]:\\s*(\\S+)\", t, re.M)}\ndests = re.findall(r\"\\]\\(\\s*([^\\s)]+)\", section)  # inline links, including a destination on the next line\nfor label, ident in re.findall(r\"\\[([^\\]]+)\\]\\[([^\\]]*)\\]\", section):\n    dests.append(defs.get((ident or label).lower(), \"\"))\nhave = set()\nfor x in dests:\n    x = re.sub(r\"#.*$\", \"\", x).strip(\"<>\")\n    if not x or re.match(r\"[a-z]+://|^mailto:\", x):\n        continue\n    have.add(os.path.normpath(x))  # relative to the directory holding README.md\nneed = [\"skills/1-hourly/idea/SKILL.md\", \"skills/1-hourly/conveyor/SKILL.md\", \"skills/1-hourly/kickstart/SKILL.md\",\n        \"skills/2-daily/flywheel/SKILL.md\", \"skills/2-daily/jog/SKILL.md\", \"skills/1-hourly/relay-xyz/SKILL.md\",\n        \"skills/2-daily/workhorse/SKILL.md\", \"skills/1-hourly/anti-stall/SKILL.md\", \"skills/1-hourly/unstuck/SKILL.md\",\n        \"skills/2-daily/merge-cleanup/SKILL.md\", \"skills/3-weekly/radar/SKILL.md\"]\nmissing = [p for p in need if p not in have or not os.path.isfile(p)]\nprint(\"named skills not linked from the Flywheel section by a resolving link:\", len(missing))\nsys.exit(1 if missing else 0)'",
      "expect_nonzero": true
    }
  ],
  "artifacts": [
    "README.md"
  ],
  "remediation": {
    "source": "issue#1834",
    "criteria": "README Flywheel section distinguishes preparation, supervision, execution, recovery, viable-PR handoff, receiving-side landing and evaluation as links to the owning skills, with lookahead framed as planned and the Beta limitation preserved."
  },
  "lanes": {
    "agy_safe": [
      "README.md"
    ],
    "orchestrator_only": []
  }
}
```

Contract auto-drafted by /10days from the issue and the research receipt. Artifacts and lanes
are not yet operator-verified.

## Effective writable scope (from the preflight dry-run)

Preflight adds covering tests and helpers it infers to the lane's writable paths (`expand_effective_artifacts` in `utils/py/swarm_preflight.py`) and hands them to the builder lane. They are listed here so the full set is visible when artifacts and lanes are verified. This capture does not approve editing them: a lane that needs to change one stops for a contract refresh.

| Lane | Paths |
|---|---|
| Declared, agy_safe | `README.md` |
| Declared, orchestrator_only | none |
| Declared, builder lane | none |
| Added by preflight, not approved | `test/gh267-express-skill.sh` `test/gh293-vendored-guard-drift.sh` `test/gh308-frozen-twin-guard.sh` `test/gh35-test-tiers.sh` `test/gh378-gate-requires-green-suite.sh` `test/gh379-claude-builder-diagnosis.sh` `test/gh384-crash-recovery.sh` `test/gh544-pre-push-gate.sh` `test/gh589-xyz-mini-sync.sh` `test/gh620-skills-army-mini-sync.sh` `test/meter-release.sh` `test/path-integrity.sh` `test/pdda-install-startup-docs.sh` `test/relay-self-sufficiency.sh` `test/relay-turn-timeout.sh` `test/runner-loop.sh` `test/skill-extract.sh` `test/swe-diagram.sh` `test/test_deploy_skills.py` `test/_setup.sh` |

## Phase 1

- [ ] Re-read issue #1834 scope bullets and acceptance block; touch README.md only.
- [ ] Rewrite README.md '## Flywheel - Beta' (lines 169-188) as a linked projection distinguishing preparation (idea, conveyor), supervision (kickstart, flywheel), execution (jog), independent review (relay-xyz), recovery/routing support (workhorse, anti-stall, unstuck), continuation (todo-list, close-the-loop), and evaluation (closeout, radar).
- [ ] Link each workflow to its owning skills/<tier>/<name>/SKILL.md from inside the Flywheel section. The contract's command probe resolves every link destination relative to README.md and checks that each skill the issue names is reached by a link to an existing file: idea, conveyor, kickstart, flywheel, jog, relay-xyz, workhorse, anti-stall, unstuck, merge-cleanup, radar. Baseline reading: 8 of the 11 are not linked. Inline links with or without ./ count, and so do reference-style links whose definitions sit anywhere in the document. Only links used inside the section count. todo-list and close-the-loop may also be linked where the text needs them.
- [ ] State that Conveyor's ready signal is not execution admission and Conveyor refresh handles stale preparation without resetting Jog attempts.
- [ ] Describe the live-repository Flywheel stop at viable PRs plus terminal handoff under #1328 R9, with receiving-side landing owned by a separately authorized receiver via merge-cleanup and exact-head approval.
- [ ] Mark the two-transition lookahead as explicitly planned direction, pointing to #1400/#1833; do not claim shipped behavior and add no unattended-operation claim.
- [ ] Preserve the Beta limitation (two useful tasks advancing end to end without intervention remain unproven).
- [ ] Keep the section a projection of the owning skills, not a duplicate runbook; stay within README.md.
- [ ] Run the gate `bash utils/pdda/pdda.sh run` on the final commit; then plan QA and final Codex relay QA per the acceptance block; disclose any skipped verification.
- [ ] The handoff, lookahead and Beta-limitation wording is not probed; plan QA and the final Codex relay QA judge it (acceptance criteria 3 and 5).

## Merge evidence

- PR #1860 merged 2026-12-06 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
