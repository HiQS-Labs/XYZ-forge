# URL identity instruction walks

Source: conveyor Inputs and bounds, Step 1 canonical-origin verification,
Step 3 cross-repo HQ and Step 4 pickup. These are textual walks, not live writes.

- Same repo URL https://github.com/HiQS-Labs/XYZ-forge/issues/1869: resolve
  HiQS-Labs/XYZ-forge + integer 1869; verify live issue and canonical target;
  pickup uses --issue-num 1869 and the full URL as --issue-url. PASS.
- Bare 1869: resolve against verified target origin, then the same flow. PASS.
- Foreign URL https://github.com/OTHER/REPO/issues/1869 while targeting Forge:
  same number does not authorize Forge pickup. Hold for target clarification
  unless OTHER/REPO is within requested scope, in which case Step 3 HQ verifies
  that target before its capture. No local roadmap write. PASS.
- No issue/scope: existing clarification remains before preparation. PASS.

Red control: at 323fd4d3 conveyor names only numeric inputs and has no explicit
URL-to-integer rule or same-number-is-not-repository-proof instruction. A source
read cannot establish either requested URL identity boundary there. Candidate
adds both explicitly. No new executable decision gate; no new tests.
