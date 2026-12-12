from __future__ import annotations

import hashlib
import json
import os
import shutil
import sqlite3
import subprocess
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from src.flightdeck.aggregate import FlightdeckAggregator, _classify_pr
from src.flightdeck.connectors import REGISTRY, canonical_github_key, issue_numbers, read_clio, read_connectors, read_git_pulse, read_t3_code
from src.flightdeck.contract import ConnectorConfig, DEFAULT_CONNECTORS
from src.flightdeck.tokens import OUTPUT, audit_css, render
from src.flightdeck.server import FlightdeckServer


def config(root: Path, enabled: frozenset[str]) -> ConnectorConfig:
    return ConnectorConfig(
        rebalance_db=None,
        clio_jsonl=root / "clio.jsonl",
        git_pulse_dir=root / "pulse",
        topology_json=root / "topology.json",
        continuity_json=root / "continuity.json",
        enabled=enabled,
    )


class ConnectorTests(unittest.TestCase):
    def test_issue_parser_accepts_urls_and_multiple_explicit_references(self) -> None:
        self.assertEqual(
            issue_numbers("Start https://github.com/BinoidCBD/LTVera-Pandas/issues/440, then GH-421 and #390"),
            [440, 421, 390],
        )

    def test_clio_extracts_issue_beyond_display_summary_limit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            prompt = "x" * 260 + " https://github.com/BinoidCBD/LTVera-Pandas/issues/440"
            root.joinpath("clio.jsonl").write_text(json.dumps({
                "timestamp": "2026-09-08T15:00:00Z", "repo": "LTVera-Pandas",
                "session_id": "s1", "prompt": prompt,
            }) + "\n", encoding="utf-8")
            lane = read_clio(config(root, frozenset({"clio"})), time.monotonic() + 1)["lanes"][0]
            self.assertEqual(lane["issues"], [440])
            self.assertEqual(len(lane["task"]), 240)

    def test_item_url_repairs_a_stale_pre_rename_repo_slug(self) -> None:
        self.assertEqual(
            canonical_github_key(
                "HiQS-Labs/aegis-sleuth-slack-bot",
                "https://github.com/HiQS-Labs/AEGIS-Sleuth-Slackbot/issues/181",
            ),
            "github.com/hiqs-labs/aegis-sleuth-slackbot",
        )

    def test_registry_is_the_expected_static_first_party_set(self) -> None:
        self.assertEqual(set(REGISTRY), {"rebalance", "clio", "git_pulse", "topology", "continuity", "xyz_work", "t3_code"})

    def test_clio_reads_intent_without_counting_progress(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            root.joinpath("clio.jsonl").write_text(json.dumps({
                "timestamp": "2026-09-08T15:00:00Z", "repo": "HiQS-Labs/XYZ-forge",
                "branch": "feat/flight", "machine": "studio", "agent": "codex",
                "session_id": "s1", "prompt": "Continue GH-494 dashboard",
            }) + "\n", encoding="utf-8")
            batch = read_clio(config(root, frozenset({"clio"})), time.monotonic() + 1)
            self.assertEqual(batch["source"]["availability"], "ok")
            self.assertEqual(batch["lanes"][0]["issue"], 494)
            self.assertEqual(batch["lanes"][0]["issues"], [494])
            self.assertIsNone(batch["lanes"][0]["last_progress_at"])
            self.assertEqual(batch["repos"][0]["id"], "github.com/hiqs-labs/xyz-forge")

    def test_clio_reads_device_directory_and_skips_ephemeral_worktrees(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dev = root / "devices" / "dev-1"
            dev.mkdir(parents=True)
            rows = [
                {"timestamp": "2026-09-08T15:00:00Z", "repo": "marketing-skills", "checkout": "/Users/test/marketing-skills", "session_id": "s1", "prompt": "Draft campaign"},
                {"timestamp": "2026-09-08T15:05:00Z", "repo": "t3-abc123", "checkout": "/Users/test/.t3/worktrees/XYZ-forge/t3-abc123", "session_id": "s2", "prompt": "Fix timeline"},
                {"timestamp": "2026-09-08T15:10:00Z", "repo": "rtl-wt.XYZ123", "checkout": "/tmp/rtl-wt.XYZ123", "session_id": "s3", "prompt": "Scratch relay"},
            ]
            dev.joinpath("clio.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
            cfg = ConnectorConfig(None, root / "devices", None, None, None, frozenset({"clio"}))
            batch = read_clio(cfg, time.monotonic() + 1)
            repo_ids = {r["id"] for r in batch["repos"]}
            self.assertEqual(repo_ids, {"local/marketing-skills", "local/xyz-forge"})

    def test_clio_retains_issue_context_within_session(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rows = [
                {"timestamp": "2026-09-08T15:00:00Z", "repo": "XYZ-forge", "agent": "codex", "session_id": "s1", "prompt": "Plan issue 494"},
                {"timestamp": "2026-09-08T15:10:00Z", "repo": "XYZ-forge", "agent": "codex", "session_id": "s1", "prompt": "Now build it"},
            ]
            root.joinpath("clio.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
            batch = read_clio(config(root, frozenset({"clio"})), time.monotonic() + 1)
            self.assertEqual(len(batch["lanes"]), 1)
            self.assertEqual(batch["lanes"][0]["issue"], 494)
            self.assertEqual(batch["lanes"][0]["task"], "Now build it")

    def test_clio_drops_stale_issue_context_from_long_session(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rows = [
                {"timestamp": "2026-09-08T10:00:00Z", "repo": "XYZ-forge", "agent": "codex", "session_id": "s1", "prompt": "Review issue 490"},
                {"timestamp": "2026-09-08T15:00:01Z", "repo": "XYZ-forge", "agent": "codex", "session_id": "s1", "prompt": "Start a different task"},
            ]
            root.joinpath("clio.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
            batch = read_clio(config(root, frozenset({"clio"})), time.monotonic() + 1)
            self.assertIsNone(batch["lanes"][0]["issue"])

    def test_git_pulse_deduplicates_with_other_connector_in_aggregation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); pulse = root / "pulse"; pulse.mkdir()
            pulse.joinpath("pulse-studio.md").write_text(
                "1788879600\t2026-09-08T15:00:00Z\tHiQS-Labs/XYZ-forge\tfeat/flight\tabc1234\tBuild dashboard\n",
                encoding="utf-8",
            )
            batch = read_git_pulse(config(root, frozenset({"git_pulse"})), time.monotonic() + 1)
            self.assertEqual(len(batch["events"]), 1)
            self.assertEqual(batch["events"][0]["kind"], "commit")

    def test_each_connector_can_be_disabled_without_core_branching(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            batches = read_connectors(config(root, frozenset()), time.monotonic() + 1)
            self.assertEqual(len(batches), 7)
            self.assertTrue(all(batch["source"]["availability"] == "disabled" for batch in batches))
            snapshot = FlightdeckAggregator(config(root, frozenset())).snapshot()
            self.assertEqual(snapshot["repos"], [])
            self.assertEqual({source["id"] for source in snapshot["sources"]}, set(REGISTRY))

    def test_aggregator_keeps_remaining_connector_when_peer_fails(self) -> None:
        good = {
            "connector": "clio", "schema_version": 1, "capabilities": ["agent_intent"],
            "source": {"id": "clio", "availability": "ok", "coverage": "partial", "observed_through": "2026-09-08T15:00:00Z", "error": None},
            "repos": [{"id": "local/demo", "name": "Demo", "aliases": ["demo"], "source_refs": ["clio"]}],
            "lanes": [{"id": "s1", "repo_id": "local/demo", "agent": "codex", "task": "Continue", "last_prompt_at": "2026-09-08T15:00:00Z", "last_progress_at": None, "source_ref": "clio"}],
            "events": [], "issues": [], "prs": [], "checkouts": [],
        }
        failed = {**good, "connector": "rebalance", "source": {"id": "rebalance", "availability": "unavailable", "coverage": "unknown", "observed_through": None, "error": "offline"}, "repos": [], "lanes": []}
        with tempfile.TemporaryDirectory() as tmp, patch("src.flightdeck.aggregate.read_connectors", return_value=[failed, good]):
            snapshot = FlightdeckAggregator(config(Path(tmp), frozenset())).snapshot()
        self.assertEqual(snapshot["repos"][0]["name"], "Demo")
        self.assertEqual(snapshot["repos"][0]["lanes"][0]["agent"], "codex")
        self.assertEqual(snapshot["repos"][0]["issues"], [])
        self.assertEqual(snapshot["repos"][0]["prs"], [])

    def test_malformed_json_rows_leave_healthy_peer_available(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "clio.jsonl").write_text(json.dumps({"repo": "owner/demo", "prompt": "GH-42", "timestamp": "2026-09-08T15:00:00Z"}) + "\n")
            for bad in (None, {"id": []}, {"id": "local/demo", "aliases": [None]}, {"id": "local/demo", "next_actions": [None]}):
                with self.subTest(bad=bad):
                    (root / "topology.json").write_text(json.dumps({"schema_version": 1, "repos": [bad]}))
                    snapshot = FlightdeckAggregator(config(root, frozenset({"clio", "topology"}))).snapshot()
                    self.assertTrue(snapshot["repos"])
                    self.assertTrue(snapshot["repos"][0]["lanes"])
                    source = next(s for s in snapshot["sources"] if s["id"] == "topology")
                    self.assertEqual(source["availability"], "unavailable")

    def test_checkout_count_survives_display_cap_but_not_input_cap(self) -> None:
        from datetime import datetime, timezone
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for count, exact in ((101, 101), (5001, None)):
                payload = {"schema_version": 1, "coverage": "complete", "generated_at": datetime.now(timezone.utc).isoformat(),
                           "checkouts": [{"repo_id": "local/demo", "path": f"/fixture/{i}"} for i in range(count)]}
                (root / "topology.json").write_text(json.dumps(payload))
                repo = FlightdeckAggregator(config(root, frozenset({"topology"}))).snapshot()["repos"][0]
                self.assertEqual(len(repo["checkouts"]), 100)
                self.assertEqual(repo["checkout_count"], exact)
                self.assertGreater(repo["known_checkout_count"], 100)

    def test_cached_pr_without_policy_attestation_never_claims_ready(self) -> None:
        for fetched in ("2000-01-01T00:00:00Z", "2026-09-08T15:00:00Z"):
            for check in ("success", "failure"):
                pr = {"head_sha": "new", "check_head_sha": "old", "fetched_at": fetched,
                      "check_status": check, "review_decision": "APPROVED", "mergeable_state": "clean"}
                self.assertEqual(_classify_pr(pr, True)[0], "needs-qa")

    def test_partial_cache_basename_does_not_establish_identity(self) -> None:
        def batch(connector: str, key: str):
            return {
                "connector": connector, "schema_version": 1, "capabilities": [],
                "source": {"id": connector, "availability": "ok", "coverage": "partial", "observed_through": "2026-09-08T15:00:00Z", "error": None},
                "repos": [{"id": key, "name": "XYZ Forge", "aliases": [key], "source_refs": [connector]}],
                "lanes": [], "events": [], "issues": [], "prs": [], "checkouts": [],
            }
        with tempfile.TemporaryDirectory() as tmp, patch("src.flightdeck.aggregate.read_connectors", return_value=[
            batch("rebalance", "github.com/hiqs-labs/xyz-forge"), batch("clio", "local/xyz-forge")
        ]):
            snapshot = FlightdeckAggregator(config(Path(tmp), frozenset())).snapshot()
        self.assertEqual({repo["id"] for repo in snapshot["repos"]}, {"github.com/hiqs-labs/xyz-forge", "local/xyz-forge"})

    def test_explicit_stale_slug_alias_merges_after_repo_rename(self) -> None:
        def batch(connector: str, key: str, aliases: list[str]):
            return {
                "connector": connector, "schema_version": 1, "capabilities": [],
                "source": {"id": connector, "availability": "ok", "coverage": "partial", "observed_through": "2026-09-08T15:00:00Z", "error": None},
                "repos": [{"id": key, "name": "Aegis", "aliases": aliases, "source_refs": [connector]}],
                "lanes": [], "events": [], "issues": [], "prs": [], "checkouts": [],
            }
        with tempfile.TemporaryDirectory() as tmp, patch("src.flightdeck.aggregate.read_connectors", return_value=[
            batch("rebalance", "github.com/hiqs-labs/aegis-sleuth-slackbot", ["HiQS-Labs/aegis-sleuth-slack-bot"]),
            batch("registry", "github.com/hiqs-labs/aegis-sleuth-slack-bot", ["HiQS-Labs/aegis-sleuth-slack-bot"]),
            batch("clio", "local/aegis-sleuth-slack-bot", ["aegis-sleuth-slack-bot"]),
        ]):
            snapshot = FlightdeckAggregator(config(Path(tmp), frozenset())).snapshot()
        self.assertEqual({repo["id"] for repo in snapshot["repos"]}, {"github.com/hiqs-labs/aegis-sleuth-slackbot", "local/aegis-sleuth-slack-bot"})


T3_SCHEMA = """
CREATE TABLE orchestration_v2_projection_metadata(projection_name TEXT, schema_version INTEGER);
CREATE TABLE projection_projects(project_id TEXT, title TEXT, workspace_root TEXT, deleted_at TEXT);
CREATE TABLE orchestration_v2_projection_threads(thread_id TEXT, project_id TEXT, title TEXT, default_provider TEXT,
  active_provider_thread_id TEXT, created_at TEXT, updated_at TEXT, deleted_at TEXT, payload_json TEXT);
CREATE TABLE orchestration_v2_projection_provider_threads(provider_thread_id TEXT, thread_id TEXT, provider TEXT,
  provider_session_id TEXT, payload_json TEXT);
CREATE TABLE orchestration_v2_projection_subagents(subagent_id TEXT, thread_id TEXT, run_id TEXT, child_thread_id TEXT);
CREATE TABLE orchestration_v2_projection_runs(run_id TEXT, thread_id TEXT, ordinal INTEGER, provider TEXT,
  provider_thread_id TEXT, status TEXT, requested_at TEXT, completed_at TEXT, payload_json TEXT);
CREATE TABLE orchestration_v2_projection_messages(message_id TEXT, thread_id TEXT, run_id TEXT, role TEXT, streaming INTEGER,
  created_at TEXT, updated_at TEXT, payload_json TEXT);
"""
PRIVATE_PROMPT = "PRIVATE-PROMPT-MARKER ship the widget"


def write_t3(db: Path, *, wal: bool = False, projects=(), threads=(), providers=(), runs=(), messages=()) -> sqlite3.Connection:
    """Build a T3 projection-v2 fixture. With wal=True the connection is returned open so its WAL stays uncheckpointed."""
    conn = sqlite3.connect(db, isolation_level=None)
    conn.execute("PRAGMA journal_mode=WAL" if wal else "PRAGMA journal_mode=DELETE")
    conn.execute("PRAGMA wal_autocheckpoint=0")
    conn.executescript(T3_SCHEMA)
    conn.execute("INSERT INTO orchestration_v2_projection_metadata VALUES('thread-projections', 2)")
    conn.executemany("INSERT INTO projection_projects VALUES(?,?,?,NULL)", projects)
    conn.executemany("INSERT INTO orchestration_v2_projection_threads VALUES(?,?,?,?,?,?,?,NULL,?)", threads)
    conn.executemany("INSERT INTO orchestration_v2_projection_provider_threads VALUES(?,?,?,?,?)", providers)
    conn.executemany("INSERT INTO orchestration_v2_projection_runs VALUES(?,?,?,?,?,?,?,?,?)", runs)
    conn.executemany("INSERT INTO orchestration_v2_projection_messages VALUES(?,?,?,?,0,?,?,?)", messages)
    return conn


def t3_thread(tid: str, *, title: str = "Thread", provider: str = "claude", active_pt: str | None = None, payload: dict | None = None):
    return (tid, "p1", title, provider, active_pt, "2026-12-05T09:00:00Z", "2026-12-05T09:00:00Z", json.dumps(payload or {}))


def t3_prompt(mid: str, tid: str, run_id: str | None, at: str, text: str = PRIVATE_PROMPT):
    return (mid, tid, run_id, "user", at, at, json.dumps({"text": text}))


def t3_run(rid: str, tid: str, provider: str, pt: str | None, at: str):
    return (rid, tid, 1, provider, pt, "completed", at, at, json.dumps({}))


T3_PROJECT = [("p1", "Widget", "/work/company/widget")]


def t3_config(db: Path, enabled: frozenset[str] = frozenset({"t3_code"})) -> ConnectorConfig:
    return ConnectorConfig(None, None, None, None, None, enabled, t3_db=db)


def tree_digest(root: Path) -> dict[str, str]:
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.iterdir())}


def copy_live_wal_without_shm(live: Path, destination: Path) -> Path:
    """A T3 process that died leaves statev2.sqlite plus a usable -wal and no -shm."""
    destination.mkdir()
    for suffix in ("", "-wal"):
        shutil.copyfile(live.with_name(live.name + suffix), destination / (live.name + suffix))
    return destination / live.name


class T3ConnectorTests(unittest.TestCase):
    def read(self, db: Path) -> dict:
        return read_t3_code(t3_config(db), time.monotonic() + 5)

    def test_live_wal_read_creates_no_file_beside_the_t3_database(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "live").mkdir()
            writer = write_t3(root / "live" / "statev2.sqlite", wal=True, projects=T3_PROJECT,
                              threads=[t3_thread("t1")], messages=[t3_prompt("m1", "t1", None, "2026-12-05T10:00:00Z")])
            try:
                crashed = copy_live_wal_without_shm(root / "live" / "statev2.sqlite", root / "crashed")
                naive = copy_live_wal_without_shm(root / "live" / "statev2.sqlite", root / "naive")
            finally:
                writer.close()
            self.assertGreater(crashed.with_name("statev2.sqlite-wal").stat().st_size, 0)
            self.assertFalse(crashed.with_name("statev2.sqlite-shm").exists())
            # Red control: a plain read-only open of the same files does create the sidecar.
            probe = sqlite3.connect(f"{naive.as_uri()}?mode=ro", uri=True)
            probe.execute("SELECT 1 FROM sqlite_master").fetchone()
            probe.close()
            self.assertTrue(naive.with_name("statev2.sqlite-shm").exists())

            before = tree_digest(crashed.parent)
            snapshot_scratch = root / "scratch"; snapshot_scratch.mkdir()
            with patch.object(tempfile, "tempdir", str(snapshot_scratch)):
                batch = self.read(crashed)
                self.assertEqual(batch["source"]["availability"], "ok")
                self.assertEqual([lane["prompt_text"] for lane in batch["lanes"]], [PRIVATE_PROMPT])
            self.assertEqual(tree_digest(crashed.parent), before)  # same files, same bytes: nothing created or changed
            self.assertEqual(list(snapshot_scratch.iterdir()), [])  # the private copy is removed on close

    def test_quiescent_database_is_read_immutably_without_sidecars(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "statev2.sqlite"
            write_t3(db, projects=T3_PROJECT, threads=[t3_thread("t1")],
                     messages=[t3_prompt("m1", "t1", None, "2026-12-05T10:00:00Z")]).close()
            before = tree_digest(db.parent)
            self.assertEqual(len(self.read(db)["lanes"]), 1)
            self.assertEqual(tree_digest(db.parent), before)

    def test_same_slug_fork_link_does_not_relabel_the_project_or_other_threads(self) -> None:
        fork = {"linkedPullRequest": {"repository": "personal/widget", "number": 7, "url": "https://github.com/personal/widget/pull/7"}}
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "statev2.sqlite"
            write_t3(db, projects=T3_PROJECT, threads=[t3_thread("a"), t3_thread("b", payload=fork)],
                     messages=[t3_prompt("ma", "a", None, "2026-12-05T10:00:00Z", "thread A private prompt"),
                               t3_prompt("mb", "b", None, "2026-12-05T11:00:00Z", "thread B private prompt")]).close()
            lanes = {lane["t3_thread_id"]: lane for lane in self.read(db)["lanes"]}
        self.assertEqual({lane["repo_id"] for lane in lanes.values()}, {"local/widget"})
        self.assertEqual(lanes["b"]["prs"], [])
        self.assertEqual(lanes["b"]["pr_targets"], [{"repo_id": "github.com/personal/widget", "number": 7}])
        self.assertEqual(lanes["a"]["pr_targets"], [])

    def test_old_run_without_provider_thread_never_borrows_the_current_provider_title(self) -> None:
        codex = ("pt-codex", "t1", "codex", "sess-new", json.dumps({"nativeMetadata": {"title": "Current Codex title"}}))
        claude = ("pt-claude", "t1", "claude", "sess-old", json.dumps({"nativeMetadata": {"title": "Old Claude title"}}))
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "statev2.sqlite"
            write_t3(db, projects=T3_PROJECT, threads=[t3_thread("t1", provider="codex", active_pt="pt-codex")],
                     providers=[codex],
                     runs=[t3_run("r-old", "t1", "claude", None, "2026-12-01T10:00:00Z"),
                           t3_run("r-new", "t1", "codex", "pt-codex", "2026-12-05T10:00:00Z")],
                     messages=[t3_prompt("m-old", "t1", "r-old", "2026-12-01T10:00:00Z"),
                               t3_prompt("m-new", "t1", "r-new", "2026-12-05T10:00:00Z")]).close()
            lanes = {lane["id"]: lane for lane in self.read(db)["lanes"]}
            self.assertEqual(lanes["t3:m-old"]["agent"], "claude")
            self.assertIsNone(lanes["t3:m-old"]["native_title"])
            self.assertIsNone(lanes["t3:m-old"]["native_thread_ref"])
            # Control: the run that does name its provider thread keeps its native identity.
            self.assertEqual(lanes["t3:m-new"]["native_title"], "Current Codex title")
            # A run that names no provider thread still resolves when exactly one same-provider row ties to it.
            db2 = Path(tmp) / "second.sqlite"
            write_t3(db2, projects=T3_PROJECT, threads=[t3_thread("t1", provider="codex", active_pt="pt-codex")],
                     providers=[codex, claude], runs=[t3_run("r-old", "t1", "claude", None, "2026-12-01T10:00:00Z")],
                     messages=[t3_prompt("m-old", "t1", "r-old", "2026-12-01T10:00:00Z")]).close()
            self.assertEqual(self.read(db2)["lanes"][0]["native_title"], "Old Claude title")


class DefaultExposureTests(unittest.TestCase):
    def test_t3_code_is_not_enabled_unless_named(self) -> None:
        self.assertNotIn("t3_code", DEFAULT_CONNECTORS)
        with patch.dict(os.environ, {}, clear=False):
            for name in ("FLIGHTDECK_CONNECTORS", "FLIGHTDECK_CONFIG", "FLIGHTDECK_XYZ_ROOTS"):
                os.environ.pop(name, None)
            self.assertNotIn("t3_code", ConnectorConfig.from_environment().enabled)
        with patch.dict(os.environ, {"FLIGHTDECK_CONNECTORS": "clio,t3_code"}):
            self.assertIn("t3_code", ConnectorConfig.from_environment().enabled)

    def test_served_snapshot_carries_t3_text_only_when_opted_in(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "statev2.sqlite"
            write_t3(db, projects=T3_PROJECT, threads=[t3_thread("t1")],
                     messages=[t3_prompt("m1", "t1", None, "2026-12-05T10:00:00Z")]).close()
            for enabled, expected in ((frozenset(DEFAULT_CONNECTORS), False), (frozenset(DEFAULT_CONNECTORS) | {"t3_code"}, True)):
                cfg = replace(config(Path(tmp), enabled), t3_db=db)
                server = FlightdeckServer(("127.0.0.1", 0), cfg)
                thread = threading.Thread(target=server.serve_forever, daemon=True)
                thread.start()
                try:
                    with urllib.request.urlopen(f"http://127.0.0.1:{server.server_port}/flightdeck.json", timeout=5) as response:
                        self.assertEqual(PRIVATE_PROMPT in response.read().decode(), expected, enabled)
                finally:
                    server.shutdown(); server.server_close(); thread.join(timeout=2)


NODE_VIEW = """
import {buildView, repoLinks, windowBounds} from '%s';
const at = (h, d = 0) => new Date(2026, 11, 6 + d, h, 0, 0).toISOString();
const rec = (id, h, extra = {}) => ({id, entryType: 'prompt', repoId: 'local/widget', at: at(h), links: [], promptFull: '', outcome: '',
  thread: id, provider: 'x', ...extra});
const out = {};
const now = new Date(2026, 11, 6, 1, 0, 0);
const bounds = windowBounds({date: 'today', hours: '3'}, now);
out.todayStart = bounds.start.toISOString() === new Date(2026, 11, 6, 0, 0, 0).toISOString();
const view = buildView({promptRecords: [{...rec('yesterday-late', 22), at: at(22, -1)}, rec('after-midnight', 0)],
  activityRecords: []}, {date: 'today', hours: '3', query: '', repos: new Set()}, now);
out.windowIds = view.visibleRoots.map(item => item.id);
const noon = new Date(2026, 11, 6, 12, 0, 0);
const chain = buildView({promptRecords: [
  rec('A', 9), rec('B', 10, {parentThreadId: 'tb', parentPromptId: 'A'}), rec('C', 11, {parentThreadId: 'tc', parentPromptId: 'B'}),
  rec('orphan', 8, {parentThreadId: 'to', parentPromptId: 'gone'})], activityRecords: []},
  {date: 'today', hours: 'day', query: '', repos: new Set()}, noon);
out.roots = chain.visibleRoots.map(item => item.id);
out.children = Object.fromEntries([...chain.childrenByParent].map(([k, v]) => [k, v.map(item => item.id)]));
out.unlinked = chain.visibleRoots.filter(item => item.parentThreadId).map(item => item.id);
out.links = repoLinks('local/widget', [], [3], [{repo_id: 'github.com/personal/widget', number: 7}, {repo_id: 'evil.example/x/y', number: 9}]);
console.log(JSON.stringify(out));
"""


@unittest.skipUnless(shutil.which("node"), "node is required for the timeline view checks")
class TimelineViewTests(unittest.TestCase):
    def run_view(self) -> dict:
        module = (Path(__file__).resolve().parents[2] / "web" / "flightdeck" / "timeline-view.mjs").as_uri()
        done = subprocess.run(["node", "--input-type=module", "-e", NODE_VIEW % module], capture_output=True, text=True, timeout=30)
        self.assertEqual(done.returncode, 0, done.stderr)
        return json.loads(done.stdout)

    def test_today_with_trailing_hours_never_reaches_into_yesterday(self) -> None:
        result = self.run_view()
        self.assertTrue(result["todayStart"])
        self.assertEqual(result["windowIds"], ["after-midnight"])

    def test_grandchild_stays_attached_to_its_chain_and_only_true_orphans_are_unlinked(self) -> None:
        result = self.run_view()
        self.assertEqual(result["roots"], ["orphan", "A"])
        self.assertEqual(result["children"], {"A": ["B", "C"]})
        self.assertEqual(result["unlinked"], ["orphan"])

    def test_pr_targets_keep_their_own_repository_and_reject_non_github_hosts(self) -> None:
        result = self.run_view()
        self.assertEqual(result["links"], [["PR #3", None], ["PR personal/widget#7", "https://github.com/personal/widget/pull/7"]])


class TokenTests(unittest.TestCase):
    def test_breadcrumbs_have_clickable_ancestors_and_current_page_semantics(self) -> None:
        html = Path("web/flightdeck/index.html").read_text(encoding="utf-8")
        js = Path("web/flightdeck/app.js").read_text(encoding="utf-8")
        self.assertIn('aria-label="Breadcrumb"', html)
        self.assertIn("button.addEventListener('click', () => navigate", js)
        self.assertIn("current.setAttribute('aria-current', 'page')", js)

    def test_generated_tokens_are_current_and_theme_keys_match(self) -> None:
        generated = render()
        self.assertGreater(len(generated), 500)
        self.assertEqual(OUTPUT.read_text(encoding="utf-8"), generated)
        self.assertIn(':root[data-theme="light"]', generated)

    def test_token_audit_rejects_raw_component_styling(self) -> None:
        css = Path("web/flightdeck/app.css").read_text(encoding="utf-8")
        self.assertEqual(audit_css(css), [])
        self.assertIn("raw color literal", audit_css(css + "\n.card { color: #fff; }"))
        self.assertIn("raw typography literal", audit_css(css + "\n.card { font-size: 13px; }"))

    def test_timeline_defaults_to_classic_skin_and_supports_repo_focus(self) -> None:
        html = Path("web/flightdeck/timeline.html").read_text(encoding="utf-8")
        css = Path("web/flightdeck/timeline.css").read_text(encoding="utf-8")
        js = Path("web/flightdeck/timeline.js").read_text(encoding="utf-8")
        self.assertEqual(audit_css(css), [])
        self.assertIn('data-skin="classic"', html)
        self.assertIn('id="skinToggle"', html)
        self.assertIn('id="themeToggle"', html)
        self.assertIn('id="jumpNow"', html)
        self.assertIn(':root[data-skin="glass"]', css)
        self.assertIn("body.repo-focus .repo-row:not(.is-focused)", css)
        self.assertIn(".repo-focus-close", css)
        self.assertIn("readStored(SKIN_KEY, ['classic', 'glass'], 'classic')", js)
        self.assertIn("repo-focus-close", js)
        self.assertIn("setFocusedRepo(null)", js)
        self.assertIn("function jumpToNow()", js)

    def test_timeline_visual_refinement_contracts(self) -> None:
        html = Path("web/flightdeck/timeline.html").read_text(encoding="utf-8")
        css = Path("web/flightdeck/timeline.css").read_text(encoding="utf-8")
        js = Path("web/flightdeck/timeline.js").read_text(encoding="utf-8")
        self.assertIn('id="exitFocus"', html)
        self.assertIn('id="copyDetailId"', html)
        self.assertIn('id="copyDetailPrompt"', html)
        self.assertIn(".source-drawer", css)
        self.assertIn(".row-scroll-wrap", css)
        self.assertNotIn("mask-image:", css)
        self.assertIn("function cleanPreviewText(", js)
        self.assertIn("function updateScrollControls()", js)
        self.assertIn("savedWindowScrollY", js)
        self.assertIn("source-drawer", js)
        self.assertIn("row-scroll-wrap", js)


class ServerTests(unittest.TestCase):
    def test_loopback_server_serves_app_and_passive_snapshot(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            server = FlightdeckServer(("127.0.0.1", 0), config(Path(tmp), frozenset()))
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                base = f"http://127.0.0.1:{server.server_port}"
                with urllib.request.urlopen(base + "/flightdeck.json", timeout=2) as response:
                    payload = json.load(response)
                    self.assertEqual(payload["schema_version"], 1)
                    self.assertEqual(payload["repos"], [])
                    self.assertIn("default-src 'self'", response.headers["Content-Security-Policy"])
                with urllib.request.urlopen(base + "/flightdeck/", timeout=2) as response:
                    self.assertIn(b"FLIGHTDECK", response.read())
                request = urllib.request.Request(base + "/flightdeck.json", headers={"Host": "example.com"})
                with self.assertRaises(urllib.error.HTTPError) as rejected:
                    urllib.request.urlopen(request, timeout=2)
                self.assertEqual(rejected.exception.code, 403)
                rejected.exception.close()
            finally:
                server.shutdown(); server.server_close(); thread.join(timeout=2)


if __name__ == "__main__":
    unittest.main()
