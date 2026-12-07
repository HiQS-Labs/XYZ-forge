from __future__ import annotations

import json
import os
import re
import sys
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

MAX_SOURCE_BYTES = 4 * 1024 * 1024
MAX_RECORDS = 5_000
# T3 Code prompts and assistant replies are private conversation text, and the snapshot endpoint is an
# unauthenticated loopback listener, so that connector is opt-in: name it in FLIGHTDECK_CONNECTORS or the
# config file's "connectors" list (and point FLIGHTDECK_T3_DB elsewhere than the default if needed).
DEFAULT_CONNECTORS = ("rebalance", "clio", "git_pulse", "topology", "continuity")
REPO_RE = re.compile(r"(?:(?:https?://)?github\.com[/:])?([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?$")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def parse_time(value: Any) -> str | None:
    if not value:
        return None
    text = str(value).strip()
    try:
        if text.isdigit():
            return datetime.fromtimestamp(int(text), timezone.utc).isoformat().replace("+00:00", "Z")
        datetime.fromisoformat(text.replace("Z", "+00:00"))
        return text
    except (ValueError, OSError, OverflowError):
        return None


def repo_key(value: Any) -> str | None:
    if not value:
        return None
    text = str(value).strip().rstrip("/")
    match = REPO_RE.search(text)
    if match:
        return f"github.com/{match.group(1).lower()}/{match.group(2).lower()}"
    slug = re.sub(r"[^a-z0-9._-]+", "-", text.lower()).strip("-")
    return f"local/{slug}" if slug else None


def repo_name(key: str) -> str:
    return key.rsplit("/", 1)[-1].replace("-", " ").replace("_", " ").title()


def bounded_text(path: Path, limit: int = MAX_SOURCE_BYTES) -> str:
    size = path.stat().st_size
    with path.open("rb") as handle:
        if size > limit:
            handle.seek(size - limit)
            handle.readline()
        return handle.read(limit).decode("utf-8", "replace")


def safe_path(path: Path, root: Path | None = None) -> Path:
    resolved = path.expanduser().resolve(strict=True)
    if root is not None:
        base = root.expanduser().resolve(strict=True)
        if resolved != base and base not in resolved.parents:
            raise ValueError("path escapes configured connector root")
    return resolved


@dataclass(frozen=True)
class ConnectorConfig:
    rebalance_db: Path | None
    clio_jsonl: Path | None
    git_pulse_dir: Path | None
    topology_json: Path | None
    continuity_json: Path | None
    enabled: frozenset[str]
    xyz_roots: tuple[Path, ...] = ()
    native_max_age_seconds: int = 7200
    established_issues: tuple[tuple[str, int], ...] = ()
    t3_db: Path | None = None

    @classmethod
    def from_environment(cls) -> "ConnectorConfig":
        home = Path.home()
        if sys.platform == "darwin":
            default_db = home / "Library" / "Application Support" / "rebalance-os" / "rebalance.db"
        else:
            default_db = Path(os.environ.get("XDG_DATA_HOME", home / ".local" / "share")) / "rebalance-os" / "rebalance.db"

        config_file = os.environ.get("FLIGHTDECK_CONFIG")
        configured: dict[str, Any] = {}
        if config_file:
            config_path = Path(config_file).expanduser()
            if config_path.is_file() and config_path.stat().st_size <= 64 * 1024:
                configured = json.loads(config_path.read_text(encoding="utf-8"))

        def source(name: str, env_name: str, default: Path | None) -> Path | None:
            raw = os.environ.get(env_name) or configured.get(name)
            return Path(raw).expanduser() if raw else default

        enabled_raw = os.environ["FLIGHTDECK_CONNECTORS"] if "FLIGHTDECK_CONNECTORS" in os.environ else configured.get("connectors")
        enabled = frozenset(
            (item for item in str(enabled_raw).split(",") if item) if isinstance(enabled_raw, str) else
            enabled_raw if isinstance(enabled_raw, list) else
            DEFAULT_CONNECTORS
        )
        roots_raw = os.environ.get("FLIGHTDECK_XYZ_ROOTS")
        roots = roots_raw.split(os.pathsep) if roots_raw is not None else configured.get("xyz_roots", [])
        if not isinstance(roots, list) or any(not isinstance(root, str) for root in roots):
            raise ValueError("xyz_roots must be a list of explicitly configured paths")
        age = int(os.environ.get("FLIGHTDECK_NATIVE_MAX_AGE_SECONDS") or configured.get("native_max_age_seconds", 7200))
        if not 1 <= age <= 86400:
            raise ValueError("native_max_age_seconds must be between1 and86400")
        if roots and enabled_raw is None:
            enabled = enabled | {"xyz_work"}
        default_git_pulse = home / "git-pulse-sync"
        if not default_git_pulse.exists():
            alt_git_pulse = home / "Documents" / "GitHub" / "rebalance-git-pulse"
            if alt_git_pulse.is_dir():
                default_git_pulse = alt_git_pulse
        git_pulse_dir = source("git_pulse_dir", "FLIGHTDECK_GIT_PULSE_DIR", default_git_pulse)

        default_clio = home / ".claude" / "prompt-log.jsonl"
        if not default_clio.exists() and git_pulse_dir and (git_pulse_dir / "devices").is_dir():
            default_clio = git_pulse_dir / "devices"

        return cls(
            rebalance_db=source("rebalance_db", "FLIGHTDECK_REBALANCE_DB", default_db),
            clio_jsonl=source("clio_jsonl", "FLIGHTDECK_CLIO_JSONL", default_clio),
            git_pulse_dir=git_pulse_dir,
            topology_json=source("topology_json", "FLIGHTDECK_TOPOLOGY_JSON", None),
            continuity_json=source("continuity_json", "FLIGHTDECK_CONTINUITY_JSON", None),
            enabled=enabled,
            xyz_roots=tuple(Path(root).expanduser() for root in roots if root),
            native_max_age_seconds=age,
            t3_db=source("t3_db", "FLIGHTDECK_T3_DB", home / ".t3" / "userdata" / "statev2.sqlite"),
        )


def empty_batch(connector_id: str, capabilities: tuple[str, ...], status: str, error: str | None = None) -> dict[str, Any]:
    return {
        "connector": connector_id,
        "schema_version": 1,
        "capabilities": list(capabilities),
        "source": {"id": connector_id, "availability": status, "coverage": "unknown", "observed_through": None, "error": error},
        "repos": [], "checkouts": [], "issues": [], "prs": [], "lanes": [], "events": [],
    }


def deadline_guard(deadline: float) -> None:
    if time.monotonic() >= deadline:
        raise TimeoutError("connector deadline exceeded")
