import argparse
import json
import sqlite3
import sys
from contextlib import closing
from pathlib import Path


READ_WRITE_ACTIONS = {
    sqlite3.SQLITE_INSERT,
    sqlite3.SQLITE_UPDATE,
    sqlite3.SQLITE_DELETE,
    sqlite3.SQLITE_ALTER_TABLE,
    sqlite3.SQLITE_DROP_TABLE,
    sqlite3.SQLITE_DROP_INDEX,
    sqlite3.SQLITE_DROP_VIEW,
    sqlite3.SQLITE_DROP_TRIGGER,
    sqlite3.SQLITE_CREATE_TABLE,
    sqlite3.SQLITE_CREATE_INDEX,
    sqlite3.SQLITE_CREATE_VIEW,
    sqlite3.SQLITE_CREATE_TRIGGER,
    sqlite3.SQLITE_ATTACH,
    sqlite3.SQLITE_DETACH,
}


def quote_identifier(name):
    return '"' + name.replace('"', '""') + '"'


def emit(payload, exit_code):
    print(json.dumps(payload, indent=2))
    return exit_code


def resolve_database(args):
    if args.database:
        database = Path(args.database).expanduser().resolve()
        if not database.is_file():
            return None, {"status": "unavailable", "units": [], "error": f"Database not found: {database}"}
        return database, None

    workspace = Path(args.workspace or ".").expanduser().resolve()
    if workspace.is_dir() and workspace.suffix.lower() == ".spf":
        matches = [workspace]
    else:
        matches = sorted(
            (path for path in workspace.rglob("*.spf") if path.is_dir()),
            key=lambda path: str(path).lower(),
        )

    if len(matches) == 0:
        return None, {"status": "unavailable", "projects": [], "units": [], "error": "No .spf project found"}
    if len(matches) > 1:
        return None, {
            "status": "ambiguous",
            "projects": [str(path) for path in matches],
            "units": [],
            "error": "Multiple .spf projects found; choose one",
        }

    database = matches[0] / "ModelData.db3"
    if not database.is_file():
        return None, {"status": "unavailable", "units": [], "error": f"Database not found: {database}"}
    return database.resolve(), None


def inspect_database(database):
    uri = database.as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as connection:
        connection.execute("PRAGMA query_only = ON")
        connection.execute("BEGIN")

        tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
        }

        required = ("$Revisions", "$Models")
        missing = [name for name in required if name not in tables]
        if missing:
            return {
                "status": "unavailable",
                "units": [],
                "error": f"Unsupported database schema; missing table(s): {', '.join(missing)}",
            }

        revision_columns = {
            row[1]
            for row in connection.execute('PRAGMA table_info("$Revisions")')
        }
        model_columns = {
            row[1]
            for row in connection.execute('PRAGMA table_info("$Models")')
        }
        required_revision = {"RevNo", "ModelTblState", "ConnectTblState"}
        required_model = {"RevNo", "Tag", "Class"}
        if not required_revision.issubset(revision_columns):
            return {
                "status": "unavailable",
                "units": [],
                "error": "Unsupported database schema: $Revisions columns are missing",
            }
        if not required_model.issubset(model_columns):
            return {
                "status": "unavailable",
                "units": [],
                "error": "Unsupported database schema: $Models columns are missing",
            }

        row = connection.execute(
            'SELECT RevNo FROM "$Revisions" '
            "WHERE ModelTblState='Done' AND ConnectTblState='Done' "
            "ORDER BY RevNo DESC LIMIT 1"
        ).fetchone()
        if row is None:
            return {
                "status": "unavailable",
                "units": [],
                "error": "No revision has both ModelTblState and ConnectTblState equal to Done",
            }

        revision = row[0]
        model_rows = connection.execute(
            'SELECT Tag, Class FROM "$Models" WHERE RevNo=? '
            "ORDER BY Tag COLLATE NOCASE, Class COLLATE NOCASE",
            (revision,),
        ).fetchall()

        units = [
            {"tag": tag, "class": model_class, "revision": revision}
            for tag, model_class in model_rows
        ]
        warnings = []
        table_names = {name.lower(): name for name in tables}
        for tag, model_class in model_rows:
            class_table = table_names.get(model_class.lower())
            if not class_table:
                continue
            class_columns = {
                row[1]
                for row in connection.execute(
                    f"PRAGMA table_info({quote_identifier(class_table)})"
                )
            }
            if {"Tag", "RevNo"}.issubset(class_columns):
                found = connection.execute(
                    f"SELECT 1 FROM {quote_identifier(class_table)} "
                    "WHERE Tag=? AND RevNo=? LIMIT 1",
                    (tag, revision),
                ).fetchone()
                if found is None:
                    warnings.append(
                        f"Tag {tag} is in $Models but missing from class table {class_table} at revision {revision}"
                    )

        result = {"status": "ok", "revision": revision, "units": units}
        if warnings:
            result["warnings"] = warnings
        return result


def run_query(database, sql):
    if not sql or not sql.strip():
        return emit({"status": "error", "error": "Query is empty"}, 3)

    first_word = sql.lstrip().split(None, 1)[0].upper() if sql.lstrip() else ""
    if first_word not in {"SELECT", "WITH", "EXPLAIN"}:
        return emit({"status": "refused", "error": "Only read-only SELECT, WITH, or EXPLAIN queries are allowed"}, 3)

    uri = database.as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as connection:
        connection.execute("PRAGMA query_only = ON")

        def authorizer(action, _arg1, _arg2, _database_name, _trigger_name):
            if action in READ_WRITE_ACTIONS:
                return sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK

        connection.set_authorizer(authorizer)
        try:
            connection.execute("BEGIN")
            cursor = connection.execute(sql)
            if cursor.description is None:
                return emit({"status": "refused", "error": "Query returned no result set"}, 3)
            columns = [description[0] for description in cursor.description]
            rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
            return emit({"status": "ok", "columns": columns, "rows": rows}, 0)
        except sqlite3.DatabaseError as error:
            return emit({"status": "refused", "error": str(error)}, 3)


def main():
    parser = argparse.ArgumentParser(description="Inspect a SysCAD ModelData.db3 read-only")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--database", help="Path to ModelData.db3")
    source.add_argument("--workspace", help="Workspace folder or .spf project folder")
    parser.add_argument("--query", help="Optional read-only SQL query")
    args = parser.parse_args()

    database, resolution_error = resolve_database(args)
    if resolution_error:
        return emit(resolution_error, 4 if resolution_error["status"] == "ambiguous" else 2)
    if args.query:
        return run_query(database, args.query)
    result = inspect_database(database)
    return emit(result, 0 if result["status"] == "ok" else 2)


if __name__ == "__main__":
    sys.exit(main())
