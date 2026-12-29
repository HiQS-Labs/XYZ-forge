#!/usr/bin/env python3
"""Local skill collection, verified archives and shared transaction persistence (Python 3.9+)."""
from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import uuid
import zipfile

sys.dont_write_bytecode = True
SCHEMA = 1
STATE = ".deploy-skills.json"
PENDING = ".deploy-skills-pending.json"
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
RESERVED = {"backups", "catalog", "changelog", "targets", "intake", "sync"}
PROJECTED_ROOT_IGNORES = frozenset({
    ".git", ".gitignore", ".xyz-forge-revision", "MANIFEST.txt", "LICENSE", "LICENSE-COMMERCIAL.md",
})


class DeployError(Exception):
    pass


def require(ok, message):
    if not ok:
        raise DeployError(message)


def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def safe_name(value):
    require(isinstance(value, str) and len(value) <= 64 and NAME.fullmatch(value)
            and value not in RESERVED, f"Invalid/reserved skill name: {value!r}")
    return value


def within(child, parent):
    return child != parent and parent in child.parents


def location(raw):
    """Validate a concrete path, including every existing symlink ancestor."""
    require(str(raw).strip() and not str(raw).startswith(("http:", "https:")), "Local path required")
    path = Path(os.path.abspath(Path(raw).expanduser()))
    for part in [path, *path.parents]:
        require(not part.is_symlink(), f"Symlinked root/ancestor refused: {part}; select its real path")
    require(path != Path(path.anchor) and path != Path.home(), f"Protected root: {path}")
    return path


def regular_bytes(path):
    require(path.is_file() and not path.is_symlink(), f"Expected regular file: {path}")
    fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    with os.fdopen(fd, "rb") as stream:
        require(stat.S_ISREG(os.fstat(stream.fileno()).st_mode), f"Not a regular file: {path}")
        return stream.read()


def read_json(path):
    try:
        return json.loads(regular_bytes(path))
    except (ValueError, UnicodeError) as exc:
        raise DeployError(f"Corrupt JSON {path}: {exc}") from exc


def atomic_bytes(path, data):
    location(path.parent)
    require(not path.is_symlink(), f"Refusing control-file symlink: {path}")
    tmp = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    try:
        with tmp.open("xb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            tmp.unlink()


def atomic_json(path, value):
    atomic_bytes(path, (json.dumps(value, indent=2, sort_keys=True) + "\n").encode())


def skill_info(folder, require_folder_name=True):
    """Read the two discovery fields; leave the rest of the author's YAML untouched."""
    text = regular_bytes(folder / "SKILL.md").decode("utf-8")
    require(text.startswith("---\n") and "\n---" in text[4:], f"Missing frontmatter: {folder}/SKILL.md")
    header = text[4:].split("\n---", 1)[0]
    fields = {}
    lines = header.splitlines()
    for i, line in enumerate(lines):
        match = re.match(r"^(name|description):\s*(.*)$", line)
        if match:
            key, value = match.groups()
            require(key not in fields, f"Duplicate {key} in {folder}/SKILL.md")
            if value in ("|", "|-", "|+", ">", ">-", ">+"):
                block = []
                for following in lines[i + 1:]:
                    if following and not following[0].isspace():
                        break
                    block.append(following.strip())
                value = " ".join(block).strip()
            elif value.startswith('"'):
                try:
                    value = json.loads(value)
                except ValueError as exc:
                    raise DeployError(f"Invalid quoted {key} in {folder}") from exc
            elif value.startswith("'"):
                require(value.endswith("'"), f"Unclosed {key} in {folder}")
                value = value[1:-1].replace("''", "'")
            fields[key] = value
    name = safe_name(fields.get("name"))
    if require_folder_name:
        require(folder.name == name, f"Folder/name mismatch: {folder.name} != {name}")
    require(isinstance(fields.get("description"), str) and fields["description"].strip(),
            f"Missing description: {folder}/SKILL.md")
    return fields


def root_ignores(folder):
    """GH-2011: what a skill at the top of its own repository leaves behind: .git and all Git does not track."""
    def listed(*args):
        # Raw bytes and uncomposed names: a translated file name would not match the one on disk.
        run = git_at(folder, "-c", "core.precomposeunicode=false", "ls-files", "-z", *args, text=False)
        require(run.returncode == 0, f"Cannot list source repository: {os.fsdecode(run.stderr).strip()}")
        return [entry for entry in os.fsdecode(run.stdout).split("\0") if entry]
    require(not any(entry.startswith("160000 ") for entry in listed("--stage")),
            f"Submodules are not supported in a skill at the top of a repository: {folder}")
    return frozenset({".git", *(entry.rstrip("/") for entry in listed("--others", "--directory"))})


def package_info(folder):
    """Recognize a normal skill folder, a skill at the top of its repository, or a generated projection."""
    info = skill_info(folder, require_folder_name=False)
    at_top = os.path.lexists(folder / ".git")
    untracked = root_ignores(folder) if at_top else frozenset()
    needed = ["SKILL.md"] + (["scripts/intake.py", "scripts/sync.py"] if info["name"] == "skills-army-hq" else [])
    lacking = [rel for rel in needed if not (folder / rel).is_file() or not untracked.isdisjoint({rel, os.path.dirname(rel)})]
    require(not lacking, f"The copy would lack a needed file (missing, or not tracked by Git): {lacking} in {folder}")
    if folder.name == info["name"] and not at_top:
        return info, frozenset()
    if at_top and not os.path.lexists(folder / ".xyz-forge-revision"):
        return info, untracked
    revision = regular_bytes(folder / ".xyz-forge-revision").decode("utf-8")
    manifest = set(regular_bytes(folder / "MANIFEST.txt").decode("utf-8").splitlines())
    required = {"README.md", "SKILL.md", "scripts/intake.py", "scripts/sync.py"}
    require("source_repo=XYZ-forge\n" in revision and required <= manifest,
            f"Folder/name mismatch: {folder.name} != {info['name']}")
    return info, PROJECTED_ROOT_IGNORES | untracked


def snapshot(folder, ignored=()):
    """Hash bytes, modes and internal relative link text without traversing links.

    ignored holds paths relative to folder; an ignored folder is skipped with everything in it."""
    require(folder.is_dir() and not folder.is_symlink(), f"Expected real skill folder: {folder}")
    entries = {"": {"kind": "dir", "mode": stat.S_IMODE(folder.stat().st_mode)}}
    directory_edges = {}
    for base, dirs, files in os.walk(folder, followlinks=False, onerror=lambda e: (_ for _ in ()).throw(e)):
        if ignored:
            above = Path(base).relative_to(folder)
            dirs[:] = [name for name in dirs if (above / name).as_posix() not in ignored]
            files = [name for name in files if (above / name).as_posix() not in ignored]
        directory_edges[Path(base).resolve()] = []
        for name in sorted(dirs + files):
            path = Path(base) / name
            rel = path.relative_to(folder).as_posix()
            mode = path.lstat().st_mode
            if stat.S_ISLNK(mode):
                target = os.readlink(path)
                require(not os.path.isabs(target), f"Absolute payload link: {path}")
                try:
                    resolved = path.resolve(strict=True)
                except (OSError, RuntimeError) as exc:
                    raise DeployError(f"Dangling/cyclic payload link: {path}") from exc
                require(within(resolved, folder.resolve()) and resolved not in path.parents,
                        f"External/cyclic payload link: {path}")
                if ignored:
                    top, step, passed = folder.resolve(), path.parent.resolve(), [resolved]
                    for part in Path(target).parts:
                        passed.append(Path(os.path.normpath(step / part)))
                        step = passed[-1].resolve()
                    for stop in passed:
                        inside = stop.relative_to(top) if stop == top or within(stop, top) else None
                        require(inside is not None and not any(p.as_posix() in ignored for p in (inside, *inside.parents)),
                                f"Payload link to a path that is not copied: {path}")
                entries[rel] = {"kind": "link", "text": target, "mode": stat.S_IMODE(mode)}
                if resolved.is_dir():
                    directory_edges[Path(base).resolve()].append(resolved)
            elif stat.S_ISDIR(mode):
                entries[rel] = {"kind": "dir", "mode": stat.S_IMODE(mode)}
                directory_edges[Path(base).resolve()].append(path.resolve())
            elif stat.S_ISREG(mode):
                entries[rel] = {"kind": "file", "mode": stat.S_IMODE(mode),
                                "sha256": hashlib.sha256(regular_bytes(path)).hexdigest()}
            else:
                raise DeployError(f"Special file refused: {path}")
    visited, active = set(), set()
    def visit(directory):
        require(directory not in active, f"Cyclic directory links: {directory}")
        if directory in visited:
            return
        active.add(directory)
        for child in directory_edges.get(directory, []):
            visit(child)
        active.remove(directory)
        visited.add(directory)
    visit(folder.resolve())
    require(len(entries) > 1, f"Empty skill: {folder}")
    return entries


def entries_digest(entries):
    return hashlib.sha256(json.dumps(entries, sort_keys=True).encode()).hexdigest()


def digest(folder, ignored=()):
    return entries_digest(snapshot(folder, ignored))


def source_digest(folder, ignored):
    """Digest a source, then list it again: a file that appeared in between must not join the payload."""
    value = digest(folder, ignored)
    require(package_info(folder)[1] == ignored, f"Source changed while it was read: {folder}")
    return value


def source_record(raw):
    source = Path(raw).expanduser().resolve(strict=True)
    info, ignored = package_info(source)
    result = subprocess.run(["git", "--no-optional-locks", "-C", str(source), "rev-parse", "--show-toplevel"],
                            text=True, capture_output=True)
    require(result.returncode == 0, f"Source must be in a local Git repository: {source}")
    repo = Path(result.stdout.strip()).resolve()
    require(within(source, repo) or source == repo and ignored,
            f"Select a skill folder inside the repository: {source}")
    def git(*args):
        run = subprocess.run(["git", "--no-optional-locks", "-C", str(repo), *args], text=True, capture_output=True)
        require(run.returncode == 0, f"Cannot inspect source repository: {run.stderr.strip()}")
        return run.stdout.strip()
    return source, {**info, "source": str(source), "repository": str(repo),
                    "commit": git("rev-parse", "HEAD"),
                    "dirty": bool(git("status", "--porcelain", "--", str(source))),
                    "digest": source_digest(source, ignored), "updated": utc(), "prerequisites": []}, ignored


def defaults():
    return {"schema": SCHEMA, "targets": [
        {"id": "claude", "path": "~/.claude/skills", "enabled": False,
         "consumers": ["VS Code Claude Code extension"]},
        {"id": "codex", "path": "~/.agents/skills", "enabled": False,
         "consumers": ["VS Code Codex extension", "Codex desktop app"]},
        {"id": "antigravity", "path": "~/.gemini/config/skills", "enabled": False,
         "consumers": ["Antigravity app"]},
        {"id": "zcode", "path": "~/.zcode/skills", "enabled": False,
         "consumers": ["Zcode GLM app"]}]}


def validate_targets(root, config):
    require(isinstance(config, dict) and config.get("schema") == SCHEMA
            and isinstance(config.get("targets"), list), "Invalid targets.json schema")
    ids, paths = set(), []
    for target in config["targets"]:
        require(isinstance(target, dict) and isinstance(target.get("id"), str)
                and NAME.fullmatch(target["id"]) and target["id"] not in ids,
                "Invalid/duplicate target id")
        ids.add(target["id"])
        require(type(target.get("enabled")) is bool and isinstance(target.get("path"), str)
                and isinstance(target.get("consumers"), list)
                and all(isinstance(c, str) for c in target["consumers"]), "Invalid target fields")
        path = location(target["path"])
        require(path != root and not within(path, root) and not within(root, path),
                f"Collection/target overlap: {path}")
        require(not path.exists() or path.is_dir(), f"Target is not a directory: {path}")
        for other in paths:
            require(not within(path, other) and not within(other, path), f"Nested target roots: {path}")
        paths.append(path)
    return config


def validate_state(root, state):
    require(isinstance(state, dict) and state.get("schema") == SCHEMA
            and state.get("root") == str(root), "Invalid metadata schema/root; do not prune links")
    require(re.fullmatch(r"[a-f0-9]{32}", state.get("collection", "")) is not None,
            "Invalid collection identity")
    require(all(isinstance(state.get(k), dict) for k in ("skills", "links")), "Invalid metadata records")
    for name, record in state["skills"].items():
        safe_name(name)
        require(isinstance(record, dict) and isinstance(record.get("digest"), str)
                and re.fullmatch(r"[a-f0-9]{64}", record["digest"])
                and isinstance(record.get("prerequisites", []), list)
                and all(isinstance(p, str) for p in record.get("prerequisites", [])), "Invalid skill receipt")
    for key, record in state["links"].items():
        require(isinstance(record, dict), "Invalid owned-link receipt")
        name = safe_name(record.get("name"))
        target = location(record.get("root", ""))
        require(key == str(target / name) and record.get("text") == str(root / name)
                and record.get("collection") == state["collection"], "Invalid owned-link identity")
        require(not within(target, root) and not within(root, target) and target != root,
                "Owned target overlaps collection")
    return state


def load(root, pending=False):
    require(root.is_dir(), f"Collection missing: {root}; run intake.py init")
    require(pending or not (root / PENDING).exists(), "Interrupted operation: run intake.py recover --apply")
    state = validate_state(root, read_json(root / STATE))
    config = validate_targets(root, read_json(root / "targets.json"))
    for name in ("intake.py", "sync.py"):
        link = root / name
        require(link.is_symlink() and os.readlink(link) in
                (f"skills-army-hq/scripts/{name}", f"deploy-skills/scripts/{name}")
                and link.is_file(), f"Manager entry missing or changed: {link}; preserve state and inspect recovery")
    return state, config


def inventory(root, state, allow_missing=()):
    found = {}
    for path in sorted(root.iterdir()):
        if path.name.startswith(".") or path.name == "backups":
            continue
        if path.is_dir() or path.is_symlink() and path.name not in ("intake.py", "sync.py"):
            require(not path.is_symlink(), f"Collection payload must be a real folder: {path}")
            info = skill_info(path)
            require(info["name"].casefold() not in {n.casefold() for n in found}, "Case-fold skill collision")
            found[info["name"]] = {**info, "digest": digest(path)}
    missing = set(state["skills"]) - set(found) - set(allow_missing)
    require(not missing, f"Unexplained missing skills: {sorted(missing)}; explicitly remove to acknowledge")
    return found


@contextlib.contextmanager
def locked(root):
    try:
        import fcntl
    except ImportError as exc:
        raise DeployError("This build requires POSIX advisory locks; Windows support is unverified") from exc
    location(root)
    lock = root / ".deploy-skills.lock"
    fd = os.open(lock, os.O_RDWR | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0), 0o600)
    try:
        require(stat.S_ISREG(os.fstat(fd).st_mode), "Lock must be a regular file")
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise DeployError("Collection busy: another intake/sync operation holds the OS lock") from exc
        os.ftruncate(fd, 0)
        os.write(fd, f"pid={os.getpid()} started={utc()}\n".encode())
        yield
    finally:
        os.close(fd)


def archive(root, folder):
    before = snapshot(folder)
    destination = root / "backups"
    location(destination)
    destination.mkdir(exist_ok=True)
    stem = f"{folder.name}-{utc()[:10]}"
    index = 1
    while True:
        path = destination / f"{stem}{'' if index == 1 else '-' + str(index).zfill(2)}.zip"
        try:
            stream = path.open("xb")
            break
        except FileExistsError:
            index += 1
    try:
        with stream, zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED) as output:
            for rel, entry in before.items():
                kind = entry["kind"]
                member = zipfile.ZipInfo(f"{folder.name}/{rel}" + ("/" if kind == "dir" and rel else ""))
                member.create_system = 3
                typ = {"link": stat.S_IFLNK, "file": stat.S_IFREG, "dir": stat.S_IFDIR}[kind]
                member.external_attr = (typ | entry["mode"]) << 16
                data = entry["text"].encode() if kind == "link" else regular_bytes(folder / rel) if kind == "file" else b""
                output.writestr(member, data)
        with zipfile.ZipFile(path) as check:
            require(check.testzip() is None and len(check.infolist()) == len(before), "ZIP verification failed")
            for rel, entry in before.items():
                member = check.getinfo(f"{folder.name}/{rel}" + ("/" if entry["kind"] == "dir" and rel else ""))
                data = check.read(member)
                require(stat.S_IMODE(member.external_attr >> 16) == entry["mode"], "ZIP permission mismatch")
                if entry["kind"] == "file":
                    require(hashlib.sha256(data).hexdigest() == entry["sha256"], "ZIP byte mismatch")
                elif entry["kind"] == "link":
                    require(data.decode() == entry["text"], "ZIP link mismatch")
        require(snapshot(folder) == before, f"Skill changed during backup: {folder}")
        return str(path.relative_to(root))
    except Exception:
        # Incomplete archives are preserved for diagnosis, never reported as a backup.
        raise


def link_text(path):
    if path.is_symlink():
        return os.readlink(path)
    require(not path.exists(), f"Foreign real entry preserved: {path}")
    return None


def is_linked(root, name, target):
    path = location(target["path"]) / name
    return path.is_symlink() and os.readlink(path) == str(root / name)


COPY_NOTE = ("Each skill is a physical COPY in the collection; app roots symlink to that copy, never to "
             "the source. The source may be deleted after intake; refresh with: update NAME --source <newer checkout>. "
             "Sync withdraws links left in targets removed from config.")


def copy_line(root, name, receipt, config):
    """GH-1046: one human line per skill from the existing receipt (stderr; stdout JSON is unchanged)."""
    linked = [t["id"] + ("" if t["enabled"] else " (disabled)") for t in config["targets"] if is_linked(root, name, t)]
    return (f"{name}: copy at {root / name} (recorded source {receipt.get('source') or 'manual/unadopted'} @ "
            f"{str(receipt.get('commit') or 'unknown')[:12]}{', dirty' if receipt.get('dirty') else ''}); "
            f"linked from: {', '.join(linked) or 'none'}")


def print_left_out(source, ignored):
    """GH-2011: name what stays behind at a repository top; .git always does, so it is not listed."""
    left_out = sorted(ignored - {".git"})
    if left_out:
        print(f"skills-army-hq: NOT copied from the top of {source}: {json.dumps(left_out)}", file=sys.stderr)


def print_copies(root, state, config, found):
    print(COPY_NOTE, file=sys.stderr)
    for name in found:
        print(copy_line(root, name, state["skills"].get(name, {}), config), file=sys.stderr)


def render_catalog(root, state, config):
    lines = ["# Deployed Skills", "", "Generated by skills-army-hq; folders are the desired collection.", "",
             "| Skill | Description | Source / revision | Updated (UTC) | Digest | Targets |",
             "|---|---|---|---|---|---|"]
    def esc(value):
        return str(value).replace("|", "\\|").replace("\n", " ")
    # Rendering must not re-trip the missing-payload guard: the command path already ran it
    # (or is the remove that acknowledges one of several vanished payloads).
    found = inventory(root, state, list(state["skills"]))
    for name, info in found.items():
        receipt = state["skills"].get(name, {})
        statuses = [f"{t['id']}: {'linked' if is_linked(root, name, t) else 'not linked'}"
                    for t in config["targets"] if t["enabled"]]
        lines.append(f"| [{name}]({name}/SKILL.md) | {esc(info['description'])} | "
                     f"{esc(receipt.get('source', 'manual/unadopted'))} @ {receipt.get('commit', 'unknown')} | "
                     f"{receipt.get('updated', 'unknown')} | {info['digest']} | {esc('; '.join(statuses))} |")
    lines.extend(["", "## Runtime prerequisites", ""])
    for name, receipt in state["skills"].items():
        for prerequisite in receipt.get("prerequisites", []):
            lines.append(f"- {name}: {esc(prerequisite)}")
    return "\n".join(lines) + "\n"


def history(root, event):
    path = root / "changelog.md"
    old = regular_bytes(path).decode() if path.exists() else "# Deployment Changelog\n\n"
    require(old.startswith("# Deployment Changelog\n") and old.endswith("\n"), "Corrupt changelog header/tail")
    # Whole records have an end marker; interrupted writes are avoided by atomic replacement.
    records = old.split("\n## ")[1:]
    require(all(r.rstrip().endswith("<!-- end -->") for r in records), "Corrupt changelog record; recover before mutation")
    marker = f"<!-- operation:{event['id']} -->"
    if marker in old:
        return
    block = f"\n## {event['time']} — {event['kind']}\n{marker}\n\n"
    block += "```json\n" + json.dumps(event["details"], indent=2, sort_keys=True) + "\n```\n<!-- end -->\n"
    atomic_bytes(path, (old + block).encode())


GIT_LOCATION_ENV = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY")


def git_at(top, *args, text=True):
    # Locate the repo by -C path only: a caller's GIT_WORK_TREE/GIT_DIR must not redirect it (PR #1608).
    env = {k: v for k, v in os.environ.items() if k not in GIT_LOCATION_ENV}
    return subprocess.run(["git", "--no-optional-locks", "-C", str(top), *args], text=text, capture_output=True, env=env)


def collection_repo(root):
    """GH-993: the git work tree holding the collection (e.g. Git Pulse Sync), or None."""
    run = git_at(root, "rev-parse", "--show-toplevel")
    return Path(run.stdout.strip()).resolve() if run.returncode == 0 and run.stdout.strip() else None


def dirty_paths(top):
    run = git_at(top, "status", "--porcelain=v1", "-z", "--untracked-files=all")
    require(run.returncode == 0, f"git status failed in {top}: {run.stderr.strip()}")
    entries, paths = run.stdout.split("\0"), []
    while entries:
        entry = entries.pop(0)
        if len(entry) > 3:
            paths.append(entry[3:])
            if entry[0] in "RC" and entries:
                entries.pop(0)
    return paths


def commit_skill(root, name, message, owned_paths=()):
    """GH-993: commit this skill and explicitly transaction-owned paths so the hourly pulse keeps
    syncing. Never pushes — the pulse is the single network writer. Refuses over unrelated changes."""
    top = collection_repo(root)
    if top is None:
        return None
    rel = Path(os.path.relpath(root.resolve() / name, top)).as_posix()
    paths = dirty_paths(top)
    mine = [p for p in paths if p == rel or p.startswith(rel + "/") or p in owned_paths]
    other = [p for p in paths if p not in mine]
    if other:
        return {"committed": False, "repo": str(top),
                "reason": "unrelated uncommitted changes: " + ", ".join(other[:5]) + (" …" if len(other) > 5 else "")}
    if not mine:
        return {"committed": False, "repo": str(top), "reason": "nothing to commit"}
    for step in (("add", "-A", "--", rel, *owned_paths), ("commit", "--quiet", "--only", "-m", message, "--", rel, *owned_paths)):
        run = git_at(top, *step)
        if run.returncode:
            return {"committed": False, "repo": str(top), "reason": f"git {step[0]} failed: {run.stderr.strip()}"}
    return {"committed": True, "repo": str(top), "commit": git_at(top, "rev-parse", "--short", "HEAD").stdout.strip()}


def action_apply(root, action):
    kind = action["kind"]
    if kind == "payload":
        name = safe_name(action["name"])
        dest = root / name
        stage = root / ".staging" / action["op"]
        require(re.fullmatch(r"[a-f0-9]{32}", action["op"]) is not None, "Invalid stage receipt")
        location(stage)
        new, old = stage / "new", stage / "old"
        expected = action["after"]
        current = digest(dest) if dest.exists() else None
        require(not dest.is_symlink(), f"Payload replaced externally: {dest}")
        if current == expected:
            return
        require(current == action["before"] or current is None and old.exists(), f"Payload pre-state changed: {dest}")
        if old.exists():
            require(digest(old) == action["before"], "Prior staged payload changed")
        if expected is not None:
            require(digest(new) == expected, "Staged payload digest mismatch")
        if dest.exists():
            require(not old.exists(), "Existing prior payload staging; inspect recovery")
            dest.rename(old)
        if expected is not None:
            new.rename(dest)
    elif kind == "link":
        parent = location(action["root"])
        name = safe_name(action["name"]) if action["name"] not in ("intake.py", "sync.py") else action["name"]
        require(parent == root or not within(parent, root) and not within(root, parent), "Invalid link root")
        parent.mkdir(parents=True, exist_ok=True)
        path = parent / name
        current = link_text(path)
        if current == action["after"]:
            return
        require(current == action["before"], f"Link pre-state changed; preserving: {path}")
        # One atomic replacement: a crash cannot leave a migrated link unlinked.
        # A pinned directory fd also keeps leaf writes out of a redirected parent.
        fd = os.open(parent, os.O_RDONLY | os.O_DIRECTORY | getattr(os, "O_NOFOLLOW", 0))
        temporary = ".deploy-skills-link-" + uuid.uuid4().hex
        try:
            location(parent)
            require(os.fstat(fd).st_ino == parent.stat().st_ino, "Target root changed")
            require(link_text(path) == current, "Link changed at mutation boundary")
            if action["after"] is None:
                os.unlink(name, dir_fd=fd)
            elif current is None:
                os.symlink(action["after"], name, dir_fd=fd)
            else:
                os.symlink(action["after"], temporary, dir_fd=fd)
                os.replace(temporary, name, src_dir_fd=fd, dst_dir_fd=fd)
            os.fsync(fd)
        finally:
            try:
                os.unlink(temporary, dir_fd=fd)
            except FileNotFoundError:
                pass
            os.close(fd)
    elif kind == "retire-directory":
        parent = location(action["root"])
        path = parent / safe_name(action["name"])
        stage = location(root / ".staging" / action["op"])
        old = stage / "retired"
        if path.is_symlink() or not path.exists():
            # Already moved, or replaced by the owned link of a migration that finished (GH-1309):
            # the staged copy is the proof, never the app entry.
            require(digest(old) == action["before"], "Missing retired directory and backup staging")
            return
        require(digest(path) == action["before"], "Legacy directory changed; preserved")
        require(not old.exists(), "Legacy staging occupied")
        path.rename(old)
    else:
        raise DeployError(f"Unknown operation: {kind}")


def receipt_digest(receipt):
    return hashlib.sha256(json.dumps({k: v for k, v in receipt.items() if k != "checksum"},
                                    sort_keys=True).encode()).hexdigest()


def validate_receipt(root, receipt):
    require(receipt.get("schema") == SCHEMA and receipt.get("root") == str(root), "Invalid recovery receipt")
    require(receipt.get("checksum") == receipt_digest(receipt), "Corrupt recovery receipt checksum; inspect before mutation")
    validate_state(root, receipt["state"])
    validate_targets(root, receipt["targets"])
    require(isinstance(receipt.get("actions"), list), "Invalid recovery actions")
    for action in receipt["actions"]:
        kind = action.get("kind")
        if kind in ("payload", "retire-directory"):
            require(re.fullmatch(r"[a-f0-9]{32}", action.get("op", "")), "Invalid staged operation")
            name = safe_name(action["name"])
            if kind == "retire-directory":
                require(name == "skills-sync-trinity" or name in receipt["state"]["skills"], "Invalid retirement")
                retired = location(action["root"])
                require(retired != root and not within(retired, root) and not within(root, retired),
                        "Retirement root overlaps collection")
            for key in ("before", "after"):
                value = action.get(key)
                require(value is None or isinstance(value, str) and re.fullmatch(r"[a-f0-9]{64}", value),
                        "Invalid payload digest")
        elif kind == "link":
            parent = location(action["root"])
            name = action["name"]
            if parent == root:
                require(name in ("intake.py", "sync.py") and action["before"] in
                        (None, f"deploy-skills/scripts/{name}", f"skills-army-hq/scripts/{name}")
                        and action["after"] == f"skills-army-hq/scripts/{name}", "Invalid manager entry")
            else:
                safe_name(name)
                require(not within(parent, root) and not within(root, parent), "Link root overlaps collection")
                require(action["after"] in (None, str(root / name)), "Unexpected link destination")
            require(action["before"] is None or isinstance(action["before"], str), "Invalid link pre-state")
        else:
            raise DeployError("Invalid recovery action kind")
    return receipt


def finish(root, receipt):
    validate_receipt(root, receipt)
    validate_history(root)
    for action in receipt["actions"]:
        action_apply(root, action)
    atomic_json(root / STATE, receipt["state"])
    atomic_json(root / "targets.json", receipt["targets"])
    atomic_bytes(root / "catalog.md", render_catalog(root, receipt["state"], receipt["targets"]).encode())
    # The collection's front door is a real copy, refreshed with other generated docs.
    readme = root / "skills-army-hq" / "README.md"
    if readme.exists():
        atomic_bytes(root / "README.md", regular_bytes(readme))
    history(root, receipt["event"])
    (root / PENDING).unlink()
    # Staging is retained (not silently recursively deleted); ZIPs are the user-facing backups.


def transact(root, state, config, actions, kind, details):
    receipt = {"schema": SCHEMA, "root": str(root), "state": state, "targets": config,
               "actions": actions, "event": {"id": uuid.uuid4().hex, "time": utc(), "kind": kind, "details": details}}
    receipt["checksum"] = receipt_digest(receipt)
    validate_receipt(root, receipt)
    validate_history(root)
    require(not (root / PENDING).exists(), "Pending operation exists; recover it first")
    atomic_json(root / PENDING, receipt)
    finish(root, receipt)


def validate_history(root):
    # Validate history before side effects, not only when appending at the end.
    require(not (root / "changelog.md").is_symlink(), "Changelog symlink refused")
    if (root / "changelog.md").exists():
        text = regular_bytes(root / "changelog.md").decode()
        require(text.startswith("# Deployment Changelog\n") and text.endswith("\n")
                and all(r.rstrip().endswith("<!-- end -->") for r in text.split("\n## ")[1:]),
                "Corrupt changelog; inspect before mutation")


def stage_payload(root, source, before, after, name=None, ignored=()):
    op = uuid.uuid4().hex
    stage = root / ".staging" / op
    location(stage)
    stage.mkdir(parents=True)
    if source is not None:
        source = Path(source)
        accepted = snapshot(source, ignored)  # copy these paths only: a file that appears later must not be staged
        require(entries_digest(accepted) == after, "Source changed before staging")
        def exclude(current, names):
            above = Path(current).relative_to(source)
            return [item for item in names if (above / item).as_posix() not in accepted]
        shutil.copytree(source, stage / "new", symlinks=True, ignore=exclude)
        require(digest(stage / "new") == after and digest(source, ignored) == after,
                "Source changed during staging")
    action_name = name or (source.name if source else "")
    return {"kind": "payload", "name": action_name, "op": op,
            "before": before, "after": after}


def default_root():
    return os.environ.get("XYZ_SKILLS_ROOT") or str(Path.home() / "git-pulse-sync" / "Deployed Skills")


def adopt_existing(root, apply):
    """Attach local receipts to a clean Git-carried collection without copying payloads."""
    if (root / STATE).exists():
        load(root)
        print("Collection already initialized")
        return
    local = [STATE, PENDING, "targets.json", "catalog.md", "changelog.md",
             ".deploy-skills.lock", "backups/", ".staging/"]
    require(not any((root / p).exists() or (root / p).is_symlink()
                    for p in (PENDING, "targets.json")), "Existing local state; inspect or recover before adoption")
    def git(*args):
        result = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
        require(result.returncode == 0, f"Cannot adopt collection ({' '.join(args)}): {result.stderr.strip()}")
        return result.stdout.strip()
    require(not git("ls-files", "--", *local), "Machine state is tracked; untrack it before adoption")
    for name in local:
        git("check-ignore", "--quiet", "--no-index", name + "probe" if name.endswith("/") else name)
    require(not git("status", "--porcelain", "--", "."), "Pulse collection must be clean before adoption")
    found = inventory(root, {"skills": {}})
    require("skills-army-hq" in found, "Collection lacks skills-army-hq")
    git("ls-files", "--error-unmatch", "--", *(f"{name}/SKILL.md" for name in found))
    for name in ("intake.py", "sync.py"):
        require(link_text(root / name) == f"skills-army-hq/scripts/{name}"
                and (root / name).is_file(), f"Missing or foreign manager entry: {name}")
    require(regular_bytes(root / "README.md") == regular_bytes(root / "skills-army-hq" / "README.md"),
            "Collection README differs from manager; refresh it on the publisher")
    state = {"schema": SCHEMA, "root": str(root), "collection": uuid.uuid4().hex,
             "skills": {name: source_record(root / name)[1] for name in found}, "links": {}}
    validate_history(root)
    print(json.dumps({"operation": "adopt-existing", "root": str(root), "skills": sorted(found), "apply": apply}))
    if apply:
        with locked(root):
            require(not (root / STATE).exists() and not (root / "targets.json").exists(),
                    "Local state appeared during adoption; inspect before retrying")
            require(inventory(root, {"skills": {}}) == found, "Payload changed during adoption")
            transact(root, state, defaults(), [], "adopt-existing", {"skills": sorted(found)})


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", default=default_root(),
                   help="Collection root (env: XYZ_SKILLS_ROOT)")
    p.add_argument("--apply", action="store_true", help="Apply the requested mutation; default is preview")
    p.add_argument("--dry-run", action="store_true", help="Write nothing")
    sub = p.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init")
    init.add_argument("--adopt-existing", action="store_true", help="Attach local state to a clean Pulse collection in place")
    sub.add_parser("activate-manager", help="Switch legacy collection entry links to the installed Skills Army HQ")
    add = sub.add_parser("add"); add.add_argument("source")
    update = sub.add_parser("update"); update.add_argument("name"); update.add_argument("--source")
    remove = sub.add_parser("remove"); remove.add_argument("name"); remove.add_argument("--allow-empty", action="store_true")
    for verb in ("list", "catalog", "recover"):
        sub.add_parser(verb)
    target = sub.add_parser("targets")
    target.add_argument("--id"); target.add_argument("--path")
    target.add_argument("--consumer", action="append", default=[])
    target.add_argument("--disable", action="store_true"); target.add_argument("--remove", action="store_true")
    note = sub.add_parser("prerequisite"); note.add_argument("name"); note.add_argument("text")
    return p


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        root = location(args.root)
        apply = args.apply and not args.dry_run
        if args.command == "init":
            if args.adopt_existing:
                adopt_existing(root, apply)
                return 0
            source = Path(__file__).resolve().parent.parent
            info, ignored = package_info(source)
            require(info["name"] == "skills-army-hq", f"Init needs the skills-army-hq manager, not {info['name']}: {source}")
            initial_digest = source_digest(source, ignored)
            require(not within(root, source) and not within(source, root) and root != source, "Source/collection overlap")
            if (root / STATE).exists():
                load(root)
                print("Collection already initialized")
                return 0
            require(not root.exists() or not any(root.iterdir()), f"Init requires empty folder: {root}")
            print_left_out(source, ignored)
            print(json.dumps({"operation": "init", "root": str(root), "manager": str(source), "apply": apply}))
            if not apply:
                return 0
            root.mkdir(parents=True, exist_ok=True)
            with locked(root):
                require(set(p.name for p in root.iterdir()) <= {".deploy-skills.lock"},
                        "Collection changed during init; inspect or recover")
                state = {"schema": SCHEMA, "root": str(root), "collection": uuid.uuid4().hex,
                         "skills": {"skills-army-hq": {**info, "source": str(source), "digest": initial_digest,
                                                      "updated": utc(), "prerequisites": []}}, "links": {}}
                action = stage_payload(root, source, None, initial_digest, info["name"], ignored)
                links = [{"kind": "link", "root": str(root), "name": f"{n}.py", "before": None,
                          "after": f"skills-army-hq/scripts/{n}.py"} for n in ("intake", "sync")]
                transact(root, state, defaults(), [action, *links], "init", {"manager_digest": initial_digest})
            return 0
        if args.command == "recover":
            receipt = validate_receipt(root, read_json(root / PENDING))
            print(json.dumps({"operation": "recover", "event": receipt.get("event"), "apply": apply}))
            if apply:
                with locked(root):
                    finish(root, read_json(root / PENDING))
            return 0
        state, config = load(root)
        if args.command == "list":
            found = inventory(root, state)
            print(json.dumps({"skills": found, "receipts": state["skills"], "targets": config}, indent=2))
            print_copies(root, state, config, found)
            return 0
        if args.command == "targets" and not args.id:
            print(json.dumps(config, indent=2)); return 0
        # Preview follows exactly the same validation path but never takes a write lock.
        with locked(root) if apply else contextlib.nullcontext():
            state, config = load(root)
            validate_history(root)
            # remove IS the acknowledgment path: several vanished payloads must not deadlock
            # each other (each remove still acknowledges exactly one; the rest keep blocking).
            found = inventory(root, state, list(state["skills"]) if args.command == "remove" else [])
            details, actions = {}, []
            owned_paths = ()
            # Only a clean tracked mirror belongs to this manager-update transaction.
            if args.command == "update" and args.name == "skills-army-hq":
                top = collection_repo(root)
                readme = root / "README.md"
                if top is not None and readme.is_file() and not readme.is_symlink():
                    rel_readme = Path(os.path.relpath(readme, top)).as_posix()
                    if (git_at(top, "ls-files", "--error-unmatch", "--", rel_readme).returncode == 0
                            and rel_readme not in dirty_paths(top)
                            and regular_bytes(readme) == regular_bytes(root / "skills-army-hq" / "README.md")):
                        owned_paths = (rel_readme,)
            if args.command == "activate-manager":
                require("skills-army-hq" in found, "Import skills-army-hq before activation")
                require(found["skills-army-hq"]["digest"] == state["skills"]["skills-army-hq"]["digest"],
                        "Manager differs from imported receipt")
                for name in ("intake.py", "sync.py"):
                    require((root / "skills-army-hq" / "scripts" / name).is_file(), "Incomplete manager")
                    actions.append({"kind": "link", "root": str(root), "name": name,
                                    "before": os.readlink(root / name), "after": f"skills-army-hq/scripts/{name}"})
                details = {"manager": "skills-army-hq", "actions": actions}
            elif args.command in ("add", "update"):
                raw = args.source if args.command == "add" else args.source or state["skills"].get(args.name, {}).get("source")
                require(raw, "No source receipt; provide --source")
                source, record, ignored = source_record(raw)
                name = record["name"]
                print_left_out(source, ignored)
                if args.command == "update":
                    require(name == safe_name(args.name) and name in found, "Update name/source mismatch or absent skill")
                require(not within(source, root) and not within(root, source) and source != root, "Source/collection overlap")
                require(name not in found or args.command == "update", f"Skill already exists: {name}; use update")
                before = found.get(name, {}).get("digest")
                held = state["skills"].get(name, {})
                receipt_only = before == record["digest"]
                if receipt_only and held.get("source") == record["source"] and held.get("digest") == before:
                    print(f"Unchanged: {name}"); return 0
                details = {"name": name, "source": str(source), "before": before, "after": record["digest"], "commit": record["commit"]}
                if receipt_only:
                    # GH-1306: identical bytes but no (or another) recorded source; record provenance, copy nothing.
                    details["receipt_only"] = True
                    if not apply:
                        print(f"skills-army-hq: will RECORD source {source} @ {record['commit'][:12]} for {name} "
                              "(payload already identical; nothing copied)", file=sys.stderr)
                elif apply:
                    if before:
                        details["backup"] = archive(root, root / name)
                    actions.append(stage_payload(root, source, before, record["digest"], name, ignored))
                else:
                    print(f"skills-army-hq: will COPY {source} @ {record['commit'][:12]} into {root / name}; "
                          "apps link to that copy, not to the source", file=sys.stderr)
                record["prerequisites"] = state["skills"].get(name, {}).get("prerequisites", [])
                state["skills"][name] = record
            elif args.command == "remove":
                name = safe_name(args.name)
                require(name != "skills-army-hq", "Disable targets and sync before retiring the manager; keep its recovery tools available")
                require(not any(os.readlink(root / entry).startswith(name + "/")
                                for entry in ("intake.py", "sync.py")), "Cannot remove the active manager")
                require(name in state["skills"] or name in found, f"Unknown skill: {name}")
                require(len(found.keys() - {name}) or args.allow_empty, "Removing final skill requires --allow-empty")
                details = {"name": name, "before": found.get(name, {}).get("digest"), "links": "run sync apply to withdraw owned links"}
                if name in found and apply:
                    details["backup"] = archive(root, root / name)
                    action = stage_payload(root, None, details["before"], None); action["name"] = name
                    actions.append(action)
                state["skills"].pop(name, None)
            elif args.command == "targets":
                require(NAME.fullmatch(args.id), "Invalid target id")
                previous = next((t for t in config["targets"] if t["id"] == args.id), None)
                config["targets"] = [t for t in config["targets"] if t["id"] != args.id]
                if not args.remove:
                    require(args.path or previous, "New target needs --path")
                    config["targets"].append({"id": args.id, "path": args.path or previous["path"],
                                              "consumers": args.consumer or (previous or {}).get("consumers", []),
                                              "enabled": not args.disable})
                validate_targets(root, config)
                details = {"targets": config["targets"]}
            elif args.command == "prerequisite":
                name = safe_name(args.name)
                require(name in state["skills"], "Skill must be adopted first")
                if args.text in state["skills"][name].get("prerequisites", []):
                    print("Prerequisite already recorded"); return 0
                state["skills"][name].setdefault("prerequisites", []).append(args.text)
                details = {"name": name, "prerequisite": args.text}
            elif args.command == "catalog":
                for name, info in found.items():
                    state["skills"].setdefault(name, {**info, "updated": utc(), "prerequisites": []})
                details = {"skills": sorted(found)}
            print(json.dumps({"operation": args.command, "apply": apply, **details}, indent=2))
            if apply:
                transact(root, state, config, actions, args.command, details)
                if args.command in ("add", "update", "remove") and not details.get("receipt_only"):
                    origin = f" from {Path(details['source']).name}@{details['commit'][:12]}" if details.get("commit") else ""
                    if owned_paths and regular_bytes(root / "README.md") != regular_bytes(root / "skills-army-hq" / "README.md"):
                        owned_paths = ()
                    result = commit_skill(root, details["name"], f"vendor: {args.command} {details['name']}{origin}", owned_paths)
                    if result and result["committed"]:
                        print(f"skills-army-hq: committed {details['name']} in {result['repo']} ({result['commit']}); "
                              "git-pulse pushes it on its next run", file=sys.stderr)
                    elif result:
                        print(f"skills-army-hq: WARN not committed in {result['repo']}: {result['reason']} — "
                              "commit by hand or the hourly pulse stays blocked", file=sys.stderr)
        return 0
    except (DeployError, OSError, ValueError, KeyError, TypeError, RuntimeError) as exc:
        print(f"skills-army-hq: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
