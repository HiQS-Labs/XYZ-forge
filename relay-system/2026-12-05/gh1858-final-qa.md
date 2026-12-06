---
Goal: GH-1858 final implementation QA
Date: 2026-12-05
NEXT: Reviewer
STATUS: Open
---

# Independent final QA, round 1

Reviewer: Claude Opus 5.5, different family from Codex author. Read-only source review; ONLY this relay file may change. No tests in relay worktree. Handback target codex-host; no manual tick changes needed.

Operational envelope: local landing CLI, human confirmation of exact GitHub-linked effect set, existing commit-closer guard preserved, no Markdown parser/new suite/schema. Review the whole diff from 1236155ed, especially:
- PROJECT/2-WORKING/GH-1858-CONFIRM-CLOSERS.md (approved plan, issue #1858 acceptance)
- skills/2-daily/merge-cleanup/scripts/merge_cleanup.py
- skills/2-daily/merge-cleanup/SKILL.md (EVERY edit requires your independently attested review)
- test/gh534_phase_b_tests.py
- TESTS-RESULTS/2026-12-05+GH-1858/verification.md and its receipts/provenance

Acceptance: display ALL body/manual linked closures even with empty commit scan; canonical repository-qualified identities; fail closed; exact --closes union comparison, rejecting missing/extra/different identities. All strategies confirm links; commit authorization stays merge-only and same-repository. Fresh re-read at preview, execute direct/B1, local rung, group decision, final group --check-closers; head pin alone cannot detect body edits. Operator supplies consent; no inference from GitHub output. No merge/hand closure. No new test file/suite/registry. Disclose non-atomic GitHub read/publication window.

Questions: Does each boundary actually enforce this, and preserve old commit-closer protection? Do tests exercise real entry points/publication refusal rather than mock away the guard? Do changes weaken old invariants or add machinery beyond the required small fix? Does SKILL.md accurately describe CLI behavior/confirmation and immediate group re-check? What prevents unchanged base from being reported delivered (red receipt asserts missing specific diagnostic; argparse errors do not count)? Are full #1858 requirements satisfied? Explicitly state whether this PR covers the WHOLE issue #1858 if approved, to support Step 9 closer proof. Grade against stated scope; no speculative infrastructure.

Evidence: existing gh534 file passed 72 tests at dc3966b08, guard/test unchanged since; candidate control at ec657ffba passed. Real read-only #1809 CLI smokes: --closes none refused with canonical set despite empty commit scan; 12,1340 passed. Base replay missing-confirmation assertion went red (later argparse errors separately disclosed). Identity unchanged. Exact approved revision qualification follows approval: ci-local.sh --fast and installed full push hook in separate disposable push clone, same manual attempt context. Do not treat intentionally subsequent qualification as executed now.

CRITICAL PLACEMENT: append the ENTIRE review at physical EOF, AFTER the complete automation block including closing triangle comment. Never insert above it or move it. Preserve existing body and marker bytes; only STATUS/NEXT headers may change. Use ### Round 1 · Reviewer · Claude. Give Verdict: Approved or Changes requested; approval sets STATUS Approved and NEXT Host. Source-backed findings with precise paths/lines and falsifiers; no self-review substitution.

<!-- ▽ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK ▽ -->
▶ TAKE YOUR TURN (claude-reviewer)
<!-- △ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK △ -->
