import json
from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest

from fixture_project import create_project


class SyntheticProjectTests(unittest.TestCase):
    def test_project_copies_are_isolated_and_contain_saved_data(self):
        with tempfile.TemporaryDirectory() as directory:
            first = create_project(Path(directory) / "first")
            second = create_project(Path(directory) / "second")
            project = json.loads((first / "project.json").read_text(encoding="utf-8"))
            self.assertTrue((first / project["configured_cfg"]).is_file())

            with closing(sqlite3.connect(first / "ModelData.db3")) as database:
                self.assertEqual(database.execute("SELECT name FROM fixture_units ORDER BY name").fetchall(),
                                 [("Feed",), ("Tank",)])
                self.assertEqual(database.execute("SELECT source, target FROM fixture_links").fetchall(),
                                 [("Feed", "Tank")])
                self.assertEqual(database.execute("SELECT value FROM fixture_tags WHERE name = 'Feed.Flow'").fetchone(),
                                 (10.0,))
                database.execute("UPDATE fixture_tags SET value = 20")
                database.commit()
            with closing(sqlite3.connect(second / "ModelData.db3")) as database:
                self.assertEqual(database.execute("SELECT value FROM fixture_tags").fetchone(), (10.0,))


if __name__ == "__main__":
    unittest.main()
