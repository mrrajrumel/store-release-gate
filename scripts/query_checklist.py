#!/usr/bin/env python3
"""Initialize and query the Store Release Gate SQLite checklist.

Author: Rumel Ahmed (@mrrajrumel)
Repository: https://github.com/mrrajrumel/store-release-gate
License: MIT
"""

from __future__ import annotations

import argparse
from contextlib import closing
import os
import sqlite3
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schema" / "release_checklist.sql"
DEFAULT_DB = os.environ.get("STORE_RELEASE_GATE_DB", "release-gate.sqlite3")


def connect_database(path: str, *, read_only: bool = False) -> sqlite3.Connection:
    if path != ":memory:" and not Path(path).is_file():
        raise FileNotFoundError(
            f"Database not found: {path}. Run `python scripts/query_checklist.py init` first."
        )
    if read_only and path != ":memory:":
        connection = sqlite3.connect(f"{Path(path).resolve().as_uri()}?mode=ro", uri=True)
    else:
        connection = sqlite3.connect(path)
    try:
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
    except sqlite3.Error:
        connection.close()
        raise
    return connection


def initialize_database(path: str) -> None:
    if not SCHEMA_PATH.is_file():
        raise FileNotFoundError(f"Schema file not found: {SCHEMA_PATH}")
    with closing(sqlite3.connect(path)) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    print(f"Initialized {path} with the Android and Apple release checklists.")


def list_checks(connection: sqlite3.Connection, platform: str, category: str | None) -> None:
    query = """
        SELECT check_key, category, title, requirement, severity, source_url
        FROM checklist_items
        WHERE platform = ?
    """
    parameters: tuple[str, ...] = (platform,)
    if category:
        query += " AND category = ?"
        parameters += (category,)
    query += " ORDER BY CASE severity WHEN 'blocker' THEN 0 ELSE 1 END, category, check_key"
    rows = connection.execute(query, parameters).fetchall()
    if not rows:
        print(f"No checklist items found for {platform}.")
        return
    for row in rows:
        print(f"[{row['severity'].upper()}] {row['check_key']} — {row['title']} ({row['category']})")
        print(f"  {row['requirement']}")
        print(f"  Source: {row['source_url']}")


def create_release(
    connection: sqlite3.Connection,
    platform: str,
    app_id: str,
    version: str,
    channel: str,
) -> None:
    app_id = app_id.strip()
    version = version.strip()
    channel = channel.strip()
    for field, value in (("app_id", app_id), ("version", version), ("channel", channel)):
        if not value:
            raise ValueError(f"{field} must be non-empty.")
    with connection:
        cursor = connection.execute(
            "INSERT INTO releases (platform, app_id, version, channel) VALUES (?, ?, ?, ?)",
            (platform, app_id, version, channel),
        )
        release_id = cursor.lastrowid
        connection.execute(
            """
            INSERT INTO check_results (release_id, checklist_item_id)
            SELECT ?, id FROM checklist_items WHERE platform = ?
            """,
            (release_id, platform),
        )
    print(f"Created release {release_id}: {platform} {app_id} {version} ({channel}).")
    print(f"Record checks with: python scripts/query_checklist.py check set {release_id} CHECK_KEY STATUS --evidence NOTE")


def set_check(
    connection: sqlite3.Connection,
    release_id: int,
    check_key: str,
    status: str,
    evidence: str,
) -> None:
    if status != "pending" and not evidence.strip():
        raise ValueError(f"Status '{status}' requires a non-empty --evidence note.")
    row = connection.execute(
        """
        SELECT ci.id
        FROM checklist_items AS ci
        JOIN releases AS r ON r.platform = ci.platform
        WHERE r.id = ? AND ci.check_key = ?
        """,
        (release_id, check_key),
    ).fetchone()
    if row is None:
        raise ValueError(f"Checklist key '{check_key}' does not belong to release {release_id}.")
    with connection:
        connection.execute(
            """
            UPDATE check_results
            SET status = ?, evidence = ?,
                updated_at = strftime('%Y-%m-%dT%H:%M:%SZ', 'now')
            WHERE release_id = ? AND checklist_item_id = ?
            """,
            (status, evidence.strip(), release_id, row["id"]),
        )
    print(f"Updated {check_key} for release {release_id}: {status}.")


def show_release_status(connection: sqlite3.Connection, release_id: int) -> None:
    # Query base tables directly so older databases with a stale or missing
    # release_gate_summary view are evaluated accurately without modifying them.
    summary = connection.execute(
        """
        SELECT
            r.id AS release_id,
            r.platform,
            r.app_id,
            r.version,
            r.channel,
            r.created_at,
            COUNT(cr.checklist_item_id) AS total_checks,
            SUM(CASE WHEN ci.severity = 'blocker'
                AND cr.status NOT IN ('passed', 'not_applicable')
                THEN 1 ELSE 0 END) AS blockers_remaining,
            SUM(CASE WHEN ci.severity = 'advisory'
                AND cr.status NOT IN ('passed', 'not_applicable')
                THEN 1 ELSE 0 END) AS advisories_open
        FROM releases AS r
        JOIN check_results AS cr ON cr.release_id = r.id
        JOIN checklist_items AS ci ON ci.id = cr.checklist_item_id
        WHERE r.id = ?
        GROUP BY r.id
        """,
        (release_id,),
    ).fetchone()
    if summary is None:
        raise ValueError(f"Release {release_id} was not found.")

    blockers = connection.execute(
        """
        SELECT ci.check_key, ci.title, cr.status
        FROM check_results AS cr
        JOIN checklist_items AS ci ON ci.id = cr.checklist_item_id
        WHERE cr.release_id = ? AND ci.severity = 'blocker'
            AND cr.status NOT IN ('passed', 'not_applicable')
        ORDER BY ci.check_key
        """,
        (release_id,),
    ).fetchall()

    gate = "READY" if summary["blockers_remaining"] == 0 else "BLOCKED"
    print(f"{gate}: release {release_id} — {summary['platform']} {summary['app_id']} {summary['version']} ({summary['channel']})")
    print(
        f"Checks: {summary['total_checks']} total; "
        f"{summary['blockers_remaining']} blocking unresolved; "
        f"{summary['advisories_open']} advisory open."
    )
    if blockers:
        print("Blocking checks to resolve:")
        for blocker in blockers:
            print(f"  {blocker['check_key']} [{blocker['status']}] — {blocker['title']}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Track Android and Apple app-store release checks in SQLite."
    )
    parser.add_argument(
        "--db",
        default=DEFAULT_DB,
        help=f"SQLite database path (default: {DEFAULT_DB})",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init", help="create the database schema and seed both checklists")

    list_parser = commands.add_parser("list", help="show checks for one platform")
    list_parser.add_argument("platform", choices=("android", "apple"))
    list_parser.add_argument("--category", help="show only a category such as Privacy or Build")

    release_parser = commands.add_parser("release", help="create a release or inspect its gate")
    release_commands = release_parser.add_subparsers(dest="release_command", required=True)
    create_parser = release_commands.add_parser("create", help="create a release and pending checks")
    create_parser.add_argument("platform", choices=("android", "apple"))
    create_parser.add_argument("app_id", help="Android application ID or Apple bundle ID")
    create_parser.add_argument("version", help="submitted marketing version")
    create_parser.add_argument("channel", help="release destination, for example production or app-store")
    status_parser = release_commands.add_parser("status", help="show release readiness and unresolved blockers")
    status_parser.add_argument("release_id", type=int)

    check_parser = commands.add_parser("check", help="record a checklist result")
    check_commands = check_parser.add_subparsers(dest="check_command", required=True)
    set_parser = check_commands.add_parser("set", help="set a check status and evidence")
    set_parser.add_argument("release_id", type=int)
    set_parser.add_argument("check_key")
    set_parser.add_argument("status", choices=("passed", "blocked", "pending", "not_applicable"))
    set_parser.add_argument("--evidence", default="", help="short verification note; required except for pending")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        if args.command == "init":
            initialize_database(args.db)
            return 0
        read_only = args.command == "list" or (
            args.command == "release" and args.release_command == "status"
        )
        with closing(connect_database(args.db, read_only=read_only)) as connection:
            if args.command == "list":
                list_checks(connection, args.platform, args.category)
            elif args.command == "release" and args.release_command == "create":
                create_release(connection, args.platform, args.app_id, args.version, args.channel)
            elif args.command == "release" and args.release_command == "status":
                show_release_status(connection, args.release_id)
            elif args.command == "check" and args.check_command == "set":
                set_check(connection, args.release_id, args.check_key, args.status, args.evidence)
        return 0
    except (FileNotFoundError, sqlite3.Error, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
