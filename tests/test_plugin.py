import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class PluginPackageTests(unittest.TestCase):
    def test_marketplace_references_the_skill(self):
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
        self.assertRegex(frontmatter, r"(?m)^description:[ \t]+[^\s#]")

    @unittest.skipUnless(shutil.which("copilot"), "Copilot CLI is not installed")
    def test_copilot_discovers_the_skill(self):
        with tempfile.TemporaryDirectory() as directory:
            env = os.environ.copy()
            env.update(
                COPILOT_HOME=str(Path(directory) / "copilot"),
                COPILOT_AUTO_UPDATE="false",
                HOME=directory,
                USERPROFILE=directory,
            )
            env.pop("COPILOT_SKILLS_DIRS", None)
            result = subprocess.run(
                [shutil.which("copilot"), "--plugin-dir", str(ROOT), "skill", "list", "--json"],
                cwd=directory, env=env, capture_output=True, text=True, check=True, timeout=30,
            )
            skills = json.loads(result.stdout)
            self.assertTrue(any(
                skill["name"] == "syscad"
                and skill["source"] == "plugin"
                and Path(skill["path"]).resolve() == (ROOT / "skills" / "syscad").resolve()
                for skill in skills
            ), "Copilot CLI did not discover the packaged syscad skill")


if __name__ == "__main__":
    unittest.main()
