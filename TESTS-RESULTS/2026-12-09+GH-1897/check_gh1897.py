#!/usr/bin/env python3
"""GH-1897 manual check (GH-831: no suite). Usage: check_gh1897.py <dir holding releases_app.py> <pinned releases.db>

Renders the pinned ledger with the given releases_app, re-parses it with that module's sync parser
(parse_roadmap_ledger), and prints row/marker/key agreement, two witnesses and the synthetic inputs.
"""
import importlib.util, sqlite3, sys, tempfile

spec = importlib.util.spec_from_file_location("releases_app", sys.argv[1] + "/releases_app.py")
sys.path.insert(0, sys.argv[1])
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)


def parse(text):
    with tempfile.NamedTemporaryFile("w+", suffix=".md") as f:
        f.write(text)
        f.flush()
        return a.parse_roadmap_ledger(f.name)


db = sqlite3.connect("file:%s?mode=ro&immutable=1" % sys.argv[2], uri=True)
db.row_factory = sqlite3.Row
rows = list(db.execute("SELECT * FROM roadmap_items ORDER BY section, position, global_id"))
rendered = a.roadmap_render(db)
parsed = parse(rendered)
key = lambda e: e["gh_number"] if e["gh_number"] is not None else e["title"]
print("rows=%d parsed=%d" % (len(rows), len(parsed)))
assert len(rows) == len(parsed) > 0
mismatches = sum(bool(r["status_marker"]) and r["status_marker"] != e["status_marker"] for r, e in zip(rows, parsed))
print("marker_disagreements=%d" % mismatches)
print("key_disagreements=%d" % sum(key(r) != key(e) for r, e in zip(rows, parsed)))
for gh in (1861, 1881):
    line = next(l for l in rendered.splitlines() if l.startswith("- **GH-%d " % gh))
    print("GH-%d: %s" % (gh, line[:110]))

examples = [("- **GH-1** \U0001F195 previously \U0001F195", "✅"),
            ("- **GH-1** \U0001F195 formerly \U0001F6A7", "✅"),
            ("- [GH-2](PROJECT/X.md)", "\U0001F6A7"),
            ("- [GH-3] summary", "\U0001F6A7"),
            ("- [GH-4](PROJECT/\U0001F195.md)", "✅"),
            ("- [Guide](PROJECT/guide(v2).md)", "✅"),
            ("- **GH-5** \U0001F195 use \U0001F195flag", "✅"),
            ("\n- **GH-6** \U0001F195 old", "✅"),
            ("- **GH-7** \U0001F195\n    \U0001F195detail", "✅"),
            ("- [Guide](PROJECT/guide(v2(en)).md)", "✅"),
            ("- [Guide [v2]](PROJECT/X.md)", "✅"),
            ("- **GH-8** \U0001F195 see \U0001F195[guide](PROJECT/X.md)", "✅"),
            (r"- [Guide \] v2](PROJECT/X.md)", "✅"),
            ("- **GH-9** \U0001F195 see [guide](PROJECT/a\\)\U0001F195.md)", "✅"),
            ("- **GH-10** \U0001F195 was \U0001F195\U0001F6A7 active", "✅")]
helper = getattr(a, "_roadmap_with_marker", None)
for raw, stored in examples:
    shown = helper(raw, stored) if helper else raw  # base has no helper: it emits raw unchanged
    e = parse("## Ledger\n\n### In progress\n\n" + shown + "\n")[0]
    print("stored=%s -> read=%s title=%s doc=%s | %r" % (stored, e["status_marker"], e["title"], e["doc_path"], shown))
sys.exit(1 if mismatches else 0)  # exit 1 = acceptance 1 fails (the base red control)
