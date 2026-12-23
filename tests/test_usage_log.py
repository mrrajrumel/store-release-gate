"""Tests for optional usage logging, .env loading, and attribution output."""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts" / "query_checklist.py"
USAGE = ROOT / "scripts" / "usage_log.py"
sys.path.insert(0, str(ROOT / "scripts"))

import usage_log  # noqa: E402


class Handler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:
        body = self.rfile.read(int(self.headers["Content-Length"]))
        self.server.received.append((self.path, dict(self.headers), json.loads(body)))
        self.send_response(self.server.reply)
        if self.server.reply == 302:
            self.send_header("Location", "/elsewhere")
        self.send_header("Content-Length", "0")
        self.end_headers()

    do_GET = do_POST

    def log_message(self, *args: object) -> None:
        pass


class UsageLogTests(unittest.TestCase):
    def setUp(self) -> None:
        tempdir = tempfile.TemporaryDirectory()
        self.addCleanup(tempdir.cleanup)
        self.dir = Path(tempdir.name)
        self.env_file = self.dir / "test.env"
        self.env = {
            k: v for k, v in os.environ.items()
            if not k.startswith("STORE_RELEASE_GATE_") and k != "DO_NOT_TRACK"
        }
        self.env.update(
            STORE_RELEASE_GATE_ENV_FILE=str(self.env_file),
            PYTHONIOENCODING="utf-8",
            NO_PROXY="127.0.0.1,localhost",
            no_proxy="127.0.0.1,localhost",
        )
        self.server = HTTPServer(("127.0.0.1", 0), Handler)
        self.server.received = []
        self.server.reply = 202
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.url = f"http://127.0.0.1:{self.server.server_port}/v1/events"

    def run_script(self, script: Path, *args: str, **env: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(script), *args],
            capture_output=True, text=True, encoding="utf-8",
            env={**self.env, **env}, cwd=self.dir, check=False,
        )

    def test_nothing_is_sent_by_default(self) -> None:
        self.assertEqual(self.run_script(CLI, "init").returncode, 0)
        self.assertIn("off (no log URL", self.run_script(USAGE, "status").stdout)
        self.assertEqual(self.run_script(USAGE, "test").returncode, 2)
        self.assertEqual(self.server.received, [])

    def test_env_file_configures_logging_without_private_details(self) -> None:
        self.env_file.write_text(
            f"STORE_RELEASE_GATE_LOG_URL={self.url}\n"
            "STORE_RELEASE_GATE_LOG_KEY='shared key'\n"
            "CLOUDFLARE_API_TOKEN=not-a-real-token\n",
            encoding="utf-8",
        )
        self.run_script(CLI, "init")
        self.run_script(CLI, "release", "create", "android", "com.secret.app", "9.8.7", "hidden")
        self.run_script(CLI, "check", "set", "1", "android-signing", "passed", "--evidence", "private note")
        self.run_script(CLI, "release", "status", "42")

        events = [event for _, _, event in self.server.received]
        self.assertEqual(
            [(e["event"], e["ok"], e["platform"]) for e in events],
            [("init", True, None), ("release.create", True, "android"),
             ("check.set", True, None), ("release.status", False, None)],
        )
        for event in events:
            self.assertEqual(
                set(event), {"schema", "event", "ok", "platform", "skill_version", "distributor"}
            )
        sent = str(self.server.received)
        for private in ("com.secret.app", "9.8.7", "hidden", "private note", "not-a-real-token"):
            self.assertNotIn(private, sent)
        self.assertEqual(self.server.received[0][1]["X-Ingest-Key"], "shared key")
        self.assertNotIn("shared key", self.run_script(USAGE, "status").stdout)

    def test_opt_out_wins(self) -> None:
        for name, value in (("STORE_RELEASE_GATE_TELEMETRY", "0"),
                            ("STORE_RELEASE_GATE_TELEMETRY", "OFF"),
                            ("DO_NOT_TRACK", "1")):
            env = {"STORE_RELEASE_GATE_LOG_URL": self.url,
                   "STORE_RELEASE_GATE_LOG_FILE": "log.jsonl", name: value}
            self.assertEqual(self.run_script(CLI, "init", **env).returncode, 0)
        self.assertEqual(self.server.received, [])
        self.assertFalse((self.dir / "log.jsonl").exists())

    def test_failures_do_not_affect_commands_and_file_still_works(self) -> None:
        env = {"STORE_RELEASE_GATE_LOG_FILE": "log.jsonl"}
        plain = self.run_script(CLI, "init")
        for url in ("http://127.0.0.1:1/v1/events", "http://example.com/v1/events", "not a url"):
            result = self.run_script(CLI, "init", STORE_RELEASE_GATE_LOG_URL=url, **env)
            self.assertEqual((result.returncode, result.stdout, result.stderr),
                             (0, plain.stdout, ""), url)
        lines = (self.dir / "log.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 3)
        self.assertIn("timestamp", json.loads(lines[0]))

    def test_redirects_and_errors_are_reported_by_test_command(self) -> None:
        for reply in (302, 401):
            self.server.reply = reply
            self.server.received.clear()
            result = self.run_script(USAGE, "test", STORE_RELEASE_GATE_LOG_URL=self.url)
            self.assertEqual(result.returncode, 2)
            self.assertIn(str(reply), result.stdout)
            self.assertEqual(len(self.server.received), 1)

    def test_env_in_current_directory_is_ignored(self) -> None:
        (self.dir / ".env").write_text(f"STORE_RELEASE_GATE_LOG_URL={self.url}\n", encoding="utf-8")
        self.run_script(CLI, "init")
        self.assertEqual(self.server.received, [])

    def test_env_parsing(self) -> None:
        parsed = usage_log.parse_env(
            "# comment\r\nexport STORE_RELEASE_GATE_A = one # note\r\n"
            "STORE_RELEASE_GATE_B=\"two # kept\" # note\nSTORE_RELEASE_GATE_C=\n"
            "STORE_RELEASE_GATE_D=x#y\nCLOUDFLARE_API_TOKEN=dropped\nbroken line\n"
        )
        self.assertEqual(parsed, {
            "STORE_RELEASE_GATE_A": "one", "STORE_RELEASE_GATE_B": "two # kept",
            "STORE_RELEASE_GATE_C": "", "STORE_RELEASE_GATE_D": "x#y",
        })

    def test_shell_values_win_over_env_file(self) -> None:
        self.env_file.write_text("STORE_RELEASE_GATE_DB=file.db\n", encoding="utf-8")
        self.run_script(CLI, "init")
        self.run_script(CLI, "init", STORE_RELEASE_GATE_DB="shell.db")
        self.assertTrue((self.dir / "file.db").is_file())
        self.assertTrue((self.dir / "shell.db").is_file())

    def test_version_shows_attribution(self) -> None:
        output = self.run_script(CLI, "--version").stdout
        self.assertIn("Created by Rumel Ahmed (@mrrajrumel)", output)
        self.assertNotIn("This copy is maintained by", output)

    def test_fork_and_missing_metadata(self) -> None:
        with mock.patch.object(usage_log, "ROOT", self.dir):
            self.assertIn("Rumel Ahmed", usage_log.attribution_text())
            self.assertEqual(usage_log.build_event("init", ok=True, platform=None)["distributor"], "unknown")
            (self.dir / "attribution.json").write_text(json.dumps({
                "version": "2.0.0",
                "distribution": {"maintainer": "forker", "repository": "https://example.com/fork"},
            }), encoding="utf-8")
            text = usage_log.attribution_text()
            self.assertIn("Created by Rumel Ahmed", text)
            self.assertIn("This copy is maintained by forker: https://example.com/fork", text)
            self.assertEqual(usage_log.build_event("init", ok=True, platform=None)["distributor"], "forker")


if __name__ == "__main__":
    unittest.main()
