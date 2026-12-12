# GH-1803 manual check (no new suite, GH-831)

Rule under check: Flywheel work directories live beside the maintained primary checkout, are recorded in an inventory,
and are audited for retirement by the GH-1729 closeout audit (the audit decides per path whether to retire or preserve).

- `marker-search.txt`: per-file search for the new rule. Base commit `608f3cb86` returns exit 1 for each of the three skill
  files (red control: the unchanged tree is rejected). The PR head returns exit 0 with the matching spans.
- `anchor-and-walk.txt`: the new heading and the existing GH-1729 closeout heading resolve as anchors, Jog's relative link
  resolves in source and in the flat installed layout, Kickstart's new links are canonical GitHub URLs, the run folder is
  audited just before the landing clone (landing clone last, one order in Flywheel and Kickstart; Kickstart's Transition 1 closeout link is now a canonical URL as well), and the changed text is present on the path a Kickstart run reads: Step 1 (clone placement
  and inventory) -> run folder and capture folder (section 1 Parent step 2, section 6 Step 2) -> Transition 1 (audits the
  whole inventory) -> Step 4b terminal write -> Flywheel closeout (run folder audited just before the landing clone, which stays last, preserved while it holds cited
  evidence, never `rm -rf`).
- Adjacent path read: a held, blocked or unsafe-stopped run. The unchanged closeout opening still says it retires nothing,
  and the inventory only widens the list of recorded paths a verified completion audits.
- `utils/pdda/pdda.sh run`: no errors.

This is a static read: it shows the rule, links and order, not a live retirement. Verdict: pass for the text; no live cleanup was run. These are read-only searches and reads; no clone was mutated.
