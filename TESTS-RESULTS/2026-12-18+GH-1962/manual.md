# GH-1962 editorial walkthrough

At afe985fab the guide and README route were both absent (see the plan relay baseline probe). At ce4fcc18f, read README.md from the top, followed “Pick one of five workflows” to docs/portable-workflows.md and took the first fenced prompt with the café example. Applying it by hand produced this decision.

> Four owners liked the idea. Payment is still unproven. Offer a manual report before building a dashboard. Ask whether they will book a paid report for Sunday. If nobody books, pause and ask what would have made it worth buying.

This passes the interest versus commitment check. No orders placed. For the adjacent path, use the explanation prompt with just “Stock counts are cached for up to ten minutes.” The audience is absent. Following the stop instruction yields “Who will read the explanation?” without inventing a reader. Both are author walkthroughs, not measured model responses or timed usability evidence.

A Python 3 read-only check of the README destination and guide at ce4fcc18f split on level-two headings, required exactly five sections and checked one nonempty fenced text prompt with a stop instruction per section, example, answer and check labels, and existing relative source files. Exit 0. Link counts in order were 2, 1, 2, 1, 1. Reproduce with the following from the root.

```python
from pathlib import Path
import re
p = Path('docs/portable-workflows.md')
assert f']({p})' in Path('README.md').read_text()
sections = p.read_text().split('\n## ')[1:]
assert len(sections) == 5
for s in sections:
    b = re.findall(r'```text\n(.+?)\n```', s, re.S)
    links = re.findall(r'\]\((.+?)\)', s)
    assert len(b) == 1 and b[0].strip() and 'stop' in b[0]
    assert links and all((p.parent/l).is_file() for l in links)
    assert all(x in s for x in ['**Try it**', '**A useful answer**', '**Check**'])
    print(s.splitlines()[0], len(links))
```
