from __future__ import annotations

import hashlib
import json
import time
from collections import defaultdict
from datetime import datetime
from typing import Any, Sequence

from . import SCHEMA_VERSION
from .connectors import read_connectors
from .contract import ConnectorConfig, repo_key, repo_name, utc_now

MAX_REPOS = 100
MAX_ITEMS = 2_000
MAX_EVENTS = 5_000
MAX_BYTES = 2 * 1024 * 1024


def _timestamp(value: Any) -> float:
    if not value:
        return 0.0
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).timestamp()
    except ValueError:
        return 0.0


def _merge_repo(current: dict[str, Any], incoming: dict[str, Any]) -> None:
    for field in ("name", "summary"):
        if incoming.get(field) and not current.get(field):
            current[field] = incoming[field]
    for field in ("aliases", "source_refs"):
        current[field] = sorted(set(current.get(field, [])) | set(incoming.get(field, [])))
    actions = current.setdefault("next_actions", [])
    seen = {item.get("title") for item in actions}
    actions.extend(item for item in incoming.get("next_actions", []) if item.get("title") not in seen)


def _classify_pr(pr: dict[str, Any], source_ok: bool) -> tuple[str, str]:
    # Existing producers do not expose required-policy completeness or bind each
    # check/review to the current head. A successful DB read cannot attest readiness.
    return "needs-qa", "Draft" if pr.get("is_draft") else "Verify current head, checks and review requirements"



class FlightdeckAggregator:
    def __init__(self, config: ConnectorConfig):
        self.config = config
        self.boot_id = hashlib.sha256(f"{time.time_ns()}".encode()).hexdigest()[:12]
        self.sequence = 0

    def snapshot(self, timeout: float = 6.0, order: Sequence[str] | None = None) -> dict[str, Any]:
        deadline = time.monotonic() + timeout
        batches = read_connectors(self.config, deadline, order)
        repos: dict[str, dict[str, Any]] = {}
        events: dict[str, dict[str, Any]] = {}
        lanes: dict[str, dict[str, Any]] = {}
        issues: dict[tuple[str, int], dict[str, Any]] = {}
        prs: dict[tuple[str, int], dict[str, Any]] = {}
        checkouts: dict[tuple[str, str, str], dict[str, Any]] = {}
        source_ok = {b["connector"]: b["source"]["availability"] == "ok" for b in batches}
        alias_targets: dict[str, set[str]] = defaultdict(set)
        for batch in batches:
            for incoming in batch["repos"]:
                key = incoming.get("id")
                if isinstance(key, str) and key.startswith("github.com/"):
                    for alias in incoming.get("aliases", []):
                        normalized = repo_key(alias)
                        if normalized and normalized != key:
                            alias_targets[normalized].add(key)

        def canonical(raw: Any) -> Any:
            if not isinstance(raw, str):
                return raw
            explicit = alias_targets.get(raw, set())
            if len(explicit) == 1:
                return next(iter(explicit))
            return raw

        for batch in batches:
            for incoming in batch["repos"][:MAX_REPOS]:
                incoming = dict(incoming)
                key = canonical(incoming.get("id"))
                if not key:
                    continue
                incoming["id"] = key
                current = repos.setdefault(key, {"id": key, "name": repo_name(key), "aliases": [], "source_refs": []})
                _merge_repo(current, incoming)
            for incoming in batch["events"][:MAX_EVENTS]:
                incoming = dict(incoming)
                key = canonical(incoming.get("repo_id"))
                if not key:
                    continue
                incoming["repo_id"] = key
                repos.setdefault(key, {"id": key, "name": repo_name(key), "aliases": [], "source_refs": []})
                identity = f"{key}:{incoming.get('sha')}" if incoming.get("sha") else str(incoming.get("id"))
                prior = events.get(identity)
                if not prior or _timestamp(incoming.get("observed_at")) > _timestamp(prior.get("observed_at")):
                    events[identity] = incoming
            for incoming in batch["lanes"][:MAX_ITEMS]:
                incoming = dict(incoming)
                key = canonical(incoming.get("repo_id"))
                if not key:
                    continue
                incoming["repo_id"] = key
                repos.setdefault(key, {"id": key, "name": repo_name(key), "aliases": [], "source_refs": []})
                identity = str(incoming.get("id") or f"{key}:{incoming.get('agent')}:{incoming.get('task')}")
                prior = lanes.get(identity)
                if not prior or _timestamp(incoming.get("last_prompt_at")) > _timestamp(prior.get("last_prompt_at")):
                    lanes[identity] = incoming
            for incoming in batch["issues"][:MAX_ITEMS]:
                incoming = dict(incoming)
                raw = incoming.get("repo_id")
                key = raw if isinstance(raw, str) and raw.startswith("github.com/") else canonical(raw)
                number = incoming.get("number")
                if key and isinstance(number, int):
                    incoming["repo_id"] = key
                    repos.setdefault(key, {"id": key, "name": repo_name(key), "aliases": [], "source_refs": []})
                    current = issues.setdefault((key, number), {"repo_id": key, "number": number})
                    evidence = current.get("work_evidence", []) + incoming.pop("work_evidence", [])
                    if incoming.get("source_ref") != "xyz_work":
                        if not current.get("fetched_at") or _timestamp(incoming.get("fetched_at")) >= _timestamp(current.get("fetched_at")):
                            current.update(incoming)
                    current["work_evidence"] = sorted(evidence, key=lambda value: json.dumps(value, sort_keys=True))
            for incoming in batch["prs"][:MAX_ITEMS]:
                incoming = dict(incoming)
                key, number = canonical(incoming.get("repo_id")), incoming.get("number")
                if key and isinstance(number, int):
                    incoming["repo_id"] = key
                    repos.setdefault(key, {"id": key, "name": repo_name(key), "aliases": [], "source_refs": []})
                    state, reason = _classify_pr(incoming, source_ok.get(str(incoming.get("source_ref")), False))
                    prs[(key, number)] = {**incoming, "readiness": state, "readiness_reason": reason}
            for incoming in batch["checkouts"][:MAX_ITEMS]:
                incoming = dict(incoming)
                key = canonical(incoming.get("repo_id"))
                path = incoming.get("path") or incoming.get("name")
                if key and path:
                    incoming["repo_id"] = key
                    repos.setdefault(key, {"id": key, "name": repo_name(key), "aliases": [], "source_refs": []})
                    checkouts[(key, str(incoming.get("device") or "unknown"), str(path))] = incoming

        by_repo: dict[str, dict[str, list[dict[str, Any]]]] = defaultdict(lambda: defaultdict(list))
        for group, values in (("events", events.values()), ("lanes", lanes.values()), ("issues", issues.values()), ("prs", prs.values()), ("checkouts", checkouts.values())):
            for item in values:
                by_repo[str(item["repo_id"])][group].append(item)

        output_repos: list[dict[str, Any]] = []
        detail_caps = {"events": 100, "lanes": 30, "issues": 100, "prs": 100, "checkouts": 100}
        detail_truncated = False
        for key, repo in repos.items():
            groups = by_repo[key]
            checkout_count = len(groups["checkouts"])
            for name in detail_caps:
                group = groups[name]
                group.sort(key=lambda item: (any(e.get("status_label") == "in-progress" and e.get("start") for e in item.get("work_evidence", [])),
                                            _timestamp(item.get("occurred_at") or item.get("last_prompt_at") or item.get("updated_at"))), reverse=True)
                if len(group) > detail_caps[name]:
                    detail_truncated = True
                    groups[name] = group[:detail_caps[name]]
            progress = [event for event in groups["events"] if event.get("kind") in {"commit", "review", "check", "milestone", "lifecycle"}]
            repo.update({name: groups[name] for name in detail_caps})
            repo["last_progress_at"] = progress[0].get("occurred_at") if progress else None
            repo["last_intent_at"] = groups["lanes"][0].get("last_prompt_at") if groups["lanes"] else None
            repo["known_checkout_count"] = checkout_count
            repo["checkout_count"] = checkout_count if any(b["connector"] == "topology" and b["source"]["coverage"] == "complete" and 0 <= time.time() - _timestamp(b["source"].get("observed_through")) <= 300 for b in batches) else None
            output_repos.append(repo)

        output_repos.sort(key=lambda repo: (any(any(e.get("status_label") == "in-progress" and e.get("start") for e in item.get("work_evidence", [])) for item in repo.get("issues", [])),
                                           max(_timestamp(repo.get("last_progress_at")), _timestamp(repo.get("last_intent_at")))), reverse=True)
        self.sequence += 1
        source_truncated = any(bool(batch["source"].get("truncated")) for batch in batches)
        snapshot = {
            "schema_version": SCHEMA_VERSION,
            "generated_at": utc_now(),
            "snapshot_id": f"{self.boot_id}:{self.sequence}",
            "sources": [batch["source"] | {"capabilities": batch["capabilities"]} for batch in batches],
            "repos": output_repos[:MAX_REPOS],
            "coverage": "partial" if any(batch["source"]["coverage"] != "complete" for batch in batches) else "complete",
            "truncated": len(output_repos) > MAX_REPOS or detail_truncated or source_truncated,
        }
        if detail_truncated or source_truncated:
            snapshot["coverage"] = "partial"
        encoded = json.dumps(snapshot, separators=(",", ":")).encode()
        while len(encoded) > MAX_BYTES and snapshot["repos"]:
            snapshot["repos"].pop()
            snapshot["truncated"] = True
            snapshot["coverage"] = "partial"
            encoded = json.dumps(snapshot, separators=(",", ":")).encode()
        return snapshot
