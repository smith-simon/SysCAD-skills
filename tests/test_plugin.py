import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class PluginPackageTests(unittest.TestCase):
    def test_marketplace_exposes_a_discoverable_skill(self):
        catalog = json.loads((ROOT / ".github" / "plugin" / "marketplace.json").read_text(encoding="utf-8"))
        entry = next(plugin for plugin in catalog["plugins"] if plugin["name"] == "syscad")
        plugin_root = (ROOT / entry["source"]).resolve()
        manifest = json.loads((plugin_root / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], entry["name"])
        self.assertEqual(manifest["$schema"], "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json")

        skill = (plugin_root / "skills" / "syscad" / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(skill.startswith("---\n"))
        frontmatter = skill.split("---\n", 2)[1]
        self.assertIn("name: syscad\n", frontmatter)
        self.assertIn("description: ", frontmatter)


if __name__ == "__main__":
    unittest.main()
