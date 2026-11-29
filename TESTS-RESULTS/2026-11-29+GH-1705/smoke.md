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
