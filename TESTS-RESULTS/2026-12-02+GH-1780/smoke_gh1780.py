"""GH-1780 smoke: drive the real merge_cleanup.py CLI against a throwaway primary it creates and removes itself."""
import json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

SCRIPTS = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(SCRIPTS))
import batch_record  # noqa: E402

root = Path(tempfile.mkdtemp(prefix="gh1780-smoke-")).resolve()
assert root.name.startswith("gh1780-smoke-") and str(root).startswith(("/var/", "/private/var/", "/tmp", "/private/tmp"))
try:
    primary = root / "primary"
    primary.mkdir()
    env = {**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null"}
    for cmd in (["init", "-q", "-b", "development"], ["remote", "add", "origin", "https://example.invalid/smoke/repo.git"],
                ["-c", "user.name=s", "-c", "user.email=s@example.invalid", "commit", "-q", "--allow-empty", "-m", "i"]):
        subprocess.run(["git", "-C", str(primary), *cmd], check=True, env=env)
    origin = "https://example.invalid/smoke/repo.git"
    d = batch_record._dir(primary, origin)
    d.mkdir(parents=True, exist_ok=True)

    def rec(name, n, verdict):
        r = {"schema": 1, "repo": origin, "integration": "development", "created": "t", "issue": None,
             "issue_url": "", "issue_error": "",
             "planned": [{"pos": 1, "pr": n, "title": "t", "files": ["z"], "hard": [], "soft": {}}],
             "outcomes": {str(n): {"status": "merged", "merge_oid": "c" * 40, "reconcile": "ok"}},
             "landed_order": [n], "sweep_inputs": {}, "verdict": verdict, "path": str(d / f"{name}.json")}
        batch_record.save(r)
        return Path(r["path"])

    newest = rec("batch-20261102T000000Z-9", 9, None)       # another run's, the newest
    mine = rec("batch-20261101T000000Z-8", 8, None)          # the operator's batch
    done = rec("batch-20261031T000000Z-7", 7, {"value": "clean", "covers": [7], "at": "t", "body": "ok"})
    vf = root / "v.txt"
    vf.write_text("verdict: clean\nran the Small suite in a throwaway clone\n")

    def run(*extra):
        p = subprocess.run([sys.executable, str(SCRIPTS / "merge_cleanup.py"), "--primary", str(primary),
                            "--record-sweep", str(vf), *extra], capture_output=True, text=True, env=env)
        out = (p.stdout + p.stderr).strip().splitlines()
        return p.returncode, [l for l in out if l.strip()][-4:]

    def pending(path):
        return batch_record.qa_pending(json.loads(path.read_text()))

    snap = {p: p.read_text() for p in (newest, mine, done)}
    print("MAIN PATH 1: bare --record-sweep")
    rc, tail = run(); print(" rc", rc, tail)
    assert rc == 2 and {p: p.read_text() for p in snap} == snap
    print("MAIN PATH 2: --batch names the operator's (older) batch")
    rc, tail = run("--batch", "batch-20261101T000000Z-8"); print(" rc", rc, tail)
    assert rc == 0 and not pending(mine) and pending(newest) and done.read_text() == snap[done]
    print("ADJACENT 1: re-record the same batch (now covered)")
    rc, tail = run("--batch", "20261101T000000Z-8"); print(" rc", rc, tail)
    assert rc == 2 and "not QA pending" in " ".join(tail)
    print("ADJACENT 2: unknown id")
    rc, tail = run("--batch", "batch-20990101T000000Z-1"); print(" rc", rc, tail)
    assert rc == 2 and "no merge batch" in " ".join(tail)
    print("ADJACENT 3: id without the batch- prefix names the newest batch")
    rc, tail = run("--batch", "20261102T000000Z-9"); print(" rc", rc, tail)
    assert rc == 0 and not pending(newest)
    print("SMOKE OK")
finally:
    if root.name.startswith("gh1780-smoke-") and root.is_dir():
        shutil.rmtree(root)
