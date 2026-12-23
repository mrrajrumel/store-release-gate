"""Unit tests for Store Release Gate CLI and SQLite schema."""

from __future__ import annotations

import contextlib
import io
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "query_checklist.py"
sys.path.insert(0, str(ROOT / "scripts"))

import query_checklist as qc  # noqa: E402


class TrackingConnection(sqlite3.Connection):
    """sqlite3.Connection subclass that records whether close() was called."""

    def __init__(self, *args: object, **kwargs: object) -> None:
        super().__init__(*args, **kwargs)
        self.closed = False

    def close(self) -> None:
        self.closed = True
        super().close()


class QueryChecklistTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tempdir.name) / "release-gate.sqlite3"
        # Keep the developer's own .env and logging settings out of the tests.
        clean = {k: v for k, v in os.environ.items() if not k.startswith("STORE_RELEASE_GATE_")}
        clean["STORE_RELEASE_GATE_ENV_FILE"] = str(Path(self.tempdir.name) / "none.env")
        patcher = mock.patch.dict(os.environ, clean, clear=True)
        patcher.start()
        self.addCleanup(patcher.stop)

    def tearDown(self) -> None:
        self.tempdir.cleanup()

    def run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--db", str(self.db_path), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            check=False,
        )

    def run_raw(self, *args: str, **env: str) -> subprocess.CompletedProcess[str]:
        """Run without --db, from the temporary directory."""
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            env={**os.environ, "PYTHONIOENCODING": "utf-8", **env},
            cwd=self.tempdir.name,
            check=False,
        )

    def create_android_release(self) -> None:
        self.assertEqual(self.run_cli("init").returncode, 0)
        created = self.run_cli("release", "create", "android", "com.example.app", "1.0.0", "production")
        self.assertEqual(created.returncode, 0, created.stderr)

    def test_init_seeds_30_checks_and_is_idempotent(self) -> None:
        first = self.run_cli("init")
        self.assertEqual(first.returncode, 0, first.stderr)

        second = self.run_cli("init")
        self.assertEqual(second.returncode, 0, second.stderr)

        with contextlib.closing(sqlite3.connect(self.db_path)) as conn:
            counts = dict(
                conn.execute(
                    "SELECT platform, COUNT(*) FROM checklist_items GROUP BY platform"
                ).fetchall()
            )
            self.assertEqual(counts, {"android": 15, "apple": 15})

    def test_legacy_database_checked_read_only_without_reinit(self) -> None:
        self.assertEqual(self.run_cli("init").returncode, 0)
        self.assertEqual(
            self.run_cli("release", "create", "android", "com.example.app", "1.0.0", "production").returncode,
            0,
        )

        # Simulate an older database view where not_applicable blockers still counted as remaining.
        with contextlib.closing(sqlite3.connect(self.db_path)) as conn:
            conn.executescript(
                """
                DROP VIEW IF EXISTS release_gate_summary;
                CREATE VIEW release_gate_summary AS
                SELECT
                    r.id AS release_id,
                    r.platform,
                    r.app_id,
                    r.version,
                    r.channel,
                    r.created_at,
                    COUNT(cr.checklist_item_id) AS total_checks,
                    SUM(CASE WHEN ci.severity = 'blocker' AND cr.status != 'passed'
                        THEN 1 ELSE 0 END) AS blockers_remaining,
                    SUM(CASE WHEN ci.severity = 'advisory' AND cr.status NOT IN ('passed', 'not_applicable')
                        THEN 1 ELSE 0 END) AS advisories_open
                FROM releases AS r
                JOIN check_results AS cr ON cr.release_id = r.id
                JOIN checklist_items AS ci ON ci.id = cr.checklist_item_id
                GROUP BY r.id;
                """
            )
            blocker_keys = [
                row[0]
                for row in conn.execute(
                    "SELECT check_key FROM checklist_items WHERE platform = 'android' AND severity = 'blocker'"
                ).fetchall()
            ]

        for key in blocker_keys[:-1]:
            result = self.run_cli("check", "set", "1", key, "passed", "--evidence", "Verified in CI")
            self.assertEqual(result.returncode, 0, result.stderr)
        na_result = self.run_cli(
            "check", "set", "1", blocker_keys[-1], "not_applicable", "--evidence", "Feature not present"
        )
        self.assertEqual(na_result.returncode, 0, na_result.stderr)

        db_bytes_before = self.db_path.read_bytes()

        # Without re-running init, list and release status must succeed and stay read-only.
        listed = self.run_cli("list", "android", "--category", "Build")
        self.assertEqual(listed.returncode, 0, listed.stderr)
        before_init = self.run_cli("release", "status", "1")
        self.assertEqual(before_init.returncode, 0, before_init.stderr)
        self.assertIn("READY:", before_init.stdout)
        self.assertIn("0 blocking unresolved", before_init.stdout)
        self.assertNotIn("Blocking checks to resolve:", before_init.stdout)
        self.assertEqual(self.db_path.read_bytes(), db_bytes_before)

        # Stored view itself is still the legacy one until init is explicitly run.
        with contextlib.closing(sqlite3.connect(self.db_path)) as conn:
            legacy_remaining = conn.execute(
                "SELECT blockers_remaining FROM release_gate_summary WHERE release_id = 1"
            ).fetchone()[0]
        self.assertEqual(legacy_remaining, 1)

        # Re-running init also refreshes the stored view for direct SQL readers.
        reinit = self.run_cli("init")
        self.assertEqual(reinit.returncode, 0, reinit.stderr)
        with contextlib.closing(sqlite3.connect(self.db_path)) as conn:
            updated_remaining = conn.execute(
                "SELECT blockers_remaining FROM release_gate_summary WHERE release_id = 1"
            ).fetchone()[0]
        self.assertEqual(updated_remaining, 0)

    def test_release_status_works_when_view_is_missing(self) -> None:
        self.assertEqual(self.run_cli("init").returncode, 0)
        self.assertEqual(
            self.run_cli("release", "create", "apple", "com.example.ios", "1.0.0", "app-store").returncode,
            0,
        )
        with contextlib.closing(sqlite3.connect(self.db_path)) as conn:
            conn.execute("DROP VIEW release_gate_summary")
            conn.commit()
        db_bytes_before = self.db_path.read_bytes()

        status = self.run_cli("release", "status", "1")
        self.assertEqual(status.returncode, 0, status.stderr)
        self.assertIn("BLOCKED:", status.stdout)
        self.assertIn("13 blocking unresolved", status.stdout)
        self.assertEqual(self.db_path.read_bytes(), db_bytes_before)

    def test_not_applicable_blockers_not_listed_as_unresolved(self) -> None:
        self.assertEqual(self.run_cli("init").returncode, 0)
        self.assertEqual(
            self.run_cli("release", "create", "apple", "com.example.ios", "2.0.0", "app-store").returncode,
            0,
        )

        result = self.run_cli(
            "check",
            "set",
            "1",
            "apple-account-deletion",
            "not_applicable",
            "--evidence",
            "App has no user accounts",
        )
        self.assertEqual(result.returncode, 0, result.stderr)

        status = self.run_cli("release", "status", "1")
        self.assertEqual(status.returncode, 0, status.stderr)
        self.assertIn("BLOCKED:", status.stdout)
        self.assertIn("12 blocking unresolved", status.stdout)
        self.assertIn("Blocking checks to resolve:", status.stdout)
        self.assertNotIn("apple-account-deletion", status.stdout)

    def test_blank_release_fields_rejected_and_values_trimmed(self) -> None:
        self.assertEqual(self.run_cli("init").returncode, 0)

        for args in (
            ("release", "create", "android", "", "1.0.0", "production"),
            ("release", "create", "android", "   ", "1.0.0", "production"),
            ("release", "create", "android", "com.example.app", "  ", "production"),
            ("release", "create", "android", "com.example.app", "1.0.0", "\t\n"),
        ):
            result = self.run_cli(*args)
            self.assertEqual(result.returncode, 2, f"Expected failure for {args}")
            self.assertIn("must be non-empty", result.stderr)

        ok = self.run_cli("release", "create", "android", " com.example.app ", " 1.2.3 ", " production ")
        self.assertEqual(ok.returncode, 0, ok.stderr)
        with contextlib.closing(sqlite3.connect(self.db_path)) as conn:
            row = conn.execute(
                "SELECT app_id, version, channel FROM releases WHERE id = 1"
            ).fetchone()
            self.assertEqual(row, ("com.example.app", "1.2.3", "production"))

    def test_check_set_requires_evidence_except_pending(self) -> None:
        self.assertEqual(self.run_cli("init").returncode, 0)
        self.assertEqual(
            self.run_cli("release", "create", "android", "com.example.app", "1.0.0", "production").returncode,
            0,
        )

        for status in ("passed", "blocked", "not_applicable"):
            missing = self.run_cli("check", "set", "1", "android-signing", status)
            self.assertEqual(missing.returncode, 2)
            self.assertIn("--evidence", missing.stderr)

            blank = self.run_cli("check", "set", "1", "android-signing", status, "--evidence", "   ")
            self.assertEqual(blank.returncode, 2)
            self.assertIn("--evidence", blank.stderr)

        pending = self.run_cli("check", "set", "1", "android-signing", "pending")
        self.assertEqual(pending.returncode, 0, pending.stderr)

        wrong_platform = self.run_cli(
            "check", "set", "1", "apple-signing", "passed", "--evidence", "Wrong platform"
        )
        self.assertEqual(wrong_platform.returncode, 2)
        self.assertIn("does not belong to release", wrong_platform.stderr)

    def test_list_filters_by_platform_and_category(self) -> None:
        self.assertEqual(self.run_cli("init").returncode, 0)

        android = self.run_cli("list", "android", "--category", "Build")
        self.assertEqual(android.returncode, 0, android.stderr)
        self.assertIn("android-signing", android.stdout)
        self.assertIn("android-artifact", android.stdout)
        self.assertIn("android-target-api", android.stdout)
        self.assertNotIn("android-privacy-policy", android.stdout)
        self.assertNotIn("apple-signing", android.stdout)

    def test_missing_db_and_missing_release_return_exit_2(self) -> None:
        missing_db = self.run_cli("list", "android")
        self.assertEqual(missing_db.returncode, 2)
        self.assertIn("Database not found", missing_db.stderr)

        self.assertEqual(self.run_cli("init").returncode, 0)
        missing_release = self.run_cli("release", "status", "999")
        self.assertEqual(missing_release.returncode, 2)
        self.assertIn("Release 999 was not found", missing_release.stderr)

    def test_missing_result_counts_as_pending_and_can_be_recorded(self) -> None:
        self.create_android_release()
        with contextlib.closing(sqlite3.connect(self.db_path)) as conn:
            conn.execute("UPDATE check_results SET status = 'passed', evidence = 'ok'")
            conn.execute(
                "DELETE FROM check_results WHERE checklist_item_id = "
                "(SELECT id FROM checklist_items WHERE check_key = 'android-signing')"
            )
            conn.commit()

        status = self.run_cli("release", "status", "1")
        self.assertIn("BLOCKED:", status.stdout)
        self.assertIn("15 total; 1 blocking unresolved", status.stdout)
        self.assertIn("android-signing [pending]", status.stdout)
        with contextlib.closing(sqlite3.connect(self.db_path)) as conn:
            view = conn.execute(
                "SELECT total_checks, blockers_remaining FROM release_gate_summary"
            ).fetchone()
        self.assertEqual(view, (15, 1))

        recorded = self.run_cli("check", "set", "1", "android-signing", "passed", "--evidence", "Key verified")
        self.assertEqual(recorded.returncode, 0, recorded.stderr)
        self.assertIn("READY:", self.run_cli("release", "status", "1").stdout)

    def test_init_refreshes_checks_and_keeps_evidence(self) -> None:
        self.create_android_release()
        self.run_cli("check", "set", "1", "android-signing", "passed", "--evidence", "Key verified")
        with contextlib.closing(sqlite3.connect(self.db_path)) as conn:
            conn.execute("UPDATE checklist_items SET source_url = 'https://old.example'")
            conn.commit()

        self.assertEqual(self.run_cli("init").returncode, 0)
        with contextlib.closing(sqlite3.connect(self.db_path)) as conn:
            stale = conn.execute(
                "SELECT COUNT(*) FROM checklist_items WHERE source_url = 'https://old.example'"
            ).fetchone()[0]
            total = conn.execute("SELECT COUNT(*) FROM checklist_items").fetchone()[0]
        self.assertEqual((stale, total), (0, 30))
        results = self.run_cli("check", "list", "1")
        self.assertIn("android-signing: passed", results.stdout)
        self.assertIn("Key verified", results.stdout)

    def test_release_list_and_check_list_are_read_only(self) -> None:
        self.assertEqual(self.run_cli("init").returncode, 0)
        self.assertIn("No releases recorded", self.run_cli("release", "list").stdout)
        self.create_android_release()
        before = self.db_path.read_bytes()
        self.assertIn("1: android com.example.app 1.0.0 (production)", self.run_cli("release", "list").stdout)
        self.assertEqual(self.run_cli("check", "list", "1").stdout.count(": pending"), 15)
        self.assertEqual(self.run_cli("check", "list", "9").returncode, 2)
        self.assertEqual(self.db_path.read_bytes(), before)

    def test_category_ignores_case_and_unknown_category_lists_options(self) -> None:
        self.assertEqual(self.run_cli("init").returncode, 0)
        self.assertIn("android-signing", self.run_cli("list", "android", "--category", "build").stdout)
        unknown = self.run_cli("list", "android", "--category", "nope").stdout
        self.assertIn("Available categories: Build, Listing", unknown)

    def test_database_path_edge_cases(self) -> None:
        for path in ("", "  ", ":memory:"):
            result = self.run_raw("--db", path, "init")
            self.assertEqual(result.returncode, 2, path)
            self.assertIn("error:", result.stderr)

        nested = self.run_raw("--db", "new/folder/gate.db", "init")
        self.assertEqual(nested.returncode, 0, nested.stderr)

        # An empty variable means "use the default", not a temporary database.
        empty = self.run_raw("init", STORE_RELEASE_GATE_DB="")
        self.assertEqual(empty.returncode, 0, empty.stderr)
        self.assertTrue(self.db_path.is_file())

        percent = self.run_raw("--help", STORE_RELEASE_GATE_DB="a%zb.db")
        self.assertEqual(percent.returncode, 0, percent.stderr)
        self.assertIn("a%zb.db", percent.stdout)

        home = self.run_raw("--db", "~/gate.db", "init", HOME=self.tempdir.name, USERPROFILE=self.tempdir.name)
        self.assertEqual(home.returncode, 0, home.stderr)
        self.assertTrue((Path(self.tempdir.name) / "gate.db").is_file())

    def test_uninitialized_database_and_huge_id_give_clear_errors(self) -> None:
        self.db_path.touch()
        empty = self.run_cli("list", "android")
        self.assertEqual(empty.returncode, 2)
        self.assertIn("Run `init` first", empty.stderr)
        self.assertEqual(self.run_cli("init").returncode, 0)
        huge = self.run_cli("release", "status", "9" * 30)
        self.assertEqual(huge.returncode, 2)
        self.assertNotIn("Traceback", huge.stderr)

    def test_output_survives_a_limited_console_encoding(self) -> None:
        self.create_android_release()
        result = self.run_raw("--db", str(self.db_path), "release", "status", "1", PYTHONIOENCODING="ascii")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("BLOCKED: release 1", result.stdout)

    def test_sqlite_connections_are_closed(self) -> None:
        created: list[TrackingConnection] = []
        real_connect = sqlite3.connect

        def tracking_connect(path: str, *args: object, **kwargs: object) -> TrackingConnection:
            kwargs["factory"] = TrackingConnection
            conn = real_connect(path, *args, **kwargs)
            assert isinstance(conn, TrackingConnection)
            created.append(conn)
            return conn

        with mock.patch("query_checklist.sqlite3.connect", side_effect=tracking_connect):
            with contextlib.redirect_stdout(io.StringIO()):
                qc.initialize_database(str(self.db_path))
            with mock.patch.object(
                sys, "argv", ["query_checklist.py", "--db", str(self.db_path), "list", "android"]
            ):
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(qc.main(), 0)

        self.assertEqual(len(created), 2)
        self.assertTrue(all(conn.closed for conn in created))


if __name__ == "__main__":
    unittest.main()
