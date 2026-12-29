"""GH-2011 manual check, recorded evidence (not a registered suite; GH-831).

usage: manual_check.py SCRIPTS_DIR REAL_REPO [--red-controls]
Runs one set of scripts (old or new) against throwaway repositories and a throwaway collection.
Prints one line per observation. It asserts nothing: the reader compares the old and new output.
"""
import json, os, pathlib, shutil, subprocess, sys, tempfile, unicodedata, zipfile

sys.dont_write_bytecode = True
scripts, real = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
work = pathlib.Path(tempfile.mkdtemp(prefix="gh2011-")).resolve()
env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k != "XYZ_FORGE_ROOT"}
env.update(HOME=str(work / "home"), PYTHONDONTWRITEBYTECODE="1", GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1")
(work / "home").mkdir()
root, app = work / "collection", work / "app"


def sh(*a, cwd=None):
    return subprocess.run([str(x) for x in a], cwd=cwd, env=env, text=True, capture_output=True)


def git(repo, *a):
    r = sh("git", "-c", "user.name=f", "-c", "user.email=f@example.invalid", "-c", "protocol.file.allow=always", "-C", repo, *a)
    assert r.returncode == 0, r.stderr
    return r.stdout


def cli(*a, sync=False):
    return sh(sys.executable, "-B", manager / "scripts" / ("sync.py" if sync else "intake.py"), "--root", root, *a)


def clean(text):
    return text.replace(str(real), "<real>").replace(str(work), "<work>").strip()


def show(label, r, extra=""):
    lines = [l for l in clean(r.stderr).splitlines() if "WARN" not in l]
    print(f"{label}: exit={r.returncode} {extra}| {lines[0] if lines else clean(r.stdout).splitlines()[0] if r.stdout.strip() else ''}")


def repo(folder, name, files=None, links=None):
    path = work / folder
    path.mkdir(parents=True)
    git(path, "init", "-q")
    (path / "SKILL.md").write_text(f"---\nname: {name}\ndescription: Fixture.\n---\nbody\n")
    for rel, text in (files or {}).items():
        (path / rel).parent.mkdir(parents=True, exist_ok=True)
        (path / rel).write_text(text)
    for rel, target in (links or {}).items():
        (path / rel).symlink_to(target)
    git(path, "add", "."); git(path, "commit", "-qm", "one")
    return path


def listing(path):
    return sorted(p.relative_to(path).as_posix() for p in path.rglob("*") if p.is_symlink() or not p.is_dir()) if path.exists() else None


def digest(name):
    return json.loads(cli("list").stdout)["skills"].get(name, {}).get("digest", "absent")


# the manager is an ordinary nested skill, copied from the scripts under test
manager = work / "forge" / "skills" / "skills-army-hq"
shutil.copytree(scripts.parent, manager, ignore=shutil.ignore_patterns("__pycache__"))
git(work / "forge", "init", "-q"); git(work / "forge", "add", "."); git(work / "forge", "commit", "-qm", "m")
show("init", cli("--apply", "init"))
print("== 1 real repository")
show("preview add", cli("add", real), f"collection has it: {(root / 'wp-plugin-updates').exists()} ")
show("apply add", cli("--apply", "add", real))
tracked = sorted(x for x in sh("git", "-C", real, "ls-files", "-z").stdout.split("\0") if x)
copied = listing(root / "wp-plugin-updates")
print("copied files == tracked files:", copied == tracked, len(tracked), "tracked")
r = cli("list"); d = json.loads(r.stdout)
rec = d["receipts"].get("wp-plugin-updates", {})
print("receipt:", {k: clean(str(rec.get(k))) for k in ("source", "repository", "dirty")}, "digest matches:", bool(rec) and rec["digest"] == d["skills"]["wp-plugin-updates"]["digest"])
print("status line:", [clean(l)[:150] for l in r.stderr.splitlines() if l.startswith("wp-plugin-updates")])
r = cli("--status", sync=True); print("sync --status line:", [clean(l)[:150] for l in r.stderr.splitlines() if l.startswith("wp-plugin-updates")])
show("update, no change", cli("--apply", "update", "wp-plugin-updates"), clean(cli("update", "wp-plugin-updates").stdout)[:40] + " ")

print("== 2 fixture top with private and stray files")
top = repo("some-clone", "top-skill", {".gitignore": "cfg/\n*.log\nsecret.yaml\n", "refs/a.md": "a", "run.sh": "echo 1\n", "a\nb": "tracked"}, {"ok-link": "refs/a.md"})
(top / "run.sh").chmod(0o755); git(top, "commit", "-qam", "mode")
for rel in ("cfg/site.yaml", "secret.yaml", "refs/deep.log", "stray.md", "refs/new/x.md", "a\rb", unicodedata.normalize("NFD", "caf\u00e9.log")):
    (top / rel).parent.mkdir(parents=True, exist_ok=True); (top / rel).write_text("PRIVATE")
(top / "empty").mkdir(); (top / "embedded").mkdir(); git(top / "embedded", "init", "-q"); (top / "embedded" / "f").write_text("PRIVATE")
r = cli("--apply", "add", top); print("exit", r.returncode); print("stderr:", [l for l in clean(r.stderr).splitlines()][:1])
print("copied:", listing(root / "top-skill"))
print("PRIVATE bytes in copy:", [p.name for p in root.joinpath("top-skill").rglob("*") if p.is_file() and "PRIVATE" in p.read_text()])
print("folders in copy:", sorted(p.name for p in root.joinpath("top-skill").rglob("*") if p.is_dir()))
state = lambda: json.loads(cli("list").stdout)["receipts"].get("top-skill", {}).get("dirty")
print("dirty with only untracked files:", state())
(top / "run.sh").write_text("echo 2\n")
r = cli("--apply", "update", "top-skill"); got = root / "top-skill" / "run.sh"
print("tracked edit, update: exit", r.returncode, "new bytes:", got.exists() and got.read_text() == "echo 2\n",
      "mode:", oct(got.stat().st_mode & 0o777) if got.exists() else None, "backup:", len(list((root / "backups").glob("top-skill-*.zip"))) if (root / "backups").exists() else 0,
      "dirty:", state())
for z in sorted((root / "backups").glob("top-skill-*.zip")) if (root / "backups").exists() else []:
    print("ZIP run.sh:", zipfile.ZipFile(z).read("top-skill/run.sh"))
tidy = repo("tidy-clone", "tidy", {"a.txt": "1"}); cli("--apply", "add", tidy)
tidy_dirty = lambda: json.loads(cli("list").stdout)["receipts"].get("tidy", {}).get("dirty")
before = tidy_dirty(); (tidy / "a.txt").write_text("2"); cli("--apply", "update", "tidy"); print("clean copy dirty:", before, "-> after a tracked edit:", tidy_dirty())

print("== 3 clone folder already named like the skill; linked worktree")
same = repo("x/same-name", "same-name"); show("add", cli("--apply", "add", same)); print("copied:", listing(root / "same-name"))
wt = repo("wt-main", "wt-skill"); git(wt, "worktree", "add", "-q", work / "wt-linked"); show("worktree add", cli("--apply", "add", work / "wt-linked")); print("copied:", listing(root / "wt-skill"))

print("== 4 nested skill keeps its rule and digest")
os.umask(0o022)
nested = repo("many", "ignored-top", {"skills/nested/SKILL.md": "---\nname: nested\ndescription: Fixture.\n---\n", "skills/nested/a/b.txt": "b"}) / "skills" / "nested"
(nested / "untracked.txt").write_text("copied today, see GH-1500")
show("add", cli("--apply", "add", nested)); print("copied:", listing(root / "nested"), "digest:", digest("nested"))

fixed = {"README.md": "r\n", "scripts/intake.py": "i\n", "scripts/sync.py": "s\n", "scripts/LICENSE": "nested\n", ".gitignore": "x\n",
         "LICENSE": "x\n", "LICENSE-COMMERCIAL.md": "x\n", ".xyz-forge-revision": "source_repo=XYZ-forge\n",
         "MANIFEST.txt": "README.md\nSKILL.md\nscripts/intake.py\nscripts/sync.py\n"}
probe = ("import sys; sys.dont_write_bytecode=True; sys.path.insert(0, sys.argv[1]); import intake; "
         "r = intake.source_record(sys.argv[2]); print(r[1]['digest'], sorted(r[2]))")
mini = repo("some-mini", "fixed-mini", fixed)
show("clean projection (compatibility control)", sh(sys.executable, "-B", "-c", probe, manager / "scripts", mini))
(mini / "targets.json").write_text("PRIVATE")
show("projection with a stray file", sh(sys.executable, "-B", "-c", probe, manager / "scripts", mini))
cli("--apply", "add", mini); print("   copied:", listing(root / "fixed-mini"))
(mini / "MANIFEST.txt").write_text("README.md\n"); show("projection with a bad manifest", cli("add", mini))

print("== 4b init")


def projection(folder, tracked=lambda rel: True):
    """The manager under test laid out as the published child repository."""
    path = work / folder; shutil.copytree(manager, path)
    (path / ".xyz-forge-revision").write_text("source_repo=XYZ-forge\n"); (path / "MANIFEST.txt").write_text(fixed["MANIFEST.txt"])
    git(path, "init", "-q"); git(path, "add", *[r for r in listing(path) if not r.startswith(".git/") and tracked(r)]); git(path, "commit", "-qm", "m")
    return path


def init(source, target):
    return sh(sys.executable, "-B", source / "scripts" / "intake.py", "--root", work / target, "--apply", "init")


for label, source in (("clean projection clone", projection("p1")), ("stray file", projection("p2")),
                      ("untracked scripts/sync.py", projection("p3", lambda rel: rel != "scripts/sync.py")),
                      ("projection clone named like the skill", projection("named/skills-army-hq"))):
    if label == "stray file":
        (source / "targets.json").write_text("PRIVATE")
    out = "c-" + label.replace("/", "-"); show(label, init(source, out))
    got = listing(work / out / "skills-army-hq")
    print("   created:", (work / out).exists(), "stray:", got and "targets.json" in got, ".git:", (work / out / "skills-army-hq" / ".git").exists(),
          "entries resolve:", [(work / out / n).is_file() for n in ("intake.py", "sync.py")])
for label, both in (("sync.py absent", False), ("both scripts", True)):
    other = projection("renamed-" + str(both)); [(other / n).unlink() for n in (".xyz-forge-revision", "MANIFEST.txt")]
    (other / "SKILL.md").write_text("---\nname: renamed\ndescription: M\n---\n")
    if not both: (other / "scripts" / "sync.py").unlink()
    git(other, "commit", "-qam", "renamed"); preview = sh(sys.executable, "-B", other / "scripts" / "intake.py", "--root", work / "c-ren", "init")
    show(f"declared name differs, {label}, preview", preview); show("   apply", init(other, f"c-ren-{both}"), f"created: {(work / f'c-ren-{both}').exists()} entries resolve: {[(work / f'c-ren-{both}' / n).is_file() for n in ('intake.py', 'sync.py')]} ")
own = projection("any-folder"); [(own / n).unlink() for n in (".xyz-forge-revision", "MANIFEST.txt")]; git(own, "commit", "-qam", "own")
show("declared name right, other folder name, plain repository", init(own, "c-own"), f"entries resolve: {[(work / 'c-own' / n).is_file() for n in ('intake.py', 'sync.py')]} ")
print("   report on init:", [clean(l) for l in init(work / "p2", "c-report").stderr.splitlines() if "NOT copied" in l])
print("== 4c update the installed manager from a projection clone")
def manager_state():
    return (json.loads(cli("list").stdout or "{}").get("skills", {}).get("skills-army-hq", {}).get("digest", "broken")[:12], [(root / n).is_file() for n in ("intake.py", "sync.py")])
print("before:", manager_state()); p4 = projection("p4", lambda rel: rel != "scripts/intake.py")
for label, source in (("sync.py untracked", work / "p3"), ("intake.py untracked", p4)):
    (source / "README.md").write_text(label); show(f"update, {label}, preview", cli("update", "skills-army-hq", "--source", source))
    show(f"update, {label}, apply", cli("--apply", "update", "skills-army-hq", "--source", source)); print("   manager:", manager_state())
    if manager_state()[0] == "broken":
        print("   manager is broken; restoring it by hand to go on"); shutil.copytree(manager / "scripts", root / "skills-army-hq" / "scripts", dirs_exist_ok=True)
git(work / "p3", "add", "scripts/sync.py"); show("update, script tracked again", cli("--apply", "update", "skills-army-hq", "--source", work / "p3")); print("   manager:", manager_state())
plain_top = projection("plain-manager"); [(plain_top / n).unlink() for n in (".xyz-forge-revision", "MANIFEST.txt")]; git(plain_top, "commit", "-qam", "plain")
for kind, source in (("projection", work / "p3"), ("plain repository", plain_top), ("nested folder", manager)):
    for n in ("intake.py", "sync.py"):
        (source / "README.md").write_text(f"{kind} {n}"); gone = source / "scripts" / n; saved = gone.read_bytes(); runner = root / "skills-army-hq" / "scripts" / "intake.py"
        call = lambda *a: sh(sys.executable, "-B", runner, "--root", root, *a)
        state_of = lambda: (json.loads(call("list").stdout or "{}").get("skills", {}).get("skills-army-hq", {}).get("digest", "broken")[:12], [(root / x).is_file() for x in ("intake.py", "sync.py")])
        held = state_of(); gone.unlink(); keep = work / "keep"; shutil.copytree(root, keep, symlinks=True)
        show(f"update, {kind}, {n} deleted, preview", call("update", "skills-army-hq", "--source", source)); show("   apply", call("--apply", "update", "skills-army-hq", "--source", source))
        print("   manager unchanged:", state_of() == held)
        if state_of() != held: shutil.rmtree(root); shutil.copytree(keep, root, symlinks=True)
        shutil.rmtree(keep); gone.write_bytes(saved); show("   restored, apply", call("--apply", "update", "skills-army-hq", "--source", source)); print("   manager works:", state_of()[0] != "broken", state_of()[1])
nogit = work / "nogit" / "skills-army-hq"; shutil.copytree(manager, nogit); show("no Git, name matches", init(nogit, "c-n1"))
archive = work / "nogit" / "mini-main"; shutil.copytree(work / "p1", archive, ignore=shutil.ignore_patterns(".git")); show("no Git, projection archive", init(archive, "c-n2"))

print("== 5 refusals at a repository top (preview, then apply leaves nothing)")
for label, target in (("absolute", str(work / "home")), ("external", "../some-clone"), ("dangling", "missing"), ("cyclic", ".")):
    bad = repo(f"bad-{label}", f"bad-{label}", links={"l": target})
    show(label, cli("add", bad)); r = cli("--apply", "add", bad); print("   apply exit", r.returncode, "copied:", (root / f"bad-{label}").exists())
nomd = repo("no-md", "no-md", {"a": "a"}); git(nomd, "rm", "-q", "--cached", "SKILL.md"); git(nomd, "commit", "-qm", "x"); show("untracked SKILL.md", cli("add", nomd))
sub = repo("has-sub", "has-sub"); git(sub, "submodule", "add", "-q", same, "s"); git(sub, "commit", "-qm", "s"); show("submodule", cli("add", sub))
lk = repo("link-out", "link-out", {".gitignore": "priv\n"}); (lk / "priv").write_text("p"); (lk / "l").symlink_to("priv"); git(lk, "add", "l"); git(lk, "commit", "-qm", "l"); show("link to ignored file", cli("add", lk))
hop = repo("link-hop", "link-hop", {".gitignore": "mid\n", "a": "a"}); (hop / "mid").symlink_to("a"); (hop / "l").symlink_to("mid"); git(hop, "add", "l"); git(hop, "commit", "-qm", "l"); show("link through an ignored link", cli("add", hop))
via = repo("link-via", "link-via", {".gitignore": "skip/\n", "keep": "k", "sub/x": "x"}); (via / "skip").mkdir(); (via / "sub" / "l").symlink_to("../skip/../keep"); git(via, "add", "sub/l"); git(via, "commit", "-qm", "l"); show("link through an ignored folder", cli("add", via))
ok = repo("link-ok", "link-ok", {"skip/y": "y", "keep": "k", "sub/x": "x"}, {"sub/l": "../skip/../keep"}); show("same link, folder tracked", cli("--apply", "add", ok), f"copied link: {(root / 'link-ok/sub/l').is_symlink()} ")
back = repo("link-back", "back-skill", {"keep": "k"}, {"l": "../link-back/keep"}); show("link that leaves the clone folder and returns", cli("add", back))
def aliased(folder, ignore):
    path = repo(folder, folder, {".gitignore": ignore, "real/keep": "k", "real/other": "o"}, {"alias": "real"}); (path / "real" / "skip").mkdir(); (path / "real" / "skip" / "y").write_text("y")
    (path / "l").symlink_to("alias/skip/../keep"); git(path, "add", "."); git(path, "commit", "-qm", "l"); return path
al = aliased("link-alias", "real/skip/\n"); show("link through an alias and an ignored folder, preview", cli("add", al)); show("   apply", cli("--apply", "add", al), f"copied: {(root / 'link-alias').exists()} ")
al2 = aliased("link-alias-ok", "none\n"); show("same link, folder tracked", cli("--apply", "add", al2), f"copied link: {(root / 'link-alias-ok/l').is_file()} ")
plain = work / "no-git-mismatch"; shutil.copytree(manager, plain); show("mismatched folder, no Git", sh(sys.executable, "-B", plain / "scripts" / "intake.py", "--root", work / "c2", "init"))
mis = work / "many" / "skills" / "wrong"; shutil.copytree(nested, mis); show("nested name mismatch", cli("add", mis))

print("== 6 sync")
show("target", cli("--apply", "targets", "--id", "app", "--path", app, "--consumer", "x"))
app.mkdir()
def fresh(name, target): (app / name).unlink(missing_ok=True); (app / name).symlink_to(target)
def outcome(label, r, name):
    errors = [clean(e["error"]) for e in json.loads(r.stdout)["errors"]] if r.stdout else [clean(r.stderr)]
    link = json.loads((root / ".deploy-skills.json").read_text())["links"].get(str(app / name), {})
    print(f"{label}: exit={r.returncode} link -> {clean(os.readlink(app / name))} previous={clean(str(link.get('previous')))} {errors}")
fresh("top-skill", top); fresh("same-name", same)
(top / "run.sh").write_text("echo 3\n"); outcome("--migrate, source bytes differ", cli("--apply", "--migrate", "top-skill", sync=True), "top-skill")
(top / "run.sh").write_text("echo 2\n"); outcome("--migrate, source matches", cli("--apply", "--migrate", "top-skill", sync=True), "top-skill")
outcome("--migrate-from, another source", cli("--apply", "--migrate-from", f"same-name={repo('y/other', 'same-name')}", sync=True), "same-name")
outcome("--migrate-from, right source", cli("--apply", "--migrate-from", f"same-name={same}", sync=True), "same-name")
for n in ("wp-plugin-updates", "nested"):
    print("plain sync link", n, "->", clean(os.readlink(app / n)) if (app / n).is_symlink() else None)
r = cli("--status", sync=True); print("status exit", r.returncode, "errors", json.loads(r.stdout)["errors"] if r.stdout else clean(r.stderr))
if "--red-controls" in sys.argv:
    print("== 7 red controls: each mutant drops one protection; the line shows what then goes wrong")
    late = ("import sys, pathlib; sys.dont_write_bytecode=True; sys.path.insert(0, sys.argv[1]); import intake\n"
            "real, src = intake.digest, pathlib.Path(sys.argv[2])\n"
            "def digest(folder, ignored=()):\n"
            "    if pathlib.Path(folder) == src: (src / 'late.yaml').write_text('PRIVATE')\n"
            "    return real(folder, ignored)\n"
            "intake.digest = digest; sys.exit(intake.main(sys.argv[3:]))\n")
    untracked_sync = projection("p5", lambda rel: rel != "scripts/sync.py")
    staging = late.replace("real, src = intake.digest,", "real, src = intake.shutil.copytree,").replace(
        "def digest(folder, ignored=()):", "def copytree(folder, *a, **k):").replace("return real(folder, ignored)", "return real(folder, *a, **k)").replace("intake.digest = digest", "intake.shutil.copytree = copytree")
    mutants = {"none": [], "normalised names": [("core.precomposeunicode=false", "core.precomposeunicode=true")],
               "text-mode names": [("*args, text=False)", "*args)"), ("os.fsdecode(run.stdout)", "run.stdout")],
               "no second listing": [("require(package_info(folder)[1] == ignored,", "require(True,")],
               "copy by exclusion list": [("as_posix() not in accepted]", "as_posix() in ignored]")],
               "no digest check before the copy": [("require(entries_digest(accepted) == after,", "require(True,")],
               "no needed-file check": [("require(not lacking,", "require(True,")],
               "needed files: tracked only": [("not (folder / rel).is_file() or ", "")],
               "no manager-name check in init": [('require(info["name"] == "skills-army-hq", f"Init', 'require(True, f"Init')],
               "link steps by text": [("step = passed[-1].resolve()", "step = passed[-1]")]}
    entry = late.replace("real, src = intake.digest,", "real, src = intake.stage_payload,").replace("def digest(folder, ignored=()):", "def stage(root, folder, *a, **k):").replace(
        "return real(folder, ignored)", "return real(root, folder, *a, **k)").replace("intake.digest = digest", "intake.stage_payload = stage")
    for label, edits in mutants.items():
        copy = work / "mutants" / label.replace(" ", "-") / "skills-army-hq"; shutil.copytree(manager, copy)
        text = (copy / "scripts" / "intake.py").read_text()
        for old, new in edits:
            assert text.count(old) == 1, (label, old); text = text.replace(old, new)
        (copy / "scripts" / "intake.py").write_text(text)
        base = copy.parent / "root"
        run = lambda *a: sh(sys.executable, "-B", copy / "scripts" / "intake.py", "--root", base, *a)
        assert run("--apply", "init").returncode == 0
        run("--apply", "add", top); bad = [p.name for p in (base / "top-skill").rglob("*") if p.is_file() and "PRIVATE" in p.read_text()]
        copied = len(listing(base / "top-skill") or [])
        assert copied >= 6, copied
        slow = repo(f"slow-{label}", "slow-skill"); g = sh(sys.executable, "-B", "-c", staging, copy / "scripts", slow, "--root", base, "--apply", "add", slow)
        left = [clean(str(p.relative_to(base))).split("/")[0] for p in base.rglob("late.yaml")]
        first = repo(f"entry-{label}", "entry-skill"); e = sh(sys.executable, "-B", "-c", entry, copy / "scripts", first, "--root", base, "--apply", "add", first)
        assert (first / "late.yaml").exists() and (slow / "late.yaml").exists()
        left2 = [clean(str(p.relative_to(base))).split("/")[0] for p in base.rglob("late.yaml") if "late.yaml" not in str(p.parent)][len(left):]
        victim = repo(f"late-{label}", "late-skill"); a = sh(sys.executable, "-B", "-c", late, copy / "scripts", victim, "--root", base, "--apply", "add", victim)
        child = copy.parent / "child"; shutil.copytree(work / "p1", child); shutil.copy(copy / "scripts" / "intake.py", child / "scripts" / "intake.py")
        git(child, "commit", "-qam", "mutant") if edits else None
        i = sh(sys.executable, "-B", "-c", late, child / "scripts", child, "--root", copy.parent / "root2", "--apply", "init")
        child3 = copy.parent / "child3"; shutil.copytree(untracked_sync, child3); shutil.copy(copy / "scripts" / "intake.py", child3 / "scripts" / "intake.py")
        s = sh(sys.executable, "-B", child3 / "scripts" / "intake.py", "--root", copy.parent / "root3", "--apply", "init")
        assert "?? scripts/sync.py" in git(child3, "status", "--porcelain")
        u = run("--apply", "update", "skills-army-hq", "--source", child3)
        works = run("list").returncode == 0
        link = run("add", al).returncode
        if works:
            git(child3, "add", "scripts/sync.py"); git(child3, "commit", "-qm", "track"); (child3 / "scripts" / "sync.py").unlink(); (child3 / "README.md").write_text("again")
            du = sh(sys.executable, "-B", copy / "scripts" / "intake.py", "--root", base, "--apply", "update", "skills-army-hq", "--source", child3); dworks = run("list").returncode == 0
        ren = copy.parent / "ren"; shutil.copytree(work / "renamed-True", ren); shutil.copy(copy / "scripts" / "intake.py", ren / "scripts" / "intake.py")
        rn = sh(sys.executable, "-B", ren / "scripts" / "intake.py", "--root", copy.parent / "root4", "--apply", "init")
        print(f"mutant [{label}]: {copied} files copied, private={bad!r}; late file, during copy: exit={g.returncode} found under={left}; late file, add: exit={a.returncode} copied={(base / 'late-skill' / 'late.yaml').exists()}; "
              f"late file, init: exit={i.returncode} copied={(copy.parent / 'root2' / 'skills-army-hq' / 'late.yaml').exists()}; "
              f"untracked sync.py, init: exit={s.returncode} created={(copy.parent / 'root3').exists()}, "
              f"update: exit={u.returncode} manager works after={works}; deleted sync.py, update: {(du.returncode, 'manager works after=' + str(dworks)) if works else 'not reached'}; "
              f"late file, before the copy: exit={e.returncode} found under={left2}; alias link, preview: exit={link}; renamed manager, init: exit={rn.returncode} created={(copy.parent / 'root4').exists()} entries resolve={(copy.parent / 'root4' / 'sync.py').is_file()}")
print("work:", work.name.split("-")[0], "removed"); shutil.rmtree(work)
