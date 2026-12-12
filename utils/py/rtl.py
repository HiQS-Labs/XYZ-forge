import atexit
import contextlib
import datetime
import fcntl
import glob
import hashlib
import json
import uuid
import os
import re
import shlex
import shutil
import signal
import subprocess
import tempfile
import sys
import time

# GH-1399: canonical lane accounting remains one file, one line per consumed fire.
ATTEMPT_CONTEXT_ENV = "XYZ_ATTEMPT_CONTEXT"
ATTEMPT_SCHEMA = "xyz-attempt@1"


def attempt_git(root, *args):
    return subprocess.check_output(["git", "-C", os.fspath(root), *args],
                                   text=True, stderr=subprocess.PIPE).strip()


def attempt_origin(root, seen=None):
    root = os.path.realpath(root)
    seen = set(seen or ())
    if root in seen or len(seen) >= 8:
        raise ValueError("local Git origin identity is cyclic or too deep")
    seen.add(root)
    try:
        url = attempt_git(root, "remote", "get-url", "origin")
    except subprocess.CalledProcessError:
        common = attempt_git(root, "rev-parse", "--git-common-dir")
        identity = "local:" + os.path.realpath(os.path.join(root, common))
        return hashlib.sha256(identity.encode()).hexdigest()
    if not os.path.isabs(url) and ":" not in url:
        local = os.path.join(root, url)
        if os.path.isdir(local):
            url = local
    return attempt_origin_url(url, seen)


def attempt_origin_url(url, seen=None):
    # Local clones retain their source's configured identity, without network access.
    local = url[7:] if url.startswith("file://") else url
    if os.path.isdir(local):
        return attempt_origin(local, seen)
    # Persist a comparison digest, never a URL that might contain credentials.
    url = url.rstrip("/")
    url = re.sub(r"^https?://[^/@]+@", "https://", url)
    url = re.sub(r"^git@([^:]+):", r"https://\1/", url)
    return hashlib.sha256(re.sub(r"\.git$", "", url).encode()).hexdigest()


@contextlib.contextmanager
def lane_attempt_lock(record):
    os.makedirs(os.path.dirname(record), exist_ok=True)
    lock_dir = os.path.join(os.path.dirname(os.path.dirname(record)), "attempt-locks")
    os.makedirs(lock_dir, exist_ok=True)
    with open(os.path.join(lock_dir, os.path.basename(record) + ".lock"), "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def lane_attempt_path(root, raw):
    key = re.sub(r"[^A-Za-z0-9._-]", "_", raw)
    if not key or key in (".", ".."):
        raise ValueError("attempt task identity is empty or invalid")
    return os.path.join(os.path.realpath(root), ".tick", "attempts", key)


def lane_attempt_reserve(root, raw, target_root, cap=2, force=False, check_only=False,
                         kind="lane"):
    path = lane_attempt_path(root, raw)
    target_root = os.path.realpath(target_root)
    if check_only:
        try:
            with open(path) as f:
                return sum(1 for _ in f), None
        except FileNotFoundError:
            return 0, None
    with lane_attempt_lock(path):
        try:
            with open(path) as f:
                lines = f.readlines()
        except FileNotFoundError:
            lines = []
        count = len(lines)  # Legacy timestamp rows still consume exactly one attempt.
        if lines:
            try:
                last = json.loads(lines[-1])
            except ValueError:
                last = None
            if isinstance(last, dict) and last.get("schema") == ATTEMPT_SCHEMA and last.get("state") == "completed":
                raise ValueError("completed reservation awaits archival; retry attempt-finish before starting another budget")
        if count >= int(cap) and not force:
            return count, None
        if check_only:
            return count, None
        row = {"schema": ATTEMPT_SCHEMA, "id": uuid.uuid4().hex,
               "task": raw, "kind": kind, "state": "active",
               "started": datetime.datetime.now(datetime.timezone.utc).isoformat(),
               "target_root": target_root, "origin": attempt_origin(target_root),
               "branch": attempt_git(target_root, "branch", "--show-current"),
               "start_sha": attempt_git(target_root, "rev-parse", "HEAD")}
        with open(path, "a") as f:
            if lines and not lines[-1].endswith("\n"):
                f.write("\n")
            f.write(json.dumps(row, sort_keys=True) + "\n")
            f.flush()
            os.fsync(f.fileno())
    context = {"kind": kind, "record": path, "id": row["id"]}
    os.environ[ATTEMPT_CONTEXT_ENV] = json.dumps(context)
    return count + 1, context


def lane_attempt_row(context):
    path = context.get("record", "")
    if not os.path.isabs(path) or not context.get("id"):
        raise ValueError("attempt context requires an absolute record and reservation id")
    matches = []
    with open(path) as f:
        lines = f.readlines()
        for index, line in enumerate(lines):
            try:
                row = json.loads(line)
            except ValueError:
                continue  # Historical timestamp lines are counts, never qualification proof.
            if isinstance(row, dict) and row.get("id") == context["id"]:
                matches.append((index, row))
    if len(matches) != 1 or matches[0][1].get("schema") != ATTEMPT_SCHEMA:
        raise ValueError("reservation is missing, duplicated or has an unsupported schema")
    index, row = matches[0]
    if row.get("state") == "active" and index != len(lines) - 1:
        raise ValueError("active reservation was superseded by a later consumed attempt")
    if (not isinstance(row.get("id"), str) or not re.fullmatch(r"[0-9a-f]{32}", row["id"])
            or row.get("kind") not in ("lane", "manual")
            or not isinstance(row.get("task"), str) or not row["task"]
            or not isinstance(row.get("branch"), str)
            or not isinstance(row.get("origin"), str) or not re.fullmatch(r"[0-9a-f]{64}", row["origin"])
            or not isinstance(row.get("start_sha"), str) or not re.fullmatch(r"[0-9a-f]{40,64}", row["start_sha"])
            or row.get("state") not in ("active", "completed", "failed")
            or not isinstance(row.get("target_root"), str) or not os.path.isabs(row["target_root"])):
        raise ValueError("malformed canonical reservation metadata")
    datetime.datetime.fromisoformat(row["started"])
    return row


def lane_attempt_finish(context, outcome, sha=None, archive=False, attestation=None):
    path = context["record"]
    if os.path.basename(os.path.dirname(path)) != "attempts":
        raise ValueError("archived attempt bytes are immutable")
    with lane_attempt_lock(path):
        row = lane_attempt_row(context)
        with open(path) as f:
            lines = f.readlines()
        last = json.loads(lines[-1])
        if not isinstance(last, dict) or last.get("id") != row["id"]:
            raise ValueError("cannot finish a superseded reservation")
        # The state moves only forward: a concurrent finish may already have closed this row.
        # A completed row may be re-finished as the same candidate while its archive is pending.
        if row["state"] == "failed" or (row["state"] == "completed" and (
                outcome != "completed" or (sha and row.get("candidate") != sha))):
            raise ValueError(f"reservation already finished as {row['state']}")
        row["state"] = outcome
        if outcome != "active":
            row.setdefault("finished", datetime.datetime.now(datetime.timezone.utc).isoformat())
        if attestation:
            row["attestation"] = os.path.realpath(attestation)
        if sha:
            row["candidate"] = sha
        for n, line in enumerate(lines):
            try:
                old = json.loads(line)
            except ValueError:
                continue
            if isinstance(old, dict) and old.get("id") == row["id"]:
                lines[n] = json.dumps(row, sort_keys=True) + "\n"
        fd, tmp = tempfile.mkstemp(prefix=".attempt-", dir=os.path.dirname(path))
        try:
            with os.fdopen(fd, "w") as f:
                f.writelines(lines)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, path)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)
        if archive:
            archive_lane_attempts(path, _locked=True)
    return row


def archive_lane_attempts(attempts_file, *, _locked=False):
    if not os.path.exists(attempts_file):
        return _resume_archived_approval(attempts_file)
    canonical = (os.path.basename(os.path.dirname(attempts_file)) == "attempts" and
                 os.path.basename(os.path.dirname(os.path.dirname(attempts_file))) == ".tick")
    with (contextlib.nullcontext() if _locked or not canonical else lane_attempt_lock(attempts_file)):
        return _archive_lane_attempts(attempts_file)


def lane_attempt_archives(attempts_file, context):
    """Archived copies of this reservation's budget: [(archive path, row)]."""
    history = os.path.join(os.path.dirname(os.path.dirname(attempts_file)), "attempt-history")
    found = []
    for candidate in glob.glob(os.path.join(glob.escape(history), glob.escape(os.path.basename(attempts_file)) + "-*", "attempts")):
        try:
            found.append((candidate, lane_attempt_row(dict(context, record=candidate, archived=True))))
        except (OSError, ValueError):
            continue
    return found


def _read_approval(context):
    # The protected approval this reservation is linked to, checked before any archive move.
    with open(context["attestation"]) as f:
        approved = json.load(f)
    if not isinstance(approved, dict) or approved.get("attempt_context", {}).get("id") != context["id"]:
        raise ValueError("approval reservation changed before archive")
    return approved


def _bind_archived_approval(approved, context):
    # Update the existing protected approval, never the immutable archive.
    import relay_attest
    approved["attempt_context"] = context
    relay_attest.write(approved)


def _resume_archived_approval(attempts_file):
    """Finish an approval update left pending after the archive rename (the live file is gone)."""
    raw = os.environ.get(ATTEMPT_CONTEXT_ENV)
    context = json.loads(raw) if raw else None
    if not (context and context.get("record") == os.path.abspath(attempts_file) and context.get("attestation")):
        return None
    found = lane_attempt_archives(os.path.abspath(attempts_file), context)
    if len(found) != 1:
        return None
    approved = _read_approval(context)
    context = dict(context, record=os.path.abspath(found[0][0]), archived=True)
    _bind_archived_approval(approved, context)
    os.environ[ATTEMPT_CONTEXT_ENV] = json.dumps(context)
    return context["record"]


def _archive_lane_attempts(attempts_file):
    """Preserve a successful budget before resetting it (caller holds driver lock).

    History is passive evidence, never input to the live attempt cap. A unique
    directory keeps repeated successes distinct; rename preserves the exact bytes.
    On any failure the live file remains and the caller must report the error.
    """
    if not os.path.exists(attempts_file):
        return None
    raw = os.environ.get(ATTEMPT_CONTEXT_ENV)
    context = json.loads(raw) if raw else None
    approved = None
    if context and context.get("record") == os.path.abspath(attempts_file):
        lane_attempt_row(context)
        if context.get("attestation"):
            approved = _read_approval(context)   # refuse before the rename, not after it
    history = os.path.join(os.path.dirname(os.path.dirname(attempts_file)), "attempt-history")
    os.makedirs(history, exist_ok=True)
    archive_dir = tempfile.mkdtemp(prefix=os.path.basename(attempts_file) + "-", dir=history)
    archive = os.path.join(archive_dir, "attempts")
    os.rename(attempts_file, archive)
    if context:
        if context.get("record") == os.path.abspath(attempts_file):
            context["record"] = os.path.abspath(archive)
            context["archived"] = True
            os.environ[ATTEMPT_CONTEXT_ENV] = json.dumps(context)
            if approved is not None:
                # A failure here is retried by _resume_archived_approval from the approval's
                # own (still live-path) reference; the archived bytes are never touched.
                _bind_archived_approval(approved, context)
    return archive


# GH-375 — agy's auth pre-flight cannot decide on exit status alone. `agy whoami` EXITS 0 while
# failing to run at all when there is no TTY ("CLI error: bubbletea: error opening TTY: ... open
# /dev/tty: device not configured"), and every marathon or driven relay turn is headless, so that is
# the NORMAL path under automation rather than an edge case. Both callers (agy-turn.py, consult.py)
# had the same shape and the same hole, so the verdict lives here once rather than in two copies
# that can drift.
#
# Matched as line PREFIXES, not as a bare "error" substring anywhere in the output. `whoami` prints
# ACCOUNT IDENTITY on success — a substring test would fail any lane whose handle, org, or banner
# happens to contain "error", and a false failure stops the run outright, which is a worse outcome
# than the bug being fixed. The TTY signature is matched separately: it is the exact shape the issue
# reports and it does not necessarily carry an error prefix.
# GH-375 follow-up. AGY_AUTH_TIMEOUT_S defaulted to 5 while `agy whoami` cost 1.3-2.3s idle on the
# reference machine — under 2x headroom, and concurrent load closed it twice. The second time was AFTER
# the timeout branch was taught to reclassify a TTY-diagnosed timeout as unverifiable: the probe was
# killed before it could FLUSH its diagnostic, so the capture was empty, the reclassification had
# nothing to match on, and the lane was blocked anyway. That flush race was predicted by one reviewer
# and dismissed by another (and by me) as bounded; it then fired in the next consult and cost the agy
# seat. Observed, so no longer a judgement call.
#
# 20s is chosen against the measurement, not by feel: ~9x the worst idle probe, which leaves room for
# the load that closed a 2x margin. The cost is bounded and lands only on a genuine interactive-login
# hang, which now takes 20s to reject instead of 5 — a rare path, and rejecting it late is cheaper than
# blocking a working lane. Same reasoning as GH-457's tiers: size a cap against what the thing actually
# costs, not against a number that looks tidy.
AGY_AUTH_TIMEOUT_DEFAULT_S = 20
WORST_OBSERVED_WHOAMI_S = 2.3   # 1.3 / 1.9 / 2.3 measured idle, 2026-08-09

AGY_AUTH_ERROR_PREFIXES = ("cli error:", "error:", "panic:", "fatal:")
# "error entering raw mode" is the same TTY failure spelled differently. agy 1.1.16 dropped the
# bubbletea wording; measured on Linux 2026-08-20, `agy whoami` eventually prints
# "CLI error: error entering raw mode: input/output error" instead. Same cause, same verdict.
AGY_AUTH_TTY_MARKERS = ("could not open tty", "error opening tty", "error entering raw mode")
# #130: a CLI that rejects the `whoami` SUBCOMMAND ITSELF is the wrong instrument, not a failed
# login. agy 1.1.18 (measured 2026-08-21) has no `whoami` and exits 2 with
# `Error: unexpected argument "whoami".` — which carries the `error:` prefix, so without this
# earlier check the probe output reads as a credentials failure and kills a lane whose auth was
# never in question. Same epistemics as the TTY markers: the probe could not run, so it
# established nothing either way -> unverifiable, non-blocking. Matched as substrings on the
# lowercased line because clap's wording varies across versions/derivatives; each marker is
# specific enough that a successful `whoami` (which prints account identity) cannot contain it.
AGY_AUTH_USAGE_MARKERS = ("unexpected argument", "unexpected subcommand", "unrecognized subcommand",
                          "unknown command", "invalid subcommand", "unknown flag")

# The control sequences a full-screen TUI writes when it SEIZES the terminal: enable the alternate
# screen buffer, hide the cursor, enable bracketed paste. Nothing but a terminal takeover emits
# these, which is what makes them positive evidence of the TTY cause rather than a broad "looks
# odd" test.
AGY_TUI_TAKEOVER_MARKERS = ("\x1b[?1049h", "\x1b[?25l", "\x1b[?2004h")

#: CSI / OSC / two-character escape sequences, so what a human would actually have read is what is
#: left behind.
_ANSI_ESCAPE_RE = re.compile(r"\x1b(?:\[[0-?]*[ -/]*[@-~]|\][^\x07\x1b]*(?:\x07|\x1b\\)|[@-Z\\-_])")


def strip_ansi(text):
    """Remove terminal escape sequences, leaving only what was legible on screen."""
    return _ANSI_ESCAPE_RE.sub("", text)


def agy_tui_takeover_only(output):
    """True when the capture is a TUI seizing the terminal and NOTHING readable.

    agy 1.1.16 (measured on Linux, 2026-08-20) changed the shape of the headless `whoami` failure
    that GH-375 and its follow-up were written against. It no longer exits 0 with a TTY error and it
    no longer prints one promptly. `whoami` is not a subcommand in this version at all — the
    subcommand list is agent/agents/changelog/help/install/mcp/models/plugin/plugins/update — so the
    argument falls through to the INTERACTIVE TUI, which writes its terminal-takeover sequences and
    then blocks. It also ignores SIGTERM: `timeout 8 agy whoami` was measured still alive at 248s.

    So the capture at timeout is a run of escape codes and no text. Under the pre-existing rule that
    is "a timeout with no TTY diagnostic" -> fatal, and the agy lane is blocked on a machine where
    `agy -p` answers correctly in 14s. That is precisely the false-block direction GH-375 and its
    follow-up both exist to prevent, arriving a third time through a new spelling.

    The rule the follow-up pinned is kept exactly: reclassify ONLY on positive evidence of the TTY
    cause. A terminal takeover IS that evidence — it is the TTY failure, written in control codes
    instead of English. The second half of the test is what keeps case (3) intact: if anything
    READABLE survives stripping, this is not a mute takeover. A device-code login prompt has
    readable text, so it still lands on fatal, which is the branch's original purpose.
    """
    if not any(marker in output for marker in AGY_TUI_TAKEOVER_MARKERS):
        return False
    return not strip_ansi(output).strip()


def agy_auth_output_verdict(out_file):
    """Classify agy's own probe output. Returns (severity, message).

    severity is one of:
      ""              — nothing suspicious; treat the probe as passed.
      "unverifiable"  — the probe COULD NOT RUN, so it established nothing either way. Report it
                        loudly; do NOT fail the lane on it.
      "failed"        — the probe ran and agy reported an error. Fail the lane.

    THE THIRD STATE IS THE WHOLE POINT, and it was learned the expensive way. GH-375's suggested fix
    was to treat the TTY error as a failed probe and stop the turn. That was implemented literally and
    it broke the agy lane outright: test/relay-self-sufficiency.sh went 4/0 to 0/4 with `agy shim
    exited 5`, on a machine where agy was signed in and working.

    The measurement that settles it, taken on this repo:

      * `agy whoami` cannot run headless at all. It exits 0 while printing
        `CLI error: bubbletea: error opening TTY: ... /dev/tty: device not configured`.
      * `agy -p` — the print mode the ACTUAL turn uses — runs headless perfectly well. The live turn
        in relay-self-sufficiency.sh claims its token, writes the relay file and commits.

    So a TTY error from `whoami` says nothing about whether auth works; it says this probe is the
    wrong instrument in this environment. Treating it as failure converts an unmeasurable check into
    a hard block on a lane that demonstrably works — strictly worse than the bug GH-375 reported,
    which merely let a possibly-unauthed lane proceed. One of two working builders, stopped by its
    own guard.

    What GH-375 established stands and is preserved: exit status alone cannot decide this, and the
    captured output must not be deleted. Those were the real defects. The inference "the probe could
    not run, therefore auth is bad" is the part that does not follow.
    """
    try:
        with open(out_file, "r", encoding="utf-8", errors="replace") as f:
            output = f.read()
    except OSError:
        return ("unverifiable", "the probe produced no readable output")
    # EMPTY OUTPUT IS NOT TREATED AS FAILURE, deliberately. "A probe that establishes nothing must
    # not report success" is a tempting rule and it was written here first — then it failed a turn
    # within minutes: test/gh410-containment-advisory.sh's agy stub prints nothing for `whoami`, so
    # the pre-flight rejected it, the turn exited 5 before running, and a containment assertion that
    # had nothing to do with auth went red. That is the false-failure direction this function's whole
    # matching strategy is built to avoid, and it arrived on first contact.
    #
    # The asymmetry is the point: agy exiting 0 with a VISIBLE error is observed and documented
    # (GH-375). Agy exiting 0 SILENTLY on success is not something this repo can rule out, and
    # guessing wrong there breaks every turn in the fleet rather than one. Match the evidence that
    # exists; do not infer failure from the absence of evidence. stderr is folded into this capture,
    # so a real error has somewhere to appear.
    for raw in output.splitlines():
        line = raw.strip()
        low = line.lower()
        # TTY FIRST, and it must stay first: agy's TTY banner is itself prefixed `CLI error:`, so the
        # error-prefix branch below would otherwise claim it and fail a lane that is perfectly fine.
        if any(m in low for m in AGY_AUTH_TTY_MARKERS):
            return ("unverifiable", f"agy could not run headless, so auth was not verified: {line}")
        # Usage errors SECOND, for the same structural reason (#130): clap prints them with an
        # `Error:` prefix, so the error-prefix branch below would classify a probe the CLI itself
        # rejected as a credentials failure.
        if any(m in low for m in AGY_AUTH_USAGE_MARKERS):
            return ("unverifiable",
                    f"agy rejected the whoami probe itself (usage error), so auth was not verified: {line}")
        if any(low.startswith(p) for p in AGY_AUTH_ERROR_PREFIXES):
            return ("failed", f"agy reported an error: {line}")
    return ("", "")


def agy_auth_timeout_verdict(out_file):
    """Classify a probe that TIMED OUT. Returns (severity, message) — never "".

    A separate function from agy_auth_output_verdict on purpose. That one reads an output stream from
    a process that EXITED, where "nothing suspicious" legitimately means pass. A timeout has no exit
    status to interpret, and silence there is not reassurance — so this function never returns the
    pass verdict, and reusing the other one here would have converted a hung probe into a green one.

    GH-375 follow-up. The three-state fix covered `whoami` EXITING with a TTY error. It did not cover
    the probe blowing its timeout, which still went straight to fatal — and that is the branch that
    actually fired: a /consult on 2026-08-09 lost its agy seat to

        consult: agy auth pre-flight timed out after 5s; likely expired auth opening an interactive
                 login. Run `agy login` in a normal terminal, then retry.

    on a machine where, measured in the same minute, `agy whoami` printed the TTY error and `agy -p`
    (what the turn actually uses) answered correctly. A false block, from the guard, on a working lane
    — the same failure direction GH-375's own fix was written to avoid, one branch over.

    The rule: reclassify ONLY on positive evidence of the TTY cause. If the captured output already
    says agy could not open a TTY, the timeout carries no more information about auth than the fast
    failure did — on a platform where `whoami` can never succeed headlessly, a timeout is just a
    slower spelling of the same thing. Anything else — an interactive login prompt, an unfamiliar
    error, or NO output at all — stays fatal, which keeps the branch's original purpose intact for a
    genuine hang on a login prompt.

    Deliberately narrower than "a timeout is unverifiable". That broader rule would also swallow the
    real hang this branch exists to catch, and silence is exactly the shape a login prompt waiting on
    stdin produces.
    """
    try:
        with open(out_file, "r", encoding="utf-8", errors="replace") as f:
            output = f.read()
    except OSError:
        output = ""
    for raw in output.splitlines():
        line = raw.strip()
        if any(m in line.lower() for m in AGY_AUTH_TTY_MARKERS):
            return ("unverifiable",
                    "agy could not open a TTY and then exceeded the probe timeout, so auth was not "
                    f"verified (the timeout is the same TTY failure, slower): {line}")
    # agy 1.1.16: the diagnostic is control codes, not prose. See agy_tui_takeover_only — a mute
    # terminal takeover is the TTY cause, so it belongs with the case above, not with silence.
    if agy_tui_takeover_only(output):
        return ("unverifiable",
                "the probe emitted a terminal-takeover escape sequence and no readable output, then "
                "exceeded its timeout — agy fell through to its interactive TUI, which cannot run "
                "headless, so auth was not verified either way")
    return ("failed", "the probe timed out with no TTY diagnostic, which is the shape of a genuine "
                      "hang on an interactive login prompt")


def split_allow_paths(allow_paths):
    paths = []
    for path in (allow_paths or "").split(","):
        path = path.strip()
        if path:
            paths.append(path)
    return paths


# GH-654 — mirror of rtl_worktree_end's sweep, just far enough to NAME the
# candidates. The bash function was born silent (1f0a5bf1, initial public
# release): the general rtl_in_allow-fail branch sets RTL_WT_OFFLANE=1 with no
# path record and destroys the only copy of the evidence. This reports every
# porcelain path that would fail the allowlist so the verdict is diagnosable.
# Exemptions mirror the bash sweep's documented set: .tick/, .relay-scratch/
# (GH-91), and the transcript root top dir "relay-system" (GH-266, the default
# rtl_transcript_root basename; only when XYZ_ARCHIVE_ROOT is unset). Deliberate
# approximation: exotic bash corners (rename second fields, artifact-signature
# checks) resolve toward REPORTING, never toward silence.
OFFLANE_EXEMPT = (".tick", ".relay-scratch", "relay-system")


def normalized_allow_csv(allow_paths):
    """GH-654 root cause #2 — rtl_init splits allow_csv with bare IFS=',': no
    trim. marathon-drive renders the plan's `artifact:` string verbatim, and a
    conventionally-formatted "a, b, c" therefore put " b" and " c" into
    RTL_ALLOW; the leading space can never match worktree-relative porcelain,
    so every artifact AFTER THE FIRST was invisible to containment and its
    edit destroyed the turn. Single-artifact plans never tripped it, which is
    why it survived since 1f0a5bf1. The Python layer trims before handing the
    CSV to the bridge (tick's own claim parser already trims, bin/tick:100 —
    which is exactly why the divergence hid so long)."""
    return ",".join(split_allow_paths(allow_paths))


def offlane_candidates(wt_path, allow_paths, relay_file):
    try:
        proc = subprocess.run(
            ["git", "-C", wt_path, "status", "--porcelain", "-z"],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            timeout=15, check=False,
        )
    except Exception:
        return []
    entries = proc.stdout.decode("utf-8", "replace").split("\0")
    allow = split_allow_paths(allow_paths)
    allow.append(relay_file)
    # GH-654 follow-up: the shims pass the relay file ABSOLUTE while porcelain
    # is worktree-relative. Normalize ABSOLUTE entries against the worktree;
    # relative entries are already root-relative (same layout) and must not be
    # touched — abspath would resolve them against this process's cwd.
    normalized = []
    for entry in allow:
        entry = entry.strip().rstrip("/")
        if not entry:
            continue
        if os.path.isabs(entry):
            try:
                rel = os.path.relpath(entry, os.path.abspath(wt_path))
            except ValueError:
                rel = None
            entry = rel if (rel and not rel.startswith("..")) else entry
        normalized.append(entry)
    allow = normalized
    found, i = [], 0
    while i < len(entries):
        entry = entries[i]
        i += 1
        if not entry or len(entry) < 4:
            continue
        xy, path = entry[:2], entry[3:]
        paths = [path]
        if xy[0] in "RC":
            # rename/copy: the second NUL field is the SOURCE path — a rename
            # out of a non-allowlisted location is exactly the deletion/move the
            # mirror must not stay silent about (GH-663 finding 4).
            paths.append(entries[i])
            i += 1
        for path in paths:
            bare = path.rstrip("/")
            if any(bare == e or path.startswith(e + "/") for e in OFFLANE_EXEMPT):
                continue
            if any(bare == a or bare.startswith(a + "/") or path.startswith(a + "/")
                   for a in allow):
                continue
            found.append(path)
    return found


def rtl_run_bounded(timeout_secs, cmd, *, cwd=None, env=None, stdout=None, stderr=None):
    """Run *cmd* under a wall-clock cap, reaping its entire process group on timeout.

    Returns the command's exit status on normal completion and 7 after a timeout kill, matching
    relay-turn-lib.sh::rtl_run_bounded.  `start_new_session=True` is load-bearing: without it a
    process-group kill could signal the supervising turn shim instead of only its child tree.
    """
    # GH-369: record the child's actual PGID while the launcher is still alive.  A CLI may re-exec
    # or leave a grandchild after its leader exits; the captured group is still the full timeout
    # target.  `ps` mirrors the Bash lane; os.getpgid is only the portable fallback if ps is gone.
    proc = subprocess.Popen(
        cmd,
        cwd=cwd,
        env=env,
        stdout=stdout,
        stderr=stderr,
        stdin=subprocess.DEVNULL,
        shell=isinstance(cmd, str),
        start_new_session=True,
    )
    try:
        raw_pgid = subprocess.check_output(
            ["ps", "-o", "pgid=", "-p", str(proc.pid)], stderr=subprocess.DEVNULL
        ).decode("utf-8").strip()
        pgid = int(raw_pgid)
    except (OSError, ValueError, subprocess.SubprocessError):
        try:
            pgid = os.getpgid(proc.pid)
        except OSError:
            pgid = proc.pid

    try:
        return proc.wait(timeout=float(timeout_secs))
    except subprocess.TimeoutExpired:
        try:
            os.killpg(pgid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError, OSError):
            pass
        try:
            proc.wait(timeout=5)
        except (subprocess.TimeoutExpired, OSError):
            pass
        return 7

def checkout_snapshot(root):
    """Capture this checkout's branch (empty when detached) and exact HEAD."""
    if not root or not os.path.isabs(root) or not os.path.isdir(root):
        raise ValueError("checkout root must be an existing absolute directory")
    branch = subprocess.run(
        ["git", "-C", root, "symbolic-ref", "--quiet", "HEAD"],
        capture_output=True, text=True, timeout=10,
    )
    if branch.returncode not in (0, 1):  # 1 means detached; other failures are not snapshots
        raise RuntimeError(branch.stderr.strip() or "cannot read checkout branch")
    head = subprocess.run(
        ["git", "-C", root, "rev-parse", "--verify", "HEAD"],
        capture_output=True, text=True, check=True, timeout=10,
    ).stdout.strip()
    ref = branch.stdout.strip() if branch.returncode == 0 else ""
    if not head or (branch.returncode == 0 and not ref.startswith("refs/heads/")):
        raise RuntimeError("cannot capture checkout branch/HEAD")
    return ref, head


def restore_checkout_after_timeout(root, before):
    """Restore checkout identity without rewinding refs or forcing away local edits.

    Only the supervisor calls this, after the timed-out child has exited. A moved
    starting ref or conflicting edits requires manual recovery; never reset/stash.
    """
    if before is None:
        print(f"relay-drive: timeout checkout restoration skipped at {root}: "
              "starting snapshot unavailable; manual recovery required "
              "(no checkout change attempted)", file=sys.stderr)
        return False
    try:
        if checkout_snapshot(root) == before:
            return True
        ref, head = before
        if ref:
            tip = subprocess.run(
                ["git", "-C", root, "rev-parse", "--verify", ref],
                capture_output=True, text=True, check=True, timeout=10,
            ).stdout.strip()
            if tip != head:
                raise RuntimeError(f"starting branch {ref} moved from {head} to {tip}")
            args = ["switch", "--no-guess", "--", ref[len("refs/heads/"):]]
        else:
            args = ["switch", "--detach", head]
        subprocess.run(["git", "-C", root, *args], capture_output=True,
                       text=True, check=True, timeout=10)
        if checkout_snapshot(root) != before:
            raise RuntimeError("checkout branch/HEAD changed during recovery")
        return True
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        detail = getattr(exc, "stderr", None) or str(exc)
        print(f"relay-drive: timeout checkout restoration failed at {root}: {detail}; "
              f"manual recovery required to {before!r} (no forced reset attempted)", file=sys.stderr)
        return False


def claim_paths_for_turn(root, relay_file, allow_paths):
    # Resolve both through realpath before computing the relative path. `root` and `relay_file` can
    # come from different resolution paths — e.g. root via resolve_turn_root's `git rev-parse
    # --show-toplevel` fallback, which returns the PHYSICAL path, vs. a caller-supplied relay_file
    # still in macOS's unresolved /var-or-/tmp-symlink form — and a symlink-form mismatch here makes
    # relpath climb all the way out to an unrelated "../../.."-prefixed path instead of a clean
    # repo-relative one (the same GH-51 class of bug relay-turn-lib.sh's rtl_init already guards
    # against on the bridged/bash side; this native Python computation had no equivalent). (GH-296)
    paths = [os.path.relpath(os.path.realpath(relay_file), os.path.realpath(root))]
    paths.extend(split_allow_paths(allow_paths))
    return paths

# GH-551 Resolver Contract:
# A resolver that cannot determine its answer raises. It never returns a default.

def resolve_tick_repo_root(root):
    trr = os.environ.get("TICK_REPO_ROOT", root)
    if not trr or not os.path.exists(trr):
        raise RuntimeError(f"resolve_tick_repo_root: target root does not exist: {trr} (GH-551)")
    return trr

def resolve_turn_root(explicit_root, xyz_root):
    # Mirror the Bash shims' ROOT default (codex-turn.sh): an explicit override wins, else the
    # CWD's git toplevel — so a shim invoked from inside a same-repo vendored .xyz/ (relay-xyz's
    # documented `cd $HARNESS`) roots at the TRUE target repo, not xyz_root (the harness's own
    # directory on disk, which can differ from the git toplevel in that layout even though both
    # paths belong to the same git repo) — else xyz_root as a last resort off a git repo. (GH-296)
    #
    # GH-417: --show-toplevel returns the PHYSICAL path, so ROOT can differ in symlink form from a
    # relay-file path the caller built from its own $PWD. That is survivable, not accidental:
    # relay-turn-lib.sh's rtl_init canonicalizes both sides before stripping (GH-261, 312a2c3), and
    # claim_paths_for_turn above does the same natively. Read the "caught live" warning at
    # relay-turn-lib.sh's GH-160 collapse as scoped to that collapse — it is not an argument against
    # this default. Pinned by test/gh417-turn-root-symlink-prefix.sh, whose control shows the exit-6
    # failure returning the moment that canonicalization is removed.
    if explicit_root:
        if not os.path.exists(explicit_root):
            raise RuntimeError(f"resolve_turn_root: explicit_root does not exist: {explicit_root} (GH-551)")
        return explicit_root
    try:
        out = subprocess.run(["git", "rev-parse", "--show-toplevel"],
                              capture_output=True, text=True, check=True)
        top = out.stdout.strip()
        if top and os.path.exists(top):
            return top
    except Exception:
        pass
    if xyz_root and os.path.exists(xyz_root):
        return xyz_root
    raise RuntimeError("resolve_turn_root: cannot resolve turn root from CWD, git toplevel, or xyz_root (GH-551)")

def resolve_tick_bin(tick_repo_root, xyz_root):
    candidates = []
    tick_bin_env = os.environ.get("TICK_BIN")
    if tick_bin_env:
        candidates.append(tick_bin_env)
    if tick_repo_root:
        candidates.append(os.path.join(tick_repo_root, "bin", "tick"))
    if xyz_root:
        candidates.append(os.path.join(xyz_root, "bin", "tick"))

    for candidate in candidates:
        if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
            return candidate
    raise RuntimeError(f"resolve_tick_bin: unresolvable tick binary across candidates: {candidates} (GH-551)")

def make_tick_env(tick_repo_root):
    env = dict(os.environ)
    env["TICK_REPO_ROOT"] = tick_repo_root
    return env

def claim_task_or_exit(root, xyz_root, relay_file, allow_paths, task, agent, tool_name):
    tick_repo_root = resolve_tick_repo_root(root)
    tick_bin = resolve_tick_bin(tick_repo_root, xyz_root)
    if not tick_bin:
        return tick_repo_root, None

    tick_env = make_tick_env(tick_repo_root)
    claim_paths = ",".join(claim_paths_for_turn(root, relay_file, allow_paths))
    # GH-408: this claim's output used to go to DEVNULL on BOTH streams. This function is on the path
    # of every single turn in the fleet, which made it the most expensive instance of the defect — far
    # more so than the `_run_tick_loud` site the issue actually names. tick prints the answer here
    # ("lost: claim limit reached (holding T-cite, T-offlane)") and it was thrown away, so the failure
    # below could only ever describe the SYMPTOM (nobody owns the token) and never the CAUSE.
    #
    # Captured rather than inherited, deliberately: a successful claim must stay silent. Printing
    # tick's `won:` line on every turn would add noise to every transcript in exchange for nothing.
    # GH-412: transient claim retry on exit 75 (EX_TEMPFAIL / lock collision).
    # Durable losses (exit 1) are NOT retried and fail fast.
    max_retries = 5
    backoff = 0.05
    for attempt in range(max_retries):
        claim_res = subprocess.run(
            [tick_bin, "claim", task, "--agent", agent, "--paths", claim_paths],
            env=tick_env,
            capture_output=True,
            text=True,
        )
        if claim_res.returncode == 75 and attempt < max_retries - 1:
            time.sleep(backoff)
            backoff *= 2
            continue
        break
    claim_output = ((claim_res.stdout or "") + (claim_res.stderr or "")).strip()

    info_res = subprocess.run([tick_bin, "info", task], env=tick_env, capture_output=True, text=True)
    claimer = "none"
    for line in info_res.stdout.splitlines():
        if line.startswith("claimer:"):
            claimer = line.split(":", 1)[1].strip()
            break

    if claimer != agent:
        # Show the tool's own words first — they name the held tasks, which is the single fact the
        # operator needs and the one no message synthesised here could invent.
        for line in claim_output.splitlines():
            print(f"{tool_name}: tick claim: {line}", file=sys.stderr)

        # Two different failures wore one message before GH-409. Splitting them matters because the
        # remedy differs and, worse, the OLD hint actively argued against the cap-hit cause: it sent
        # the operator to `tick info <task>`, which on a cap hit reports `status: open, handoff-to:
        # <you>` — a healthy token. The diagnostic contradicted the defect.
        if "claim limit reached" in claim_output:
            print(
                f"{tool_name}: could not claim {task} because {agent} is at its claim cap, not because "
                f"the token is unavailable — the token itself is fine, so `tick info {task}` will look "
                f"healthy and is the wrong instrument here. A turn that fails before releasing leaves "
                f"its claim behind, and two of those wedge an agent permanently (GH-409). Release or "
                f"reap the held task(s) named above: `tick reap {agent} --task <held-task>`.",
                file=sys.stderr,
            )
        else:
            print(
                f"{tool_name}: could not establish token ownership of {task} (claimer={claimer}, expected {agent}) — refusing to run so the turn cannot commit with the token open under the old owner; inspect `tick info {task}`",
                file=sys.stderr,
            )
        sys.exit(5)

    subprocess.run(
        [tick_bin, "ping", task, "--agent", agent],
        env=tick_env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    _arm_claim_release_on_exit(tick_bin, tick_env, task, agent, tool_name)
    return tick_repo_root, tick_bin

def _arm_claim_release_on_exit(tick_bin, tick_env, task, agent, tool_name):
    """GH-409: give the claim we just took a guaranteed release, on every exit path.

    The claim is taken here, several hundred lines before the turn's own cleanup. `rtl_enforce` is
    what normally releases or hands it off — but a shim can exit long before reaching it: worktree
    setup fails (`sys.exit(5)`), containment rejects the turn (`sys.exit(6)`), a derivation call
    fail-fasts, an exception escapes. On any of those the claim simply stays held.

    That is not a cosmetic leak, because an agent may hold only two (MAX_ACTIVE_CLAIMS_PER_AGENT).
    TWO such failures wedge that agent permanently, and the wedge is self-inflicted, does not clear
    itself, and reports itself as a problem with the NEXT token rather than with the earlier turns.
    GH-432 fixed the neighbouring half — a failed *agent* now reaches enforce — but the paths above
    never consult the agent's result at all, so they were untouched by it.

    IDEMPOTENT BY CONSTRUCTION, and that is the load-bearing property. It re-reads `tick info` and
    releases only if the task is STILL claimed by us at exit. After a normal turn the token has
    already been released to the peer (GH-67 handoff) or marked done, so this sees `status: open` /
    `done` and does nothing — it cannot clobber a handoff a successful turn just made. Blanket
    releasing would.

    Deliberately a RELEASE and not a `reap`. Reaping is the watchdog's authority path for someone
    else's dead claim; this process is the legitimate owner cleaning up after itself, and the
    distinction is worth keeping in the event log. Equally deliberately, nothing here auto-reaps on a
    cap error: silently stealing a claim would trade a loud stall for a race against an agent that is
    genuinely busy (the issue's own non-goal).

    SIGKILL and a host panic are out of reach — atexit cannot run — and stay the watchdog's job.
    """
    def _release_if_still_held():
        try:
            info = subprocess.run([tick_bin, "info", task], env=tick_env,
                                  capture_output=True, text=True)
        except Exception:
            return
        status = claimer = ""
        for line in info.stdout.splitlines():
            if line.startswith("status:"):
                status = line.split(":", 1)[1].strip()
            elif line.startswith("claimer:"):
                claimer = line.split(":", 1)[1].strip()
        if status != "claimed" or claimer != agent:
            return
        res = subprocess.run([tick_bin, "release", task, "--agent", agent],
                             env=tick_env, capture_output=True, text=True)
        if res.returncode == 0:
            # Say so. A silent cleanup of a leak is how the leak stayed unmeasured: the operator
            # needs to know this turn ended without handing its token on properly.
            print(f"{tool_name}: released the claim on {task} that this turn would otherwise have "
                  f"left held — the turn ended without reaching its own token handoff (GH-409)",
                  file=sys.stderr)
        else:
            detail = ((res.stdout or "") + (res.stderr or "")).strip()
            print(f"{tool_name}: could not release the claim on {task} at exit ({detail}) — "
                  f"`tick reap {agent} --task {task}` will clear it", file=sys.stderr)

    atexit.register(_release_if_still_held)

# ASCII-only slug alphabet — mirrors the Bash `tr -c 'A-Za-z0-9._-' '_'` sanitizer exactly. Python's
# str.isalnum() would also pass Unicode letters/digits (e.g. `é`), diverging from the Bash contract.
_SLUG_SAFE = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._-")

def _ascii_slug(s):
    return "".join(c if c in _SLUG_SAFE else "_" for c in s)

def _rtl_repo_slug(target_root):
    # Mirror Bash rtl_repo_slug: origin remote basename, else target dir basename, sanitized to a SAFE
    # single path segment ([A-Za-z0-9._-]; never empty, never "."/"..", never leading "-").
    url = ""
    try:
        url = subprocess.check_output(["git", "-C", target_root, "remote", "get-url", "origin"],
                                      stderr=subprocess.DEVNULL).decode("utf-8").strip()
    except Exception:
        url = ""
    while url.endswith("/"):
        url = url[:-1]
    if url.endswith(".git"):
        url = url[:-4]
    while url.endswith("/"):
        url = url[:-1]
    slug = ""
    if url:
        slug = url.rsplit("/", 1)[-1].rsplit(":", 1)[-1]   # strip path AND scp-style host: prefix
    if not slug:
        slug = os.path.basename(target_root) or ""
    slug = _ascii_slug(slug or "repo")
    while slug.startswith("-"):
        slug = slug[1:]
    if slug in ("", ".", ".."):
        slug = "repo"
    return slug

def _rtl_transcript_root(target_root, quiet=False):
    # Mirror Bash rtl_transcript_root: <root>/relay-system on the common path; when XYZ_ARCHIVE_ROOT is
    # set, validate it (ABSOLUTE, exists, is a git repo — Model A) and namespace as
    # <archive>/relay-system/<repo-slug>. Returns None on an invalid archive so the caller (rtl_default_log)
    # falls back to $TMPDIR, exactly as the Bash `... || fallback` does. quiet=True mirrors Bash callers
    # that redirect the resolver's stderr (rtl_default_log) — direct callers keep the diagnostics.
    def _warn(msg):
        if not quiet:
            print(msg, file=sys.stderr)
    target_root = (target_root or "").rstrip("/")
    ar = os.environ.get("XYZ_ARCHIVE_ROOT", "")
    if not ar:
        return f"{target_root}/relay-system"
    if not os.path.isabs(ar):
        _warn(f"rtl_transcript_root: XYZ_ARCHIVE_ROOT must be an ABSOLUTE path, got: {ar}")
        return None
    if not os.path.isdir(ar):
        _warn(f"rtl_transcript_root: XYZ_ARCHIVE_ROOT does not exist (or is not a directory): {ar}")
        return None
    if subprocess.run(["git", "-C", ar, "rev-parse", "--git-dir"],
                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode != 0:
        _warn(f"rtl_transcript_root: XYZ_ARCHIVE_ROOT is not a git repo (Model A requires a committed archive): {ar}")
        return None
    return f"{ar}/relay-system/{_rtl_repo_slug(target_root)}"

def non_durable_conf_path():
    """The ONE registry of storage this harness will not trust with evidence (GH-388).

    Deliberately a file both lanes read at runtime, not a constant duplicated per language — see the
    conf's own header. `relay-automation/durable-log-lib.sh` is the Bash reader of this same file.
    """
    here = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.join(here, "relay-automation", "non-durable-log-roots.conf")

def _realish_path(path):
    # Canonicalize without requiring the path to exist — the log file is usually about to be created.
    # os.path.realpath resolves what it can and leaves the rest, which is exactly the behaviour
    # wanted here: on macOS /tmp is a symlink to /private/tmp, and a logical-form comparison alone
    # would let the same directory through under its other name.
    if not os.path.isabs(path):
        path = os.path.abspath(path)
    return os.path.realpath(path).rstrip("/") or "/"

def non_durable_reason(path):
    """The non-durable prefix `path` falls under, or "" if it is durable (GH-388)."""
    if not path:
        return ""
    real = _realish_path(path)

    def _match(prefix):
        prefix = _realish_path(prefix) if prefix else ""
        if not prefix:
            return False
        return real == prefix or real.startswith(prefix.rstrip("/") + "/")

    # TMPDIR is a value, not a literal the conf file can hold. Checked first so a relocated TMPDIR is
    # caught even when it points somewhere the static list never anticipated.
    tmpdir = os.environ.get("TMPDIR", "")
    if tmpdir and _match(tmpdir):
        return _realish_path(tmpdir)

    try:
        with open(non_durable_conf_path(), "r", encoding="utf-8") as f:
            lines = f.read().splitlines()
    except OSError:
        return ""
    for raw in lines:
        entry = raw.split("#", 1)[0].strip()
        if entry and _match(entry):
            return entry.rstrip("/")
    return ""

def path_is_durable(path):
    return not non_durable_reason(path)

def rtl_default_log(root, tool, task):
    """Persistent turn-transcript path under <transcript-root>/logs/<date>/ (GH-161).

    GH-388: this used to fall back to $TMPDIR **with the diagnostic suppressed** (`quiet=True`, then
    `return fallback` on any failure). A misconfigured `XYZ_ARCHIVE_ROOT` therefore relocated every
    turn transcript into the one directory a reboot erases, and said nothing — so the evidence was
    already gone by the time anyone had a reason to look for it, and nothing in the run had indicated
    a choice was being made at all.

    It now resolves a durable root or REFUSES, before the turn launches. Refusing costs a turn that
    has not started; the old behaviour cost the record of a turn that had. Adding a warning while
    still writing to volatile storage was considered and rejected in the issue's own review: the logs
    would still be destroyed, and the message would only mean someone could have known.

    The resolver's diagnostics are no longer swallowed either — `quiet=False` — because the reason
    the root failed to resolve (not absolute / does not exist / not a git repo) is the entire content
    of the fix from the operator's side.
    """
    base = _rtl_transcript_root(root, quiet=False)
    if not base:
        print(f"rtl_default_log: refusing to start a {tool} turn — no durable transcript root could "
              f"be resolved (see the XYZ_ARCHIVE_ROOT diagnostic above). Fix XYZ_ARCHIVE_ROOT or "
              f"unset it to use <root>/relay-system. A turn whose transcript lands in temporary "
              f"storage is a turn with no record after a reboot (GH-388).", file=sys.stderr)
        sys.exit(5)

    tslug = _ascii_slug(task or "")
    try:
        day = subprocess.check_output(["date", "+%Y-%m-%d"], stderr=subprocess.DEVNULL).decode("utf-8").strip()
    except Exception:
        day = "unknown-date"
    path = os.path.join(base, "logs", day, f"{tool}-{tslug}-{os.getpid()}.log")

    # The durability rule is scoped to RELOCATION, and that scoping is deliberate rather than
    # convenient. The defect was the harness quietly moving a turn's transcript OUT of the repo and
    # into storage a reboot erases, while reporting nothing. A transcript that lands inside the repo
    # being driven has not been relocated anywhere: it shares the fate of the work it documents, and
    # if the operator put that repo in /tmp then the code, the commits and the log are volatile
    # together — a decision they made, visible to them, not one this harness made silently.
    #
    # Applying the check unconditionally was tried first and is wrong in an instructive way: every
    # fixture repo in this suite lives under $TMPDIR, so it refuses to run the harness at all in the
    # one environment where the harness is exercised most. A rule that cannot be tested is not a
    # guard, and "fails the run" would have meant "fails every run".
    if reason := non_durable_reason(path):
        inside_root = _realish_path(path).startswith(_realish_path(root).rstrip("/") + "/") if root else False
        if not inside_root:
            print(f"rtl_default_log: refusing to start a {tool} turn — the resolved transcript path "
                  f"{path} is under {reason}, which this harness records as non-durable storage "
                  f"({non_durable_conf_path()}), and it is OUTSIDE the repo being driven ({root}). "
                  f"That is a silent relocation of the evidence, which is exactly what GH-388 exists "
                  f"to stop. Point XYZ_ARCHIVE_ROOT at a committed archive, or unset it to use "
                  f"<root>/relay-system.", file=sys.stderr)
            sys.exit(5)

    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
    except Exception as exc:
        print(f"rtl_default_log: refusing to start a {tool} turn — could not create the durable "
              f"transcript directory {os.path.dirname(path)} ({exc}). Previously this silently "
              f"relocated the transcript to temporary storage (GH-388).", file=sys.stderr)
        sys.exit(5)
    return path

class RelayTurnLib:
    def __init__(self, root, xyz_root, relay_file, allow_paths):
        self.root = root
        self.xyz_root = xyz_root
        self.relay_file = relay_file
        self.allow_paths = allow_paths
        fd, self.state_file = tempfile.mkstemp()
        os.close(fd)
        
    def __del__(self):
        # Guard against a partially-initialized instance (mkstemp raised before
        # state_file was bound) — __del__ can still fire and must not AttributeError.
        if not hasattr(self, "state_file"):
            return
        try:
            os.remove(self.state_file)
        except OSError:
            pass

    def _run_rtl(self, cmd_str, capture=True):
        # Build the bridge script; every interpolated path is shell-quoted and
        # TICK_REPO_ROOT is passed via the child env (not embedded in the source)
        # so a path/value with quotes or `$()` can't inject shell syntax.
        lib = shlex.quote(os.path.join(self.xyz_root, "relay-automation", "relay-turn-lib.sh"))
        state = shlex.quote(self.state_file)
        state_tmp = shlex.quote(self.state_file + ".tmp")
        script = f"""
source {lib} >/dev/null 2>&1
if [ -s {state} ]; then
  source {state}
else
  rtl_init {shlex.quote(self.root)} {shlex.quote(self.relay_file)} {shlex.quote(normalized_allow_csv(self.allow_paths))} >/dev/null 2>&1
fi

{cmd_str}
RC=$?

vars=$(compgen -v | grep '^RTL_' || true)
if [ -n "$vars" ]; then
  declare -p $vars > {state_tmp} 2>/dev/null
  mv {state_tmp} {state}
fi

exit $RC
"""
        env = dict(os.environ)
        env["TICK_REPO_ROOT"] = os.environ.get("TICK_REPO_ROOT", self.root)
        # Never sys.exit() here: callers (before/enforce/worktree_begin) must be
        # able to inspect a non-zero return code and route it (containment exit 6,
        # worktree-failure exit 5). Fail-fast for the must-succeed derivation calls
        # lives in _run_checked, one layer up.
        return subprocess.run(["bash", "-c", script], capture_output=capture, text=True, env=env)

    def _run_checked(self, cmd_str, capture=True):
        # For derivation calls (artifact/prompt/drift) whose failure means the turn
        # cannot proceed: preserve the original fail-fast behavior explicitly, at the
        # call site rather than buried in the shared runner.
        res = self._run_rtl(cmd_str, capture=capture)
        if res.returncode != 0:
            print(f"rtl: relay-turn-lib call failed (exit {res.returncode})", file=sys.stderr)
            sys.exit(res.returncode)
        return res

    def get_artifact(self):
        res = self._run_checked("echo -n \"${RTL_ARTIFACT:-}\"")
        return res.stdout.strip()

    def turn_prompt(self, agent, task, peer):
        cmd = f"rtl_turn_prompt {shlex.quote(agent)} {shlex.quote(self.relay_file)} {shlex.quote(task)} {shlex.quote(normalized_allow_csv(self.allow_paths))} {shlex.quote(peer)}"
        res = self._run_checked(cmd)
        return res.stdout.strip()

    def is_reviewer_turn(self, agent=""):
        cmd = f"rtl_is_reviewer_turn {shlex.quote(self.relay_file)} {shlex.quote(agent)}"
        res = self._run_rtl(cmd)
        return res.returncode == 0

    def apply_reviewer_turn_env(self, env_dict, run_cwd, agent=""):
        """GH-682: automatically inject PYTHONDONTWRITEBYTECODE=1 and TMPDIR=<run_cwd>/.relay-scratch/tmp
        into the process environment on reviewer turns, ensuring the scratch tmp dir exists."""
        if self.is_reviewer_turn(agent):
            env_dict["PYTHONDONTWRITEBYTECODE"] = "1"
            tmp_dir = os.path.join(run_cwd, ".relay-scratch", "tmp")
            os.makedirs(tmp_dir, exist_ok=True)
            env_dict["TMPDIR"] = tmp_dir

    def drift_brief(self, agent, tick_repo_root):
        # GH-374: the tick event registry can be shared by a harness and a foreign turn root.
        # Pass the driven repository explicitly so the Bash core filters stale cross-repo surfaces
        # against that repository's committed HEAD, matching the direct Bash-shim path.
        turn_root = os.environ.get("RELAY_TARGET_ROOT", self.root)
        cmd = (f"rtl_drift_brief {shlex.quote(agent)} {shlex.quote(tick_repo_root)} "
               f"{shlex.quote(turn_root)}")
        res = self._run_checked(cmd)
        return res.stdout.strip()
        
    def before(self):
        res = self._run_rtl("rtl_before", capture=False)
        return res.returncode
        
    def enforce(self, task, agent, log_file, model_name):
        cmd = f"rtl_enforce {shlex.quote(task)} {shlex.quote(agent)} {shlex.quote(log_file)} {shlex.quote(model_name)}"
        res = self._run_rtl(cmd, capture=False)
        return res.returncode
        
    def worktree_begin(self):
        # prints the worktree path to stdout
        res = self._run_rtl("rtl_worktree_begin")
        if res.returncode == 0:
            return res.stdout.strip()
        return None
        
    def worktree_end(self, wt_path):
        # GH-654: the bash sweep answers a bare yes/no and then destroys the
        # worktree, so a false positive was undiagnosable after the fact — three
        # marathon turns were lost to an off-lane verdict nobody could inspect.
        # Name the evidence BEFORE the verdict runs. Diagnostic only: the bash
        # verdict below stays authoritative, and this mirror deliberately
        # over-reports rather than stays silent (it skips only the exemptions
        # the bash sweep documents: .tick, .relay-scratch, transcript root).
        try:
            for cand in offlane_candidates(wt_path, self.allow_paths, self.relay_file):
                sys.stderr.write("rtl: GH-654 off-lane candidate: %s\n" % cand)
            sys.stderr.write("rtl: GH-654 allowlist: [%s] relay_file: %s\n" % (
                ", ".join(split_allow_paths(self.allow_paths)), self.relay_file))
        except Exception:
            pass  # diagnostics must never fail the turn they describe
        cmd = f"""
rtl_worktree_end {shlex.quote(wt_path)}
echo -n "${{RTL_WT_OFFLANE:-0}}"
"""
        res = self._run_rtl(cmd)
        return res.stdout.strip() == "1"


# GH-410: ADVISORY ONLY — never a verdict.
#
# `worktree_end` above is the containment verdict: it diffs the worktree's own git state, so it
# observes writes that actually happened, and all five turn shims exit 6 on it identically.
#
# This function answers a strictly weaker question — does the transcript NAME the real repo root —
# and the two diverge in both directions. An agent that quietly touched the real tree without naming
# it is not detected here; an agent that merely cites an absolute path in a finding is. Measured
# (#410): two phases in one run, same builder and same isolation settings, where the one with TEN
# repo-root mentions was Approved and the one with NINE failed three consecutive times.
#
# It used to fail the turn, which discarded completed reviews. Three exemption patches were spent
# trying to make it precise (#183 `TICK_REPO_ROOT=`, #187 `file://` and `](`) and a fourth shape was
# still outstanding: the harness's own retry preamble renders absolute paths into the relay file, so
# an agent following instructions writes the trigger into its own transcript.
#
# Do NOT re-promote this to a verdict without first making reads observable. If that ever happens,
# the seeding in marathon_drive's retry preamble has to be fixed first.
def narration_mentions_root(log_path, root):
    """Count transcript lines naming `root`, ignoring known-benign shapes. (count, first_line).

    Returns (0, None) when the log is missing, empty, or names nothing. The exemptions are kept only
    to stop the advisory from being pure noise — they are no longer load-bearing, because nothing
    fails on this result.
    """
    if not root or not log_path or not os.path.exists(log_path):
        return 0, None
    try:
        if os.path.getsize(log_path) == 0:
            return 0, None
    except OSError:
        return 0, None

    count, first = 0, None
    try:
        with open(log_path, "r", errors="replace") as fh:
            for line in fh:
                if line.startswith("[trace] "):
                    continue
                if "TICK_REPO_ROOT=" in line or "file://" in line or "](" in line:
                    continue
                if root in line:
                    count += 1
                    if first is None:
                        first = line.strip()
    except OSError:
        return 0, None
    return count, first

def driver_lock_path(root):
    # GH-448: the ONE shared resolver for the relay-driver lock path, matching the DRIVER's own
    # write-side resolution (marathon_drive.py / marathon-drive.sh, relay_drive.py / relay-drive.sh) —
    # every read-only consumer (marathon-ls.sh, marathon-live.sh, find-harness.sh) must resolve the
    # SAME path or it probes a location the driver never writes and reports a live run as idle.
    #   .git is a directory  -> <root>/.git/relay-driver.lock                (normal clone)
    #   .git is a file       -> <git-common-dir>/relay-driver.lock           (linked worktree)
    #   no .git (vendored)   -> <root>/.relay-driver.lock                    (vendored .xyz/ copy)
    # Returns (lock_path, lock_label) — lock_label is always the SHORT display form used in messages.
    git_path = os.path.join(root, ".git")
    if os.path.isdir(git_path):
        return os.path.join(root, ".git", "relay-driver.lock"), ".git/relay-driver.lock"
    if os.path.isfile(git_path):
        common = ""
        try:
            common = subprocess.check_output(
                ["git", "-C", root, "rev-parse", "--path-format=absolute", "--git-common-dir"],
                stderr=subprocess.DEVNULL).decode("utf-8").strip()
        except Exception:
            common = ""
        if common:
            return os.path.join(common, "relay-driver.lock"), ".git/relay-driver.lock"
    return os.path.join(root, ".relay-driver.lock"), ".relay-driver.lock"


class DriverLockBusy(Exception):
    """A live owner, unknown owner or in-progress transition prevented admission."""


class DriverLockUnknownOwner(DriverLockBusy):
    """Conservative admission could not verify an existing marker's PID."""


class DriverLock:
    """Serialize Python driver ownership changes while retaining the public PID marker."""

    def __init__(self, path, label):
        self.path = path
        self.label = label
        self.parent = os.path.dirname(path)
        self.marker = os.path.join(path, "pid")
        self.owner = None

    @contextlib.contextmanager
    def _transition(self, *, blocking):
        # The common directory inode is stable across linked worktrees. No guard
        # file is created or unlinked. Quiesce legacy writers before a rollout.
        fd = os.open(self.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | (0 if blocking else fcntl.LOCK_NB))
            except BlockingIOError as exc:
                raise DriverLockBusy(f"driver lock ownership is changing: {self.label}") from exc
            yield
        finally:
            os.close(fd)

    def _read_pid(self):
        try:
            with open(self.marker) as stream:
                return stream.read().strip()
        except FileNotFoundError:
            return ""

    def acquire(self, *, conservative=False, on_stale=None):
        with self._transition(blocking=False):
            existing = os.path.lexists(self.path)
            if existing:
                if os.path.islink(self.path) or not os.path.isdir(self.path):
                    raise OSError(f"unexpected driver lock marker: {self.path}")
                holder = self._read_pid()
                pid = int(holder) if holder.isascii() and holder.isdigit() else 0
                if pid <= 0:
                    if conservative:
                        raise DriverLockUnknownOwner(f"driver lock owner is unknown or initializing: {self.label}")
                else:
                    try:
                        os.kill(pid, 0)
                    except ProcessLookupError:
                        pid = 0
                    except PermissionError:
                        pass
                    if pid:
                        raise DriverLockBusy(
                            f"another driver is active in this repo (pid {holder}, lock: {self.label}).",
                        )

            staging = self.parent
            if self.label == ".relay-driver.lock":
                staging = os.path.join(self.parent, ".tick")
                os.makedirs(staging, exist_ok=True)
            pid = os.getpid()
            ready = tempfile.mkdtemp(prefix="driver-lock-", dir=staging)
            try:
                with open(os.path.join(ready, "pid"), "w") as stream:
                    stream.write(f"{pid}\n")
                marker_stat = os.stat(ready)
                if existing:
                    if on_stale is not None:
                        on_stale(holder)
                    shutil.rmtree(self.path)
                os.rename(ready, self.path)
            except BaseException:
                shutil.rmtree(ready, ignore_errors=True)
                raise
            self.owner = (pid, marker_stat.st_dev, marker_stat.st_ino)
        os.environ["RELAY_DRIVER_LOCKED"] = "1"

    def release(self):
        if self.owner is None or self.owner[0] != os.getpid():
            return
        try:
            with self._transition(blocking=True):
                try:
                    current = os.lstat(self.path)
                except FileNotFoundError:
                    self.owner = None
                    return
                pid, device, inode = self.owner
                if (current.st_dev, current.st_ino) == (device, inode) and self._read_pid() == str(pid):
                    shutil.rmtree(self.path)
                self.owner = None
        except OSError as exc:
            # A cleanup failure must preserve the protected command's outcome.
            print(f"could not release driver lock {self.path}: {exc}", file=sys.stderr)
