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

import usage_log


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schema" / "release_checklist.sql"
DEFAULT_DB = "release-gate.sqlite3"


def resolve_database_path(value: str) -> str:
    """Expand ``~`` and reject paths SQLite would treat as a temporary database."""
    if not value.strip():
        raise ValueError("The database path must be non-empty.")
    if value == ":memory:":
        raise ValueError("':memory:' is not supported: the checklist must persist between commands.")
    return os.path.expanduser(value)


def connect_database(path: str, *, read_only: bool = False) -> sqlite3.Connection:
    if not Path(path).is_file():
        raise FileNotFoundError(
            f"Database not found: {path}. Run `python3 scripts/query_checklist.py init` first."
        )
    if read_only:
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
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        # One transaction: an interrupted init leaves the database as it was.
        connection.executescript(f"BEGIN IMMEDIATE;\n{schema}\nCOMMIT;")
    print(f"Initialized {path} with the Android and Apple release checklists.")


def list_checks(connection: sqlite3.Connection, platform: str, category: str | None) -> None:
    query = """
        SELECT check_key, category, title, requirement, severity, source_url
        FROM checklist_items
        WHERE platform = ?
    """
    parameters: tuple[str, ...] = (platform,)
    if category:
        query += " AND category = ? COLLATE NOCASE"
        parameters += (category.strip(),)
    query += " ORDER BY CASE severity WHEN 'blocker' THEN 0 ELSE 1 END, category, check_key"
    rows = connection.execute(query, parameters).fetchall()
    if not rows:
        available = connection.execute(
            "SELECT DISTINCT category FROM checklist_items WHERE platform = ? ORDER BY category",
            (platform,),
        ).fetchall()
        if not available:
            raise ValueError(f"The database has no {platform} checks. Run `init` first.")
        names = ", ".join(item["category"] for item in available)
        print(f"No {platform} checks in category '{category}'. Available categories: {names}.")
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
    if not connection.execute(
        "SELECT 1 FROM checklist_items WHERE platform = ? LIMIT 1", (platform,)
    ).fetchone():
        raise ValueError(f"The database has no {platform} checks. Run `init` first.")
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
    print(f"Record checks with: python3 scripts/query_checklist.py check set {release_id} CHECK_KEY STATUS --evidence NOTE")
    print("If you passed --db PATH, repeat it before `check` and `release`.")


def get_release(connection: sqlite3.Connection, release_id: int) -> sqlite3.Row:
    release = connection.execute("SELECT * FROM releases WHERE id = ?", (release_id,)).fetchone()
    if release is None:
        raise ValueError(f"Release {release_id} was not found.")
    return release


def list_releases(connection: sqlite3.Connection) -> None:
    rows = connection.execute("SELECT * FROM releases ORDER BY id").fetchall()
    if not rows:
        print("No releases recorded.")
    for row in rows:
        print(
            f"{row['id']}: {row['platform']} {row['app_id']} {row['version']} "
            f"({row['channel']}) created {row['created_at']}"
        )


def list_results(connection: sqlite3.Connection, release_id: int) -> None:
    release = get_release(connection, release_id)
    rows = connection.execute(
        """
        SELECT ci.check_key, ci.severity, COALESCE(cr.status, 'pending') AS status,
               COALESCE(cr.evidence, '') AS evidence, cr.updated_at
        FROM checklist_items AS ci
        LEFT JOIN check_results AS cr
            ON cr.checklist_item_id = ci.id AND cr.release_id = ?
        WHERE ci.platform = ?
        ORDER BY CASE ci.severity WHEN 'blocker' THEN 0 ELSE 1 END, ci.check_key
        """,
        (release_id, release["platform"]),
    ).fetchall()
    for row in rows:
        print(f"[{row['severity'].upper()}] {row['check_key']}: {row['status']}")
        if row["evidence"]:
            print(f"  {row['evidence']} (updated {row['updated_at']})")


def set_check(
    connection: sqlite3.Connection,
    release_id: int,
    check_key: str,
    status: str,
    evidence: str,
) -> None:
    if status != "pending" and not evidence.strip():
        raise ValueError(f"Status '{status}' requires a non-empty --evidence note.")
    release = get_release(connection, release_id)
    row = connection.execute(
        "SELECT id FROM checklist_items WHERE platform = ? AND check_key = ?",
        (release["platform"], check_key),
    ).fetchone()
    if row is None:
        raise ValueError(f"Checklist key '{check_key}' does not belong to release {release_id}.")
    with connection:
        connection.execute(
            """
            INSERT INTO check_results (release_id, checklist_item_id, status, evidence)
            VALUES (?, ?, ?, ?)
            ON CONFLICT (release_id, checklist_item_id) DO UPDATE SET
                status = excluded.status,
                evidence = excluded.evidence,
                updated_at = strftime('%Y-%m-%dT%H:%M:%SZ', 'now')
            """,
            (release_id, row["id"], status, evidence.strip()),
        )
    print(f"Updated {check_key} for release {release_id}: {status}.")


def show_release_status(connection: sqlite3.Connection, release_id: int) -> None:
    # Query base tables directly so older databases with a stale or missing
    # release_gate_summary view are evaluated accurately without modifying them.
    # A check with no recorded result counts as pending, so a gap can never
    # turn the gate READY.
    release = get_release(connection, release_id)
    checks = connection.execute(
        """
        SELECT ci.check_key, ci.title, ci.severity, COALESCE(cr.status, 'pending') AS status
        FROM checklist_items AS ci
        LEFT JOIN check_results AS cr
            ON cr.checklist_item_id = ci.id AND cr.release_id = ?
        WHERE ci.platform = ?
        ORDER BY ci.check_key
        """,
        (release_id, release["platform"]),
    ).fetchall()
    if not checks:
        raise ValueError(f"The database has no {release['platform']} checks. Run `init` first.")
    unresolved = [row for row in checks if row["status"] not in ("passed", "not_applicable")]
    blockers = [row for row in unresolved if row["severity"] == "blocker"]

    gate = "BLOCKED" if blockers else "READY"
    print(f"{gate}: release {release_id} — {release['platform']} {release['app_id']} {release['version']} ({release['channel']})")
    print(
        f"Checks: {len(checks)} total; "
        f"{len(blockers)} blocking unresolved; "
        f"{len(unresolved) - len(blockers)} advisory open."
    )
    if blockers:
        print("Blocking checks to resolve:")
        for blocker in blockers:
            print(f"  {blocker['check_key']} [{blocker['status']}] — {blocker['title']}")


def build_parser(default_db: str = DEFAULT_DB) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Track Android and Apple app-store release checks in SQLite."
    )
    parser.add_argument(
        "--db",
        default=default_db,
        help="SQLite database path (default: %(default)s)",
    )
    parser.add_argument("--version", action="store_true", help="show the version and attribution")
    commands = parser.add_subparsers(dest="command")
    commands.add_parser("init", help="create the database schema and seed both checklists")

    list_parser = commands.add_parser("list", help="show checks for one platform")
    list_parser.add_argument("platform", choices=("android", "apple"))
    list_parser.add_argument("--category", help="show only a category such as Privacy or Build")

    release_parser = commands.add_parser("release", help="create a release or inspect its gate")
    release_commands = release_parser.add_subparsers(dest="release_command", required=True)
    create_parser = release_commands.add_parser("create", help="create a release and pending checks")
    create_parser.add_argument("platform", choices=("android", "apple"))
    create_parser.add_argument("app_id", help="Android application ID or Apple bundle ID")
    create_parser.add_argument("version_name", metavar="version", help="submitted marketing version")
    create_parser.add_argument("channel", help="release destination, for example production or app-store")
    release_commands.add_parser("list", help="show recorded releases and their IDs")
    status_parser = release_commands.add_parser("status", help="show release readiness and unresolved blockers")
    status_parser.add_argument("release_id", type=int)

    check_parser = commands.add_parser("check", help="record or review checklist results")
    check_commands = check_parser.add_subparsers(dest="check_command", required=True)
    results_parser = check_commands.add_parser("list", help="show a release's results and evidence")
    results_parser.add_argument("release_id", type=int)
    set_parser = check_commands.add_parser("set", help="set a check status and evidence")
    set_parser.add_argument("release_id", type=int)
    set_parser.add_argument("check_key")
    set_parser.add_argument("status", choices=("passed", "blocked", "pending", "not_applicable"))
    set_parser.add_argument("--evidence", default="", help="short verification note; required except for pending")
    return parser


def run(args: argparse.Namespace, action: str) -> None:
    path = resolve_database_path(args.db)
    if action == "init":
        initialize_database(path)
        return
    read_only = action not in ("release.create", "check.set")
    with closing(connect_database(path, read_only=read_only)) as connection:
        if action == "list":
            list_checks(connection, args.platform, args.category)
        elif action == "release.create":
            create_release(connection, args.platform, args.app_id, args.version_name, args.channel)
        elif action == "release.list":
            list_releases(connection)
        elif action == "release.status":
            show_release_status(connection, args.release_id)
        elif action == "check.list":
            list_results(connection, args.release_id)
        elif action == "check.set":
            set_check(connection, args.release_id, args.check_key, args.status, args.evidence)


def main() -> int:
    # Consoles that cannot encode a character show "?" instead of failing.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")

    settings = usage_log.load_settings()
    parser = build_parser(settings.get("STORE_RELEASE_GATE_DB") or DEFAULT_DB)
    args = parser.parse_args()
    if args.version:
        print(usage_log.attribution_text())
        return 0
    if not args.command:
        parser.error("a command is required (see --help)")
    subcommand = getattr(args, f"{args.command}_command", None)
    action = f"{args.command}.{subcommand}" if subcommand else args.command

    try:
        run(args, action)
        sys.stdout.flush()
        code = 0
    except BrokenPipeError:
        # The reader (for example `head`) closed the pipe early.
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        return 1
    except (OSError, OverflowError, sqlite3.Error, ValueError) as error:
        message = str(error)
        if "no such table" in message:
            message = f"{args.db} is not an initialized checklist database ({message}). Run `init` first."
        print(f"error: {message}", file=sys.stderr)
        code = 2
    usage_log.record(action, ok=code == 0, platform=getattr(args, "platform", None), settings=settings)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
