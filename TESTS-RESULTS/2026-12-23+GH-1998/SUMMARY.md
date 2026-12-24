# Manual verification for #1998

At 701b94a2d7d270fdf1a00ebf81cc18a2d75a2612, the producer followed the link in skills/4-occasional/ate/SKILL.md and ran the four Bash blocks of docs/ATE-CLI-EXAMPLE.md in order in one shell (Python 3.13.15, fresh temporary directory). Only additional command recorded the generated directory for collecting evidence. Exit 0 overall. No external service or real settings data. The temporary cwd in fuzz.jsonl is replaced by <work>.

- Seed 7 generated four cases. Compared ordered cases with matrix.jsonl and confirmed all 12 pairs and four passes. Fixed Python hash ordering keeps generation and execution aligned across processes.
- Seed 0 yielded three argument variants. Two passed. The third used two sample labels. With DEMO_BUG=1 the target returned success, but the wrapper exited 1 because the preview wrote both labels. report.json records the counterexample. Replay matched its signature.
- With the same arguments, the explicit broken run exited 1 and grep found both labels. With the toggle removed, preview exited 0 and cmp confirmed the original bytes including the newline. See walkthrough.txt. This proves the synthetic predicate only.
