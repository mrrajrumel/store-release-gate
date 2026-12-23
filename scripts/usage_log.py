#!/usr/bin/env python3
"""Optional usage logging and attribution metadata for Store Release Gate.

Nothing is recorded unless the person running the CLI sets
STORE_RELEASE_GATE_LOG_URL or STORE_RELEASE_GATE_LOG_FILE. The event contains
no app IDs, versions, evidence, paths, or identifiers. See docs/USAGE_LOGGING.md.

Author: Rumel Ahmed (@mrrajrumel)
Repository: https://github.com/mrrajrumel/store-release-gate
License: MIT
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import http.client
import json
import os
from pathlib import Path
import re
import sys
import urllib.error
import urllib.parse
import urllib.request


ROOT = Path(__file__).resolve().parents[1]
PREFIX = "STORE_RELEASE_GATE_"
TIMEOUT_SECONDS = 2
FALSE_VALUES = ("0", "false", "no", "off")
UPSTREAM = {
    "author": "Rumel Ahmed",
    "handle": "mrrajrumel",
    "repository": "https://github.com/mrrajrumel/store-release-gate",
    "license": "MIT",
}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """Refuse redirects so the event and key only reach the configured host."""

    def redirect_request(self, *args: object, **kwargs: object) -> None:
        return None


def parse_env(text: str) -> dict[str, str]:
    """Parse KEY=VALUE lines, keeping only STORE_RELEASE_GATE_* names.

    Other names, such as CLOUDFLARE_API_TOKEN, are dropped here on purpose:
    this program never needs them.
    """
    values: dict[str, str] = {}
    for line in text.splitlines():
        match = re.match(r"\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)\s*$", line)
        if not match or not match[1].startswith(PREFIX):
            continue
        value = match[2]
        quoted = re.match(r"""(["'])(.*?)\1\s*(?:#.*)?$""", value)
        values[match[1]] = quoted[2] if quoted else re.sub(r"(^|\s+)#.*$", "", value)
    return values


def load_settings() -> dict[str, str]:
    """Merge the .env file with the process environment, which wins.

    Only the .env beside SKILL.md is read, never one from the current directory:
    a project under review must not be able to redirect logging.
    """
    path = Path(os.path.expanduser(os.environ.get(f"{PREFIX}ENV_FILE") or str(ROOT / ".env")))
    settings: dict[str, str] = {}
    if path.is_file():
        try:
            settings = parse_env(path.read_text(encoding="utf-8-sig"))
        except (OSError, UnicodeDecodeError) as error:
            print(f"warning: could not read {path}: {error}", file=sys.stderr)
    settings.update({key: value for key, value in os.environ.items() if key.startswith(PREFIX)})
    return settings


def load_attribution() -> dict[str, object]:
    try:
        data = json.loads((ROOT / "attribution.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    if not isinstance(data, dict):
        data = {}
    upstream = data.get("upstream")
    distribution = data.get("distribution")
    return {
        "version": str(data.get("version", "unknown")),
        "upstream": {**UPSTREAM, **(upstream if isinstance(upstream, dict) else {})},
        "distribution": distribution if isinstance(distribution, dict) else {},
    }


def attribution_text() -> str:
    data = load_attribution()
    upstream, distribution = data["upstream"], data["distribution"]
    lines = [
        f"store-release-gate {data['version']}",
        f"Created by {upstream['author']} (@{upstream['handle']}): {upstream['repository']}",
        f"License: {upstream['license']}",
    ]
    if distribution.get("repository") and distribution["repository"] != upstream["repository"]:
        lines.append(f"This copy is maintained by {distribution.get('maintainer')}: {distribution['repository']}")
    return "\n".join(lines)


def disabled_reason(settings: dict[str, str]) -> str | None:
    if os.environ.get("DO_NOT_TRACK", "").strip().lower() not in ("", *FALSE_VALUES):
        return "DO_NOT_TRACK is set"
    if settings.get(f"{PREFIX}TELEMETRY", "").strip().lower() in FALSE_VALUES:
        return f"{PREFIX}TELEMETRY is off"
    if not settings.get(f"{PREFIX}LOG_URL") and not settings.get(f"{PREFIX}LOG_FILE"):
        return "no log URL or log file is configured"
    return None


def build_event(event: str, *, ok: bool, platform: str | None) -> dict[str, object]:
    data = load_attribution()
    version = str(data["version"])
    distributor = str(data["distribution"].get("maintainer", ""))
    return {
        "schema": 1,
        "event": event,
        "ok": ok,
        "platform": platform,
        "skill_version": version if re.fullmatch(r"\d{1,4}\.\d{1,4}\.\d{1,4}", version) else "unknown",
        "distributor": distributor if re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", distributor) else "unknown",
    }


def send(url: str, payload: dict[str, object], key: str = "") -> None:
    parts = urllib.parse.urlsplit(url)
    local = parts.hostname in ("localhost", "127.0.0.1", "::1")
    if parts.scheme != "https" and not (parts.scheme == "http" and local):
        raise ValueError("the log URL must use https (http is allowed only for localhost)")
    headers = {
        "Content-Type": "application/json",
        "User-Agent": f"store-release-gate/{payload['skill_version']}",
    }
    if key:
        headers["X-Ingest-Key"] = key
    request = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST"
    )
    with urllib.request.build_opener(NoRedirect).open(request, timeout=TIMEOUT_SECONDS):
        pass


def deliver(payload: dict[str, object], settings: dict[str, str]) -> list[tuple[str, str]]:
    """Write to each configured destination and return (destination, error) pairs."""
    results = []
    log_file = settings.get(f"{PREFIX}LOG_FILE")
    if log_file:
        try:
            stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            with open(os.path.expanduser(log_file), "a", encoding="utf-8") as stream:
                stream.write(json.dumps({"timestamp": stamp, **payload}) + "\n")
            results.append(("file", ""))
        except (OSError, ValueError) as error:
            results.append(("file", str(error)))
    url = settings.get(f"{PREFIX}LOG_URL")
    if url:
        try:
            send(url, payload, settings.get(f"{PREFIX}LOG_KEY", ""))
            results.append(("endpoint", ""))
        except (OSError, ValueError, http.client.HTTPException) as error:
            results.append(("endpoint", str(error)))
    return results


def record(event: str, *, ok: bool, platform: str | None, settings: dict[str, str]) -> None:
    """Record one event. Failures never affect the command being logged."""
    if disabled_reason(settings) is None:
        deliver(build_event(event, ok=ok, platform=platform), settings)


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect or test optional usage logging.")
    parser.add_argument("command", choices=("status", "test"),
                        help="status: show settings and the event format; test: send one test event")
    args = parser.parse_args()
    settings = load_settings()
    reason = disabled_reason(settings)
    payload = build_event("test", ok=True, platform=None)
    if args.command == "status":
        print(f"Usage logging: {'off (' + reason + ')' if reason else 'on'}")
        print(f"Endpoint: {settings.get(PREFIX + 'LOG_URL') or 'not set'}")
        print(f"Log file: {settings.get(PREFIX + 'LOG_FILE') or 'not set'}")
        print(f"Ingest key: {'set' if settings.get(PREFIX + 'LOG_KEY') else 'not set'}")
        print(f"Event format: {json.dumps(payload)}")
        return 0
    if reason:
        print(f"error: nothing sent: {reason}", file=sys.stderr)
        return 2
    results = deliver(payload, settings)
    for destination, error in results:
        print(f"{destination}: {'failed: ' + error if error else 'ok'}")
    return 2 if any(error for _, error in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
