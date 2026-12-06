from __future__ import annotations

import argparse
import json
import logging
import mimetypes
import os
import subprocess
import sys
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from .aggregate import FlightdeckAggregator
from .contract import ConnectorConfig
from .stories import StoryStore, story_blocks

LOG = logging.getLogger("flightdeck")
ROOT = Path(__file__).resolve().parents[2]
WEB_ROOT = ROOT / "web" / "flightdeck"
CSP = "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'"


class FlightdeckHandler(BaseHTTPRequestHandler):
    server_version = "Flightdeck/1"

    def _headers(self, status: int, content_type: str, length: int) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(length))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", CSP)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()

    def _loopback_host(self, host: str, *, require_port: bool = False) -> bool:
        names = {"127.0.0.1", "localhost", "[::1]"}
        return host in {f"{name}:{self.server.server_port}" for name in names} or (
            not require_port and host in names
        )

    def do_GET(self) -> None:  # noqa: N802
        started = time.monotonic()
        host = self.headers.get("Host", "")
        if not self._loopback_host(host):
            self._send_json({"error": "loopback host required"}, HTTPStatus.FORBIDDEN)
            return
        path = urlsplit(self.path).path
        if path in {"/flightdeck.json", "/flightdeck/timeline.json"}:
            try:
                body = self.server.aggregator.snapshot()  # type: ignore[attr-defined]
                if path == "/flightdeck/timeline.json":
                    stories = self.server.stories.view(body["repos"])  # type: ignore[attr-defined]
                    self._send_json({"snapshot": body, "stories": stories})
                else:
                    self._send_json(body)
                LOG.info("snapshot id=%s repos=%s duration_ms=%d", body["snapshot_id"], len(body["repos"]), (time.monotonic() - started) * 1000)
            except Exception as exc:  # boundary: return a bounded failure, keep server alive
                LOG.exception("snapshot failed")
                self._send_json({"error": type(exc).__name__, "message": "snapshot unavailable"}, HTTPStatus.SERVICE_UNAVAILABLE)
            return
        if path in {"/", "/flightdeck", "/flightdeck/"}:
            path = "/index.html"
        elif path in {"/timeline", "/timeline/", "/flightdeck/timeline", "/flightdeck/timeline/"}:
            path = "/timeline.html"
        elif path.startswith("/flightdeck/"):
            path = path.removeprefix("/flightdeck")
        candidate = (WEB_ROOT / path.lstrip("/")).resolve()
        if WEB_ROOT.resolve() not in candidate.parents or not candidate.is_file():
            self._send_json({"error": "not found"}, HTTPStatus.NOT_FOUND)
            return
        body = candidate.read_bytes()
        self._headers(HTTPStatus.OK, mimetypes.guess_type(candidate.name)[0] or "application/octet-stream", len(body))
        self.wfile.write(body)

    def do_POST(self) -> None:  # noqa: N802
        host = self.headers.get("Host", "")
        if not self._loopback_host(host, require_port=True) or self.headers.get("Origin") != f"http://{host}":
            self._send_json({"error": "same-origin loopback request required"}, HTTPStatus.FORBIDDEN)
            return
        if self.path not in {"/flightdeck/favorite", "/flightdeck/story"}:
            self._send_json({"error": "not found"}, HTTPStatus.NOT_FOUND)
            return
        stories = self.server.stories  # type: ignore[attr-defined]
        if stories.devices is None:
            self._send_json({"error": "Git Pulse device is unconfigured"}, HTTPStatus.SERVICE_UNAVAILABLE)
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if self.headers.get_content_type() != "application/json" or not 0 < size <= 2048:
                raise ValueError
            value = json.loads(self.rfile.read(size))
            if not isinstance(value, dict) or not isinstance(value.get("repo_id"), str):
                raise ValueError
            if self.path.endswith("/favorite") and type(value.get("starred")) is not bool:
                raise ValueError
        except (ValueError, UnicodeError):
            self._send_json({"error": "invalid request"}, HTTPStatus.BAD_REQUEST)
            return

        try:
            snapshot = self.server.aggregator.snapshot()  # type: ignore[attr-defined]
            repo = next((repo for repo in snapshot["repos"] if repo["id"] == value["repo_id"]), None)
            if repo is None:
                self._send_json({"error": "repository no longer in snapshot"}, HTTPStatus.NOT_FOUND)
            elif self.path.endswith("/favorite"):
                stories.set_favorite(repo["id"], value["starred"])
                self._send_json(stories.view(snapshot["repos"]))
            elif repo["id"] not in stories.favorites():
                self._send_json({"error": "star the repository first"}, HTTPStatus.FORBIDDEN)
            elif not stories.can_generate:
                self._send_json({"error": "Haiku needs Claude Code"}, HTTPStatus.SERVICE_UNAVAILABLE)
            else:
                for metadata, evidence in story_blocks(repo):
                    if metadata["key"] == value.get("key"):
                        self._send_json(stories.generate(metadata, evidence))
                        return
                self._send_json({"error": "activity changed, refresh before generating"}, HTTPStatus.CONFLICT)
        except (OSError, RuntimeError, KeyError, ValueError, subprocess.SubprocessError) as exc:
            LOG.warning("Flightdeck update failed (%s)", type(exc).__name__)
            self._send_json({"error": "Flightdeck update failed. Retry after refreshing."}, HTTPStatus.SERVICE_UNAVAILABLE)

    def _send_json(self, value: object, status: int = HTTPStatus.OK) -> None:
        body = json.dumps(value, separators=(",", ":")).encode()
        self._headers(status, "application/json; charset=utf-8", len(body))
        self.wfile.write(body)

    def log_message(self, fmt: str, *args: object) -> None:
        LOG.debug(fmt, *args)


class FlightdeckServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, address: tuple[str, int], config: ConnectorConfig):
        super().__init__(address, FlightdeckHandler)
        self.aggregator = FlightdeckAggregator(config)
        self.stories = StoryStore(config.git_pulse_dir, os.environ.get("FLIGHTDECK_PULSE_DEVICE", ""))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Serve the local Flightdeck dashboard")
    parser.add_argument("--host", default="127.0.0.1", choices=("127.0.0.1", "::1"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("FLIGHTDECK_PORT", "8768")))
    args = parser.parse_args(argv)
    logging.basicConfig(level=os.environ.get("FLIGHTDECK_LOG_LEVEL", "INFO"), format="%(asctime)s %(levelname)s %(name)s %(message)s")
    server = FlightdeckServer((args.host, args.port), ConnectorConfig.from_environment())
    LOG.info("serving http://%s:%d/flightdeck/", args.host, server.server_port)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
