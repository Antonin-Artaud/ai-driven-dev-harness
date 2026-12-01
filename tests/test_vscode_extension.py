"""The VS Code extension manifest (package.json) that ships the plugin on the Marketplace (ADR 0012)."""

import json
import re
import struct
import subprocess
import unittest
from pathlib import PurePosixPath

from support import PLUGIN_ROOT

PACKAGE = PLUGIN_ROOT / "package.json"
PUBLISH_WORKFLOW = PLUGIN_ROOT / ".github" / "workflows" / "publish.yml"
# Folders of the plugin itself, and the file extensions the "files" allowlist of package.json ships.
PLUGIN_FOLDERS = ("com.github.copilot", "skills", "scripts")
SHIPPED_EXTENSIONS = {
    "com.github.copilot": {".md", ".json"},
    "skills": {".md", ".py", ".json"},
    "scripts": {".py", ".json"},
}


def manifest() -> dict:
    return json.loads(PACKAGE.read_text(encoding="utf-8"))


def png_size(data: bytes) -> tuple:
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        raise ValueError("not a PNG file")
    return struct.unpack(">II", data[16:24])


def tracked_files() -> list:
    """Files git tracks in the plugin folders; falls back to the file system outside a git checkout."""
    try:
        output = subprocess.run(
            ["git", "ls-files", "--", *PLUGIN_FOLDERS],
            cwd=PLUGIN_ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        files = [line for line in output.splitlines() if line]
    except (OSError, subprocess.CalledProcessError):
        files = []
    if files:
        return files
    return [
        path.relative_to(PLUGIN_ROOT).as_posix()
        for folder in PLUGIN_FOLDERS
        for path in (PLUGIN_ROOT / folder).rglob("*")
        if path.is_file() and "__pycache__" not in path.parts
    ]


class ExtensionManifestTestCase(unittest.TestCase):
    def test_identity_follows_the_plugin(self) -> None:
        package = manifest()
        plugin = json.loads((PLUGIN_ROOT / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(package["name"], plugin["name"])
        self.assertEqual(package["version"], plugin["version"], "bump package.json and plugin.json together")
        self.assertRegex(package["publisher"], r"^[a-z0-9][a-z0-9-]*$")
        self.assertTrue(package["displayName"].strip())
        self.assertLessEqual(len(package["keywords"]), 30)

    def test_contributes_the_plugin_root_and_nothing_else(self) -> None:
        package = manifest()
        self.assertEqual(package["contributes"], {"chatPlugins": [{"path": "./"}]})
        self.assertNotIn("main", package, "a declarative extension: no extension code runs")
        self.assertNotIn("browser", package)
        self.assertNotIn("activationEvents", package)
        self.assertNotIn("dependencies", package)
        self.assertEqual(package.get("vsce"), {"dependencies": False})

    def test_engine_supports_chat_plugins_and_agent_plugins(self) -> None:
        # contributes.chatPlugins and the Agent Plugins 1.0 manifest are both read from VS Code 1.138.
        match = re.fullmatch(r"\^1\.(\d+)\.\d+", manifest()["engines"]["vscode"])
        self.assertIsNotNone(match)
        self.assertGreaterEqual(int(match.group(1)), 138)

    def test_marketplace_assets(self) -> None:
        package = manifest()
        icon = PLUGIN_ROOT / package["icon"]
        width, height = png_size(icon.read_bytes())
        self.assertGreaterEqual(min(width, height), 128, "the Marketplace needs a PNG icon of at least 128 px")
        self.assertEqual(width, height)
        self.assertTrue((PLUGIN_ROOT / "LICENSE").is_file())
        self.assertIn(package["license"], (PLUGIN_ROOT / "LICENSE").read_text(encoding="utf-8"))
        self.assertTrue(package["repository"]["url"].startswith("https://github.com/"))
        for name in ("README.md", "CHANGELOG.md"):
            text = (PLUGIN_ROOT / name).read_text(encoding="utf-8")
            with self.subTest(file=name):
                self.assertNotRegex(text, r"!\[[^\]]*\]\([^)]*\.svg", "vsce refuses SVG images")
                self.assertNotRegex(text, r"!\[[^\]]*\]\(http://", "images must be https")

    def test_files_allowlist_ships_every_plugin_file(self) -> None:
        files = manifest()["files"]
        for required in ("plugin.json", "CHANGELOG.md", "LICENSE", manifest()["icon"]):
            self.assertIn(required, files)
        for folder, extensions in SHIPPED_EXTENSIONS.items():
            for extension in extensions:
                self.assertIn(f"{folder}/**/*{extension}", files)
        for path in tracked_files():
            folder = path.split("/", 1)[0]
            with self.subTest(file=path):
                self.assertIn(
                    PurePosixPath(path).suffix,
                    SHIPPED_EXTENSIONS[folder],
                    "add this file type to the files allowlist of package.json",
                )
        self.assertFalse(any(entry.startswith(("tests", "docs", ".github", "!")) for entry in files))

    def test_publish_workflow_uses_trusted_publishing(self) -> None:
        text = PUBLISH_WORKFLOW.read_text(encoding="utf-8")
        self.assertIn("id-token: write", text)
        self.assertIn("environment: vs-marketplace", text)
        self.assertIn("publish --oidc", text)
        self.assertNotRegex(text, r"VSCE_PAT|--pat|secrets\.", "no stored token: Trusted Publishing only")
        ci = (PLUGIN_ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        versions = set(re.findall(r"@vscode/vsce@([\d.]+)", text + ci))
        self.assertEqual(len(versions), 1, "CI and publishing use the same vsce version")


if __name__ == "__main__":
    unittest.main()
