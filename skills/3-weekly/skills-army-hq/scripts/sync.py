#!/usr/bin/env python3
"""Preview/reconcile owned directory symlinks from a local Deployed Skills collection."""
from __future__ import annotations

import argparse
import contextlib
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import time
import uuid

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import intake as shared


def owned_record(root, state, target, name, previous=None):
    return {"collection": state["collection"], "root": str(target), "name": name,
            "text": str(root / name), **({"previous": previous} if previous is not None else {})}


# GH-660 remediation item 3: the collection is a distribution artifact of XYZ-forge's
# canonical skills/. A deploy that ships a vendored SKILL.md diverging from canonical is
# silent drift, so sync runs the forge-side checker (utils/py/skill_drift_check.py) and
# refuses --apply while any forge-owned skill is drifted. Only names present in the forge's
# skills/ are judged; collection-only skills stay informational ("unrecognized").
CHECKER = Path("utils") / "py" / "skill_drift_check.py"
PULSE_STALE_HOURS = 24


def canonical_root(explicit, config, state):
    """Resolve the XYZ-forge checkout whose skills/ is canonical for this collection.

    Order: --canonical, XYZ_FORGE_ROOT, targets.json "canonical", then the repository the
    manager itself was vendored from. An explicit setting that does not resolve is an error;
    a stale provenance path is skipped. Returns (path, origin) or (None, None)."""
    candidates = [("--canonical", explicit), ("XYZ_FORGE_ROOT", os.environ.get("XYZ_FORGE_ROOT")),
                  ('targets.json "canonical"', config.get("canonical")),
                  ("skills-army-hq provenance", state["skills"].get("skills-army-hq", {}).get("repository"))]
    for origin, raw in candidates:
        if not raw:
            continue
        path = Path(raw).expanduser()
        if (path / CHECKER).is_file() and (path / "skills").is_dir():
            return path.resolve(), origin
        shared.require(origin == "skills-army-hq provenance",
                       f"Canonical root from {origin} lacks {CHECKER} or skills/: {path}")
    return None, None


def drift_report(root, canonical):
    """Ingest the forge checker's --json; exit 0/1 are both reports, anything else is a failure."""
    run = subprocess.run([sys.executable, "-B", str(canonical / CHECKER), "--canonical", str(canonical),
                          "--collection", str(root), "--json"], text=True, capture_output=True)
    shared.require(run.returncode in (0, 1), f"skill_drift_check failed ({run.returncode}): {run.stderr.strip()}")
    report = json.loads(run.stdout)
    return {"canonical": str(canonical), "ok": [e["skill"] for e in report["ok"]],
            "drifted": [{"skill": e["skill"], "vendored_path": e["vendored_path"], "canonical_path": e["canonical_path"]}
                        for e in report["drifted"]],
            "unrecognized": [e["skill"] for e in report["unrecognized"]]}


def warn(warnings, message):
    """Loud and immediate (stderr) so a refusal that follows still shows every finding."""
    warnings.append(message)
    print(f"skills-army-hq sync: WARN {message}", file=sys.stderr)


def pulse_config_dir():
    raw = os.environ.get("GIT_PULSE_CONFIG_DIR") or os.environ.get("GIT_HISTORY_CONFIG_DIR")
    home = Path(os.environ.get("HOME") or Path.home()).expanduser()
    return Path(raw).expanduser() if raw else home / ".config" / "git-pulse"


def pulse_sync_repo(config_dir):
    """GH-960: read sync_repo_dir from config.sh without executing shell code; default to $CONFIG_DIR/repo."""
    cfg = config_dir / "config.sh"
    if not cfg.is_file() or cfg.is_symlink():
        return None
    raw = None
    for line in shared.regular_bytes(cfg).decode("utf-8", errors="replace").splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        m = shared.re.match(r"^(?:export\s+)?sync_repo_dir=(.*)$", s)
        if not m:
            continue
        try:
            tokens = shlex.split(m.group(1), comments=True)
            raw = tokens[0] if tokens else ""
        except ValueError:
            raw = m.group(1).split("#", 1)[0].strip().strip("\"'")
    home = str(Path(os.environ.get("HOME") or Path.home()).expanduser())
    if raw:
        for key, repl in (("${CONFIG_DIR}", str(config_dir)), ("$CONFIG_DIR", str(config_dir)),
                          ("${HOME}", home), ("$HOME", home)):
            raw = raw.replace(key, repl)
        if raw == "~" or raw.startswith("~/"):
            raw = home + raw[1:]
    return Path(raw).expanduser() if raw else config_dir / "repo"


def ahead_behind(repo):
    if repo is None or not repo.is_dir():
        return None, None
    head = shared.git_at(repo, "symbolic-ref", "-q", "--short", "HEAD")
    branch_ref = f"origin/{head.stdout.strip()}" if head.returncode == 0 and head.stdout.strip() else None
    for ref in ("@{upstream}", *((branch_ref,) if branch_ref else ()), "origin/HEAD", "origin/development", "origin/main", "origin/master", "FETCH_HEAD"):
        run = shared.git_at(repo, "rev-list", "--left-right", "--count", f"HEAD...{ref}")
        parts = run.stdout.split() if run.returncode == 0 else []
        if len(parts) == 2 and all(p.isdigit() for p in parts):
            return int(parts[0]), int(parts[1])
    return None, None


def remote_url(repo):
    if repo is None or not repo.is_dir():
        return None
    for cmd in (("remote", "get-url", "origin"), ("config", "--get", "remote.origin.url")):
        run = shared.git_at(repo, *cmd)
        if run.returncode == 0 and run.stdout.strip():
            return run.stdout.strip()
    remotes = shared.git_at(repo, "remote").stdout.split()
    if remotes:
        run = shared.git_at(repo, "remote", "get-url", remotes[0])
        if run.returncode == 0 and run.stdout.strip():
            return run.stdout.strip()
    return None


def normalize_remote(url):
    if not url:
        return None
    raw = url.strip().rstrip("/")
    local = (Path(raw[7:] if raw.startswith("file://") else raw).expanduser()
             if not raw.startswith(("http://", "https://", "ssh://", "git@")) else None)
    if local is not None and local.exists():
        return str(local.resolve())
    if raw.endswith(".git"):
        raw = raw[:-4]
    for pattern in (r"^(?:ssh://)?git@([^:/]+)[:/](.+)$", r"^https?://([^/]+)/(.+)$"):
        m = shared.re.match(pattern, raw)
        if m:
            return f"{m.group(1).lower()}/{m.group(2)}"
    return raw


def fetch_age_hours(top):
    run = shared.git_at(top, "rev-parse", "--git-dir")
    if run.returncode != 0 or not run.stdout.strip():
        return None
    fetch_head = (top / run.stdout.strip()) / "FETCH_HEAD"
    if not fetch_head.is_file() or fetch_head.is_symlink():
        return None
    return max(0.0, (time.time() - fetch_head.stat().st_mtime) / 3600.0)


def fmt_ahead_behind(ahead, behind):
    return f"{ahead} ahead, {behind} behind origin" if ahead is not None and behind is not None else "ahead/behind origin unknown"


def repo_health(root, warnings):
    """GH-993 / GH-960: detect dirty, detached, stale or duplicate-clone Pulse collections."""
    config_dir = pulse_config_dir()
    cfg = config_dir / "config.sh"
    writer_raw = pulse_sync_repo(config_dir)
    if writer_raw is None:
        warn(warnings, f"duplicate-clone check skipped: no git-pulse config at {cfg}")
    top = shared.collection_repo(root)
    if top is None:
        return None
    dirty = shared.dirty_paths(top)
    head = shared.git_at(top, "symbolic-ref", "-q", "--short", "HEAD")
    branch = head.stdout.strip() if head.returncode == 0 else "HEAD"
    ahead, behind = ahead_behind(top)
    fetch_age_h = fetch_age_hours(top)
    if dirty:
        warn(warnings, f"collection repo {top} has {len(dirty)} uncommitted path(s) (git-pulse refuses to sync "
                       f"over them): {', '.join(dirty[:5])}{' …' if len(dirty) > 5 else ''}")
    if branch == "HEAD":
        warn(warnings, f"collection repo {top} is on a detached HEAD (stuck rebase?)")
    stale = bool(behind or (fetch_age_h is not None and fetch_age_h >= PULSE_STALE_HOURS))
    if behind:
        warn(warnings, f"STALE_PULSE_COLLECTION: collection repo {top} is {behind} commit(s) behind its upstream "
                       f"(as of the last fetch) — fast-forward {top} (git -C {shlex.quote(str(top))} pull --ff-only), "
                       f"then run intake.py --apply catalog and sync.py --apply (see references/recovery.md)")
    elif fetch_age_h is not None and fetch_age_h >= PULSE_STALE_HOURS:
        warn(warnings, f"STALE_PULSE_COLLECTION: collection repo {top} last fetched {int(fetch_age_h)}h ago "
                       f"(>= {PULSE_STALE_HOURS}h threshold) — fast-forward {top} "
                       f"(git -C {shlex.quote(str(top))} pull --ff-only), then run intake.py --apply catalog "
                       f"and sync.py --apply (see references/recovery.md)")
    writer_top = None
    duplicate = False
    if writer_raw is not None:
        writer_top = (shared.collection_repo(writer_raw) or writer_raw.resolve()) if writer_raw.exists() else Path(os.path.abspath(writer_raw))
        c_remote, w_remote = remote_url(top), remote_url(writer_top)
        c_norm, w_norm = normalize_remote(c_remote), normalize_remote(w_remote)
        if writer_top != top and c_norm and c_norm == w_norm:
            duplicate = True
            w_ahead, w_behind = ahead_behind(writer_top)
            warn(warnings,
                 f"DUPLICATE_PULSE_CLONE: git-pulse maintains {writer_top} ({fmt_ahead_behind(w_ahead, w_behind)}) "
                 f"while skill links read {root} in {top} ({fmt_ahead_behind(ahead, behind)}) for remote {c_remote} — "
                 f"remediation: (1) point sync_repo_dir in {cfg} at {top}; "
                 f"(2) fast-forward {top} (git -C {shlex.quote(str(top))} pull --ff-only); "
                 f"(3) check {writer_top} for local changes, stashes, unpushed commits and ignored files, then retire it; "
                 f"(4) run intake.py --apply catalog and sync.py --apply (see references/recovery.md)")
    return {"path": str(top), "dirty": dirty, "branch": branch, "ahead": ahead, "behind": behind,
            "pulse_config": str(cfg) if writer_raw is not None else None,
            "pulse_sync_repo": str(writer_top) if writer_top is not None else None,
            "duplicate_pulse_clone": duplicate, "stale_pulse_collection": stale}


def drift_gate(root, state, config, found, explicit, apply, allow_drift, warnings):
    """WARN on every drifted forge-owned skill; REFUSE an apply that would deploy one."""
    canonical, origin = canonical_root(explicit, config, state)
    if canonical is None:
        warn(warnings, "drift check skipped: no canonical XYZ-forge root resolved "
                       "(set --canonical, XYZ_FORGE_ROOT, or targets.json \"canonical\")")
        return None
    top = shared.collection_repo(canonical)
    canonical_top = top if top == canonical else None
    if canonical_top is None:
        ahead, behind, branch, tracked = None, None, None, False
    else:
        ahead, behind = ahead_behind(canonical_top)
        head = shared.git_at(canonical_top, "symbolic-ref", "-q", "--short", "HEAD")
        branch = (head.stdout.strip() or "HEAD") if head.returncode == 0 else "HEAD"
        upstream = shared.git_at(canonical_top, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{upstream}")
        tracked = branch != "HEAD" and upstream.returncode == 0 and bool(upstream.stdout.strip())
    if behind:
        quoted = shlex.quote(str(canonical_top))
        if not tracked:
            if branch == "HEAD":
                remedy = (f"check out an up-to-date tracked branch in {quoted} (HEAD is detached) "
                          f"or point --canonical / XYZ_FORGE_ROOT / targets.json \"canonical\" at a current checkout")
            else:
                remedy = (f"switch {quoted} to an up-to-date tracked checkout (branch {branch} has no configured upstream) "
                          f"or point --canonical / XYZ_FORGE_ROOT / targets.json \"canonical\" at a current checkout")
        elif ahead:
            remedy = (f"reconcile or fast-forward it (git -C {quoted} pull --ff-only will refuse "
                      f"while {ahead} commit(s) ahead) or point --canonical / XYZ_FORGE_ROOT / "
                      f"targets.json \"canonical\" at a current checkout")
        else:
            remedy = (f"fast-forward it (git -C {quoted} pull --ff-only) or point --canonical / "
                      f"XYZ_FORGE_ROOT / targets.json \"canonical\" at a current checkout")
        warn(warnings,
             f"STALE_CANONICAL_FORGE: canonical XYZ-forge checkout {canonical} "
             f"(from {origin}, branch {branch or 'unknown'}, {fmt_ahead_behind(ahead, behind)}) "
             f"is {behind} commit(s) behind its upstream (as of the last fetch) — "
             f"skipping drift comparison and re-vendor commands to avoid downgrades; {remedy}")
        deploying = any(t["enabled"] for t in config["targets"])
        if apply and deploying and not allow_drift:
            shared.require(False,
                           f"REFUSED: canonical XYZ-forge checkout {canonical} is {behind} commit(s) behind "
                           f"its upstream; drift cannot be verified — update {canonical}, pass a current "
                           f"--canonical, or deploy with --allow-drift (loudly)")
        if apply and deploying and allow_drift:
            warn(warnings,
                 f"--allow-drift: deploying without drift verification because canonical {canonical} "
                 f"is {behind} commit(s) behind its upstream")
        return {"canonical": str(canonical), "origin": origin, "branch": branch,
                "ahead": ahead, "behind": behind, "stale_canonical": True,
                "skipped": "STALE_CANONICAL_FORGE"}
    drift = {**drift_report(root, canonical), "origin": origin, "branch": branch,
             "ahead": ahead, "behind": behind, "stale_canonical": False}
    drifted = [e for e in drift["drifted"] if e["skill"] in found]
    for entry in drifted:
        remedy = (f"python3 {shlex.quote(str(root / 'intake.py'))} --root {shlex.quote(str(root))} --apply "
                  f"update {entry['skill']} --source {shlex.quote(str(Path(entry['canonical_path']).parent))}")
        warn(warnings, f"DRIFTED {entry['skill']}: vendored {entry['vendored_path']} != canonical "
                       f"{entry['canonical_path']} — re-vendor: {remedy}")
    deploying = any(t["enabled"] for t in config["targets"])
    if apply and drifted and deploying and not allow_drift:
        names = ", ".join(e["skill"] for e in drifted)
        shared.require(False, f"REFUSED: deploy would ship drifted vendored SKILL.md for {names}; "
                              f"canonical is {canonical / 'skills'} — re-vendor from it (or --allow-drift, loudly)")
    if apply and drifted and allow_drift:
        warn(warnings, f"--allow-drift: deploying {len(drifted)} drifted skill(s) against canonical {canonical}")
    return drift


def retire_legacy(root, path, parent, name, found, archive_directories, apply):
    """A real folder where the managed link belongs (GH-1309): archive it, then the link takes its place.

    Unlike --retire-trinity the content may differ from the managed copy, because a stale
    installer copy is the case this exists for. The selection is explicit per skill, the folder
    is always archived (verified ZIP plus retained staging), and the preview says whether it differs.
    """
    shared.require(archive_directories, f"Real legacy folder preserved; explicitly select --archive-legacy: {path}")
    shared.skill_info(path)  # a valid skill folder whose frontmatter name is the folder name
    before = shared.digest(path)
    change = {"migrate_legacy": str(path), "digest": before, "matches_managed": before == found["digest"]}
    actions = []
    if apply:
        change["backup"] = shared.archive(root, path)
        stage = shared.location(root / ".staging" / uuid.uuid4().hex)
        stage.mkdir(parents=True)
        shared.require(path.stat().st_dev == stage.stat().st_dev,
                       "Legacy folder is on a different filesystem; archive retained, folder preserved")
        actions.append({"kind": "retire-directory", "name": name, "root": str(parent),
                        "op": stage.name, "before": before, "after": None})
    return actions, change


def reconcile(root, state, config, found, adopt=(), migrate=(), migrate_from=None,
              legacy=(), archive_directories=False, apply=False):
    """Plan only; unexpected entries are errors, not implicit ownership grants."""
    targets = sorted({shared.location(t["path"]) for t in config["targets"] if t["enabled"]})
    desired = {str(target / name): (target, name) for target in targets for name in found}
    actions, errors, changes = [], [], []
    migrate_from = migrate_from or {}
    matched = set()
    for key in sorted(set(desired) | set(state["links"])):
        receipt = state["links"].get(key)
        parent, name = desired.get(key, (Path(receipt["root"]), receipt["name"])) if receipt else desired[key]
        path = parent / name
        wanted = str(root / name) if key in desired else None
        try:
            shared.location(parent)
            retire = []
            if name in legacy and key in desired and path.is_dir() and not path.is_symlink():
                matched.add(name)
                shared.require(name in state["skills"],
                               f"{name} is not recorded in the collection. Adopt it first with "
                               f"`intake.py update {name} --source <local-skill-folder>` "
                               "(pass --apply before update to record it; matching payloads are receipt-only).")
                retire, change = retire_legacy(root, path, parent, name, found[name], archive_directories, apply)
                changes.append(change)
                current = None  # the retire action runs first, so the link sees a free path
            else:
                current = shared.link_text(path)
            if receipt:
                shared.require(current in (None, receipt["text"]), f"Lost ownership; retargeted link preserved: {path}")
            elif current is not None:
                if current == wanted:
                    shared.require(name in adopt, f"Correct but unowned link; explicitly --adopt {name}: {path}")
                    changes.append({"adopt": key})
                else:
                    shared.require(name in migrate or name in migrate_from,
                                   f"Foreign link preserved; review before explicit migration: {path}")
                    source = migrate_from.get(name) or state["skills"].get(name, {}).get("source")
                    shared.require(source and path.resolve(strict=True) == Path(source).resolve(strict=True),
                                   f"Migration must match the explicitly selected local source: {path}")
                    if name not in migrate_from:
                        linked = path.resolve()
                        shared.require(shared.digest(linked, shared.package_info(linked)[1]) == found[name]["digest"],
                                       f"Migration source differs from copied payload: {path}")
                    changes.append({"migrate": key, "previous": current})
            if current != wanted:
                actions.extend(retire)
                actions.append({"kind": "link", "root": str(parent), "name": name,
                                "before": current, "after": wanted})
            if wanted is None:
                if receipt:
                    del state["links"][key]
                    if current is None:
                        changes.append({"withdraw_missing": key})
            else:
                state["links"][key] = receipt or owned_record(root, state, parent, name, current)
        except (shared.DeployError, OSError, RuntimeError) as exc:
            errors.append({"path": key, "error": str(exc)})
    for name in sorted(set(legacy) - matched):
        errors.append({"path": name, "error": f"No real legacy folder named {name} in an enabled target; nothing to migrate"
                       if name in found else f"Not a deployed skill: {name}"})
    return actions, errors, changes


def retirement(root, state, config, source_arg, archive_directories, apply):
    """Explicit old-name migration only, not a generic foreign-entry deletion switch."""
    source, source_receipt, _ = shared.source_record(source_arg)
    shared.require(source_receipt["name"] == "skills-sync-trinity", "Expected retired skills-sync-trinity source")
    actions, errors, changes = [], [], []
    for parent in sorted({shared.location(t["path"]) for t in config["targets"] if t["enabled"]}):
        path = parent / "skills-sync-trinity"
        if not path.exists() and not path.is_symlink():
            continue
        try:
            shared.require(shared.link_text(parent / "skills-army-hq") == str(root / "skills-army-hq")
                           and (parent / "skills-army-hq" / "scripts" / "sync.py").is_file(),
                           f"Install and verify skills-army-hq first: {parent}")
            if path.is_symlink():
                before = os.readlink(path)
                shared.require(path.resolve(strict=False) == source, f"Unrelated legacy link preserved: {path}")
                actions.append({"kind": "link", "root": str(parent), "name": path.name,
                                "before": before, "after": None})
                changes.append({"retired": str(path), "previous": before})
            else:
                shared.require(archive_directories, f"Real legacy folder preserved; explicitly select --archive-legacy: {path}")
                shared.require(shared.skill_info(path)["name"] == path.name
                               and shared.digest(path) == source_receipt["digest"],
                               f"Legacy directory does not match selected source: {path}")
                change = {"retired": str(path), "digest": source_receipt["digest"]}
                if apply:
                    change["backup"] = shared.archive(root, path)
                    stage = shared.location(root / ".staging" / uuid.uuid4().hex)
                    stage.mkdir(parents=True)
                    shared.require(path.stat().st_dev == stage.stat().st_dev,
                                   "Legacy folder is on a different filesystem; archive retained, folder preserved")
                    actions.append({"kind": "retire-directory", "name": path.name, "root": str(parent),
                                    "op": stage.name, "before": source_receipt["digest"], "after": None})
                changes.append(change)
        except (shared.DeployError, OSError, RuntimeError) as exc:
            errors.append({"path": str(path), "error": str(exc)})
    return actions, errors, changes


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", default=shared.default_root(),
                   help="Collection root (env: XYZ_SKILLS_ROOT)")
    p.add_argument("--apply", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--status", action="store_true", help="Read-only reconciliation report")
    p.add_argument("--adopt", action="append", default=[], metavar="SKILL")
    p.add_argument("--migrate", action="append", default=[], metavar="SKILL")
    p.add_argument("--migrate-from", action="append", default=[], metavar="SKILL=LOCAL_SOURCE",
                   help="Explicitly replace a selected alternative source link; preserve old link text")
    p.add_argument("--retire-trinity", metavar="LOCAL_SOURCE", help="Withdraw only the known replaced skill")
    p.add_argument("--migrate-legacy", action="append", default=[], metavar="SKILL",
                   help="Replace a real legacy folder in an app root with the managed link; requires --archive-legacy")
    p.add_argument("--archive-legacy", action="store_true",
                   help="Explicitly archive a real legacy folder (--retire-trinity: must match the source; "
                        "--migrate-legacy: may differ from the managed copy)")
    p.add_argument("--canonical", metavar="FORGE_ROOT",
                   help="XYZ-forge checkout whose skills/ is canonical (else XYZ_FORGE_ROOT, targets.json \"canonical\")")
    p.add_argument("--allow-drift", action="store_true",
                   help="Deploy despite drifted vendored skills or skipped verification on a stale canonical checkout; warnings are still reported and recorded")
    args = p.parse_args(argv)
    try:
        root = shared.location(args.root)
        apply = args.apply and not args.dry_run and not args.status
        for name in args.adopt + args.migrate + args.migrate_legacy:
            shared.safe_name(name)
        migrate_from = {}
        for selection in args.migrate_from:
            name, separator, raw = selection.partition("=")
            shared.require(separator and raw, "--migrate-from requires SKILL=LOCAL_SOURCE")
            shared.safe_name(name)
            source = Path(raw).expanduser().resolve(strict=True)
            shared.require(name not in migrate_from
                           and shared.skill_info(source, require_folder_name=False)["name"] == name,
                           "Duplicate or mismatched alternative source")
            # The prior instructions may differ from the new copy. Only inspect its
            # identity here: explicit selection retires a link, never copies its payload.
            run = shared.subprocess.run(["git", "--no-optional-locks", "-C", str(source),
                                         "rev-parse", "--show-toplevel"], text=True, capture_output=True)
            top = Path(run.stdout.strip()).resolve() if run.returncode == 0 else None
            shared.require(top and (source == top or source.name == name and shared.within(source, top)),
                           "Alternative source must be a skill folder inside a local Git repo, or its top folder")
            migrate_from[name] = str(source)
        shared.load(root)
        with shared.locked(root) if apply else contextlib.nullcontext():
            state, config = shared.load(root)
            shared.validate_history(root)
            found = shared.inventory(root, state)
            warnings, drift = [], None
            if args.retire_trinity:
                shared.require(not args.migrate_legacy, "--migrate-legacy cannot be combined with --retire-trinity")
                actions, errors, changes = retirement(root, state, config, args.retire_trinity,
                                                     args.archive_legacy, apply)
            else:
                shared.require(not args.archive_legacy or args.migrate_legacy,
                               "--archive-legacy requires --retire-trinity or --migrate-legacy")
                drift = drift_gate(root, state, config, found, args.canonical, apply, args.allow_drift, warnings)
                actions, errors, changes = reconcile(root, state, config, found, args.adopt, args.migrate, migrate_from,
                                                     args.migrate_legacy, args.archive_legacy, apply)
            repo = repo_health(root, warnings)
            result = {"apply": apply, "skills": sorted(found), "actions": actions, "changes": changes,
                      "errors": errors, "warnings": warnings, "drift": drift, "repo": repo,
                      "prerequisites": {n: r.get("prerequisites", []) for n, r in state["skills"].items()}}
            print(json.dumps(result, indent=2))
            if args.status:
                shared.print_copies(root, state, config, found)
            if apply and (actions or changes or errors):
                shared.transact(root, state, config, actions, "sync-partial" if errors else "sync", result)
            return 2 if errors else 0
    except (shared.DeployError, OSError, ValueError, KeyError, TypeError, RuntimeError) as exc:
        print(f"skills-army-hq sync: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
