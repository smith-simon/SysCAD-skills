from contextlib import closing
from pathlib import Path
import shutil
import sqlite3


FIXTURES = Path(__file__).parent / "fixtures"


def create_project(destination: Path) -> Path:
    shutil.copytree(FIXTURES / "synthetic-project", destination)
    with closing(sqlite3.connect(destination / "ModelData.db3")) as database:
        database.executescript((FIXTURES / "synthetic-model.sql").read_text(encoding="utf-8"))
    return destination
