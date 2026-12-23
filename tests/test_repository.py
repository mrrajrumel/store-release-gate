"""Consistency checks for docs, manifests, and secret handling."""

from __future__ import annotations

import json
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
DOCS = [p for p in ROOT.rglob("*.md") if not {"node_modules", ".git"} & set(p.parts)]


def anchors(text: str) -> set[str]:
    found = set(re.findall(r'<a id="([^"]+)"', text))
    for heading in re.findall(r"^#{1,6} (.+)$", text, re.M):
        plain = re.sub(r"<[^>]+>|`", "", heading).lower()
        found.add(re.sub(r"[^\w\- ]", "", plain).replace(" ", "-"))
    return found


class RepositoryTests(unittest.TestCase):
    def test_local_links_and_anchors_resolve(self) -> None:
        for doc in DOCS:
            text = doc.read_text(encoding="utf-8")
            links = re.findall(r"\]\(([^)\s]+)\)", text) + re.findall(r'(?:href|src)="([^"]+)"', text)
            for link in links:
                if re.match(r"[a-z]+:", link):
                    continue
                path, _, anchor = link.partition("#")
                target = (doc.parent / path).resolve() if path else doc
                self.assertTrue(target.exists(), f"{doc.name}: {link}")
                if anchor:
                    self.assertIn(anchor, anchors(target.read_text(encoding="utf-8")), f"{doc.name}: {link}")

    def test_versions_match(self) -> None:
        version = json.loads((ROOT / "attribution.json").read_text(encoding="utf-8"))["version"]
        for name in (".claude-plugin/plugin.json", "worker/package.json"):
            self.assertEqual(json.loads((ROOT / name).read_text(encoding="utf-8"))["version"], version, name)
        self.assertIn(f'version: "{version}"', (ROOT / "SKILL.md").read_text(encoding="utf-8"))

    def test_readme_lists_every_seeded_check(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        connection = sqlite3.connect(":memory:")
        self.addCleanup(connection.close)
        connection.executescript((ROOT / "schema" / "release_checklist.sql").read_text(encoding="utf-8"))
        rows = connection.execute("SELECT severity, check_key, title FROM checklist_items").fetchall()
        self.assertEqual(len(rows), 30)
        for severity, key, title in rows:
            self.assertIn(f"`{severity.upper()}` **`{key}`** — {title}", readme)

    def test_env_example_has_no_values(self) -> None:
        for line in (ROOT / ".env.example").read_text(encoding="utf-8").splitlines():
            if line and not line.startswith("#"):
                self.assertTrue(line.endswith("="), f".env.example must not hold values: {line.split('=')[0]}")

    @unittest.skipUnless(shutil.which("git") and (ROOT / ".git").exists(), "needs a git checkout")
    def test_secrets_are_ignored_and_not_tracked(self) -> None:
        def git(*args: str) -> subprocess.CompletedProcess[str]:
            return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=False)

        for name in (".env", ".env.local", "worker/.env", "worker/.dev.vars", "release-gate.sqlite3"):
            self.assertEqual(git("check-ignore", "--no-index", "-q", name).returncode, 0, name)
        self.assertEqual(git("check-ignore", "--no-index", "-q", ".env.example").returncode, 1)

        for name in git("ls-files", "-z").stdout.split("\0"):
            path = ROOT / name
            if not name or not path.is_file():
                continue
            self.assertFalse(re.search(r"(^|/)\.env(?!\.example$)", name), name)
            text = path.read_text(encoding="utf-8", errors="ignore")
            leaked = re.search(r"CLOUDFLARE_API_TOKEN\W{1,4}[A-Za-z0-9_-]{30,}|Bearer [A-Za-z0-9_-]{30,}", text)
            self.assertIsNone(leaked, f"possible token in {name}")


if __name__ == "__main__":
    unittest.main()
