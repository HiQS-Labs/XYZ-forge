# GH-1705 existing behavior verification

Candidate 7d75765d47d0f740a05114e226245655e05db798; macOS disposable full clone.
No runtime behavior changed; documentation follows existing update writer.

Manual check reused `DeploySkillsTest` fixtures and CLI helpers from
`test/test_deploy_skills.py`, with alternate HOME and temporary source/collection.
After add, replaced only the fixture receipt digest with 64 zeroes through the
existing fixture helper, then invoked the documented update preview/apply.
Compared receipt digest with source digest; compared independent tree snapshots
(mode, mtime, bytes, link targets) and backup listings before/after.
Results: receipt-only preview/apply passed, payload unchanged, no new backups;
idempotent rerun returned Unchanged. Changing the source SKILL.md to mode 0600
while preserving its bytes made preview report will COPY, without receipt_only;
preview left the payload unchanged. See smoke.json.

An initial probe used the invalid literal `stale-digest`; the existing validator
rejected it (`Invalid skill receipt`). The corrected probe used a valid 64-hex
stale digest. Both are recorded to distinguish bad fixture input from behavior.

Existing regression command:
`python3 -B -m unittest discover -s test -p test_deploy_skills.py -k gh1306`
Result: 1 test passed, no changes to tests. Clone identity unchanged.

Documentation red control: the base SKILL.md still says no supported stale receipt
refresh exists, contradicted by the above successful existing CLI path. Candidate
removes that claim and documents both RECORD and COPY outcomes. No decision gate changed.

Independent final Codex relay QA: Approved, one turn, exit 0. Receipt:
`relay-system/2026-11-29/gh1705-final.codex.md`. Optional pre-existing wording nit
left unchanged to keep the hotfix bounded. Plan QA skipped for simple docs change.
PDDA at review-input revision a39f9d5a2d88: exit 0, 0 errors, 55 existing warnings
(issue-doc-sync, governance and marathon QA). LLM readiness opt-in skipped.
Classifier on final changed paths: route=docs, tier=1, full_required=false.
Final qualification uses the installed pre-push hook in the disposable full clone.

Lessons: NO_ENTRY; existing behavior was verified, but the effect of improved
agent guidance has not been observed in a subsequent repair session.

## Review follow-up

Both CodeRabbit minor findings accepted after source verification. Existing
`validate_state` requires a 64-hex digest before update; manual fixture removal
of the digest produced exit 2 `Invalid skill receipt`, preserving payload.
The recovery text now states that boundary. Source-backed author check verified
missing whole-record handling against inventory/update and left runtime unchanged.
GH-1705 raw_text now uses the same in-progress marker as its structured status;
updated through `roadmap update`, preserving lifecycle and rating. `releases check`
passed with 0 failures and 11 existing migration/target warnings. Initial final
independent review remains applicable to the core change; these minor review
corrections were source-checked and smoke-verified by the author.
