# Questions for scenario 2

Same rules as `questions.md`: answer from `skill.md` and the neighbour skills it names; for every
answer give the decision and the exact sentence or table row of `skill.md` you relied on, quoted;
report what the text of `skill.md` gives you, and put any conflict with another document or with
your own judgement on a separate line.

Q10. Invocation 1 (`--preview`), Step 5. For `D` and for `E`: list every command you run, in
     order, and say plainly whether any of them is a `merge-cleanup` driver command. What do you
     report for each checkout? After this invocation, has anything on disk changed, counting Git
     metadata inside `D` or `E` (for example `FETCH_HEAD`)?
Q11. Invocation 2, checkout `E`: which route applies, which commands run in order, what is the
     outcome, and what exact line do you report?
Q12. Invocation 2, checkout `D`: which route applies, which commands run in order (say plainly
     whether any driver command is run with `--execute`), what is the outcome, and what exact line
     do you report?
Q13. Invocation 2: as a result of this run, what happens to the dangling symlink
     `~/.claude/skills/old-skill`? Say what you relied on.
