"""GH-1897 final-verification probe: a trailing backslash must not let a link span lines.

Usage: PYTHONPATH=<utils/py under test> python3 check_line_break.py
"""
import sqlite3
import sys
import tempfile

import releases_app as a

db = sqlite3.connect(":memory:")
db.row_factory = sqlite3.Row
db.execute("create table roadmap_items(section,position,global_id,raw_text,gh_number,status_marker)")
bad = 0
for name, eol in (("LF", "\n"), ("CRLF", "\r\n")):
    for ending in ("", "\\"):
        raw = "- **GH-1** [draft](pending" + ending + eol + "  next 🆕 status)"
        db.execute("delete from roadmap_items")
        db.execute("insert into roadmap_items values ('Active',1,'g',?,1,'✅')", (raw,))
        with tempfile.NamedTemporaryFile("w+", encoding="utf-8", newline="") as f:
            f.write(a.roadmap_render(db))
            f.flush()
            entry, = a.parse_roadmap_ledger(f.name)
        ok = entry["status_marker"] == "✅" and "🆕" not in entry["raw_text"]
        bad += not ok
        print(f"{name} backslash={bool(ending)} read={entry['status_marker']} {'ok' if ok else 'FAIL'}")
sys.exit(1 if bad else 0)
