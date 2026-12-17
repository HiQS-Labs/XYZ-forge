# GH-1943 · consumer walkthrough

Read from ARCHITECTURE.md through the hourly link, frontmatter and both passes. These are manual instruction traces with controlled inputs, not live worker or provider runs. They check the written decisions, not model compliance or installed discovery.

## Admission

At 674f60fae both `bash -c 'ls -d skills/*/sharpen'` and `grep -q "skills/1-hourly/sharpen/SKILL.md" ARCHITECTURE.md` exited 1. At 5b3b9395c both exited 0. Ruby YAML.safe_load on the frontmatter found name sharpen, /sharpen in the description and a nonempty body. The index points to the file at ARCHITECTURE.md:73.

## Fresh research

Input — `/sharpen Should our team consolidate two events? The approved budget is $900. Quote A is $400 per event. Quote B is $750 plus a mandatory $200 fee.` Treat the supplied quotes and cap as current primary records for this exercise.

Walked lines 24–54 with three read-only Haiku roles in parallel. Evidence favors keeping A at $800 but attendance is unknown. Alternatives suggests B at $750 pending a fee check. Challenges rejects B because of the fee, with no confirmation that a waiver is available. Each has a source, call and verification gap. In pass two I recomputed $950 from the B quote, rejecting the apparent savings. Keep A, $100 under budget. Revisit if a waiver is documented and attendance works. Removing the fee changes the cost ranking. A vote or an unverified $750 comparison fails this check.

## Refresh

Input — `/sharpen Refresh this plan with two Sonnet workers. Keep the skill read-only, fold general research into /recon and skip the index.` Walked lines 40–73. With Sonnet available assign evidence and challenges together, alternatives separately. The first favors preserving code tracing and flags missing discovery. The other proposes reusing /consult to save work. I read skills/1-hourly/recon/SKILL.md:16,157, skills/1-hourly/consult/SKILL.md:11 and skills/README.md:23–27. Recon excludes non-code plans and consult asks the same question, conflicting with complementary research. Keep read-only operation, change the entry point to the separate hourly skill, add the required index row and drop the recon expansion. Revised order is skill, index, then check both. Installed availability remains unknown. No file edits in the scenario.

## Boundaries

- Missing requested Sonnet → report unavailable and stop. Default Haiku unavailable → disclose the actual supported lightweight model. Parallel workers unavailable by default → do all lenses solo and say so. Failed worker → disclose, verify its lens directly where possible and preserve unknowns.
- `/sharpen refresh my plan` without an accessible baseline → ask for the plan before delegation. A plan already in chat is sufficient.
- `/recon map the callers`, `research travel costs` or `fix this typo` → no activation. A request to write changes falls outside this read-only run.
