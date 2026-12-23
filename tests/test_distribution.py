"""Check that each installer delivers the same ticket-writing skill."""

import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugin"
SKILLS = PLUGIN / "skills"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


class Distribution(unittest.TestCase):
    def test_marketplaces_resolve_to_the_shared_plugin(self):
        manifest = read_json(PLUGIN / "plugin.json")
        for directory in (".claude-plugin", ".agents/plugins", ".cursor-plugin"):
            with self.subTest(directory=directory):
                catalog = read_json(ROOT / directory / "marketplace.json")
                self.assertEqual(catalog["name"], "skill-ticket-writing")
                entry, = catalog["plugins"]
                source = entry["source"]
                if directory == ".agents/plugins":
                    self.assertEqual(source["source"], "local")
                    source = source["path"]
                self.assertEqual(ROOT / source, PLUGIN)
                self.assertEqual(entry["name"], manifest["name"])
        cursor = read_json(PLUGIN / ".cursor-plugin/plugin.json")
        self.assertEqual(cursor["name"], manifest["name"])
        self.assertEqual(cursor["version"], manifest["version"])

    def test_opencode_downloads_the_full_skill(self):
        skill, = read_json(SKILLS / "index.json")["skills"]
        self.assertEqual(skill["version"], read_json(PLUGIN / "plugin.json")["version"])
        directory = SKILLS / skill["name"]
        self.assertIn("SKILL.md", skill["files"])
        files = [
            path.relative_to(directory).as_posix()
            for path in directory.rglob("*")
            if path.is_file() and "__pycache__" not in path.parts
            and not path.name.startswith(".")
        ]
        self.assertCountEqual(skill["files"], files)
