#!/usr/bin/env python3
"""Read-only inventory for a SysCAD project folder."""

from __future__ import annotations

import argparse
import configparser
import csv
import json
import re
import sqlite3
import sys
from collections import Counter
from contextlib import closing
from pathlib import Path
from typing import Any


def find_project(start: Path) -> Path:
    start = start.resolve()
    if start.is_file():
        start = start.parent
    candidates = [start, *start.parents]
    for candidate in candidates:
        if (candidate / "Project.spj").is_file():
            return candidate

    matches = sorted({path.resolve() for path in start.glob("**/Project.spj")})
    if len(matches) == 1:
        return matches[0].parent
    if not matches:
        raise FileNotFoundError(f"No Project.spj found from {start}")
    raise RuntimeError("Multiple SysCAD projects found; pass --root for one .spf folder")


def read_ini(path: Path) -> configparser.ConfigParser:
    parser = configparser.ConfigParser(interpolation=None, strict=False)
    parser.optionxform = str
    parser.read(path, encoding="utf-8-sig")
    return parser


def resolve_cfg(project: Path, project_ini: configparser.ConfigParser) -> Path | None:
    raw_path = project_ini.get("General", "CfgFile", fallback="").strip().strip('"')
    if not raw_path:
        return None

    expanded = re.sub(
        r"\$(?:PrjFiles|Prj)(?=[\\/]|$)",
        lambda match: str(project.resolve()),
        raw_path,
        flags=re.IGNORECASE,
    ).replace("\\", "/")
    if re.search(r"\$[A-Za-z]", expanded):
        raise RuntimeError(f"Unresolved CFG path token: {raw_path}; check SysCAD's Environment List")
    configured = Path(expanded)
    if not configured.is_absolute():
        configured = project / configured
    return configured.resolve()


def open_read_only(path: Path) -> sqlite3.Connection:
    uri = path.resolve().as_uri() + "?mode=ro"
    connection = sqlite3.connect(uri, uri=True)
    connection.execute("PRAGMA query_only = ON")
    return connection


def quote_identifier(identifier: str) -> str:
    return '"' + identifier.replace('"', '""') + '"'


def require_columns(connection: sqlite3.Connection, table: str, required: set[str]) -> set[str]:
    columns = {
        row[1] for row in connection.execute(f"PRAGMA table_info({quote_identifier(table)})")
    }
    missing = required - columns
    if missing:
        raise RuntimeError(f"Unsupported schema: {table} lacks {', '.join(sorted(missing))}")
    return columns


def current_revision(connection: sqlite3.Connection) -> int:
    require_columns(connection, "$Revisions", {"RevNo", "ModelTblState", "ConnectTblState"})
    row = connection.execute(
        'SELECT MAX(RevNo) FROM "$Revisions" '
        "WHERE ModelTblState = 'Done' AND ConnectTblState = 'Done'"
    ).fetchone()
    if row is None or row[0] is None:
        raise RuntimeError("No completed model-and-connection revision found; inspect native save state")
    return int(row[0])


def model_inventory(connection: sqlite3.Connection, revision: int) -> list[dict[str, Any]]:
    columns = require_columns(connection, "$Models", {"Tag", "Class", "RevNo"})
    version_column = '"ClassVersion"' if "ClassVersion" in columns else "NULL"
    owner_column = '"Owner"' if "Owner" in columns else "NULL"
    rows = connection.execute(
        f'SELECT Tag, Class, {version_column}, {owner_column} FROM "$Models" '
        "WHERE RevNo = ? ORDER BY Class, Tag",
        (revision,),
    )
    return [
        {"tag": tag, "class": model_class, "class_version": version, "owner": owner}
        for tag, model_class, version, owner in rows
    ]


def selected_species(cfg: configparser.ConfigParser | None) -> list[str]:
    if cfg is None or not cfg.has_section("SpecieList"):
        return []
    species = []
    for value in cfg["SpecieList"].values():
        fields = [field.strip() for field in next(csv.reader([value]))]
        if fields and fields[0] == "Specie" and len(fields) > 3:
            species.append(fields[3])
    return species


def size_distributions(cfg: configparser.ConfigParser | None) -> list[str]:
    if cfg is None or not cfg.has_section("SizeDistributions"):
        return []
    found: list[tuple[int, str]] = []
    for key, value in cfg["SizeDistributions"].items():
        match = re.fullmatch(r"Dist(\d+)\.Name", key)
        if match:
            found.append((int(match.group(1)), value))
    return [value for _, value in sorted(found)]


def model_record(
    connection: sqlite3.Connection,
    revision: int,
    inventory: list[dict[str, Any]],
    tag: str,
) -> dict[str, Any]:
    matches = [model for model in inventory if model["tag"].casefold() == tag.casefold()]
    if not matches:
        suggestions = [model["tag"] for model in inventory if tag.casefold() in model["tag"].casefold()]
        suffix = f" Similar tags: {', '.join(suggestions[:10])}" if suggestions else ""
        raise KeyError(f"Model tag not found: {tag}.{suffix}")

    model = matches[0]
    table = model["class"]
    table_exists = connection.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?", (table,)
    ).fetchone()
    if not table_exists:
        return {**model, "saved_record": None, "note": f"No class table named {table}"}

    require_columns(connection, table, {"Tag", "RevNo"})
    quoted_table = quote_identifier(table)
    cursor = connection.execute(
        f"SELECT * FROM {quoted_table} WHERE Tag = ? AND RevNo = ?", (model["tag"], revision)
    )
    row = cursor.fetchone()
    if row is None:
        return {**model, "saved_record": None, "note": "No record at current revision"}

    values = {
        description[0]: value
        for description, value in zip(cursor.description, row)
        if value is not None
    }
    return {**model, "saved_record": values}


def collect(project: Path, requested_model: str | None) -> dict[str, Any]:
    project_file = project / "Project.spj"
    model_db = project / "ModelData.db3"
    if not project_file.is_file():
        raise FileNotFoundError(f"Project.spj not found in {project}")
    gaps = []
    project_ini = read_ini(project_file)
    cfg_path = None
    cfg = None
    try:
        cfg_path = resolve_cfg(project, project_ini)
        if cfg_path is not None and cfg_path.is_file():
            cfg = read_ini(cfg_path)
        else:
            gaps.append("Configured CFG unavailable; species/PSD absence cannot be inferred.")
    except (OSError, RuntimeError, configparser.Error, UnicodeError) as error:
        gaps.append(f"Configuration unavailable: {error}")

    revision = None
    inventory = []
    detail = None
    database_available = False
    try:
        with closing(open_read_only(model_db)) as connection:
            connection.execute("BEGIN")
            revision = current_revision(connection)
            inventory = model_inventory(connection, revision)
            detail = model_record(connection, revision, inventory, requested_model) if requested_model else None
            database_available = True
    except (OSError, RuntimeError, sqlite3.Error) as error:
        gaps.append(f"Saved database unavailable; no fallback to incomplete state: {error}")
    classes = Counter(model["class"] for model in inventory)

    controls = sorted(path.name for path in (project / "Controls").glob("*.pgm"))
    reactions = sorted(path.name for path in (project / "Reactions").glob("*.rct"))
    general = project_ini["General"] if project_ini.has_section("General") else {}
    modes = cfg["Modes"] if cfg is not None and cfg.has_section("Modes") else {}
    cfg_general = cfg["General"] if cfg is not None and cfg.has_section("General") else {}

    return {
        "project": {
            "path": str(project),
            "name": general.get("PrjName", project.stem),
            "syscad_version": project_ini.get("LastSaveInfo", "SysCADVersion", fallback="unknown"),
            "version_evidence": "last-saved build, not the live executable",
            "solver_mode": general.get("PrjSolverMode", modes.get("SolveMode", "unknown")),
            "configuration_path": str(cfg_path) if cfg_path else None,
            "configuration_found": bool(cfg_path and cfg_path.is_file()),
            "saved_revision": revision,
            "saved_date": project_ini.get("LastSaveInfo", "LastSaveDate", fallback="unknown"),
            "saved_time": project_ini.get("LastSaveInfo", "LastSaveTime", fallback="unknown"),
            "revision_retention": general.get("DBRevCountToRetain", "unknown"),
            "evidence": "saved snapshot; live state not verified",
        },
        "configuration": {
            "available": cfg is not None,
            "species_model": cfg_general.get("Default_SpModel"),
            "heat_calculations": modes.get("HeatCalculations"),
            "probal_node_mode": modes.get("Probal_NodeMode"),
            "probal_flow_mode": modes.get("Probal_FlowMode"),
            "species": selected_species(cfg),
            "size_distributions": size_distributions(cfg),
        },
        "models": {
            "available": database_available,
            "count": len(inventory) if database_available else None,
            "classes": dict(sorted(classes.items())),
        },
        "files": {"controls": controls, "reactions": reactions},
        "model_detail": detail,
        "partial": bool(gaps),
        "limitations": gaps + [
            "Saved database fields do not identify Access Window input/output colours.",
            "Controller logic may override saved unit settings.",
            "Live unsaved SysCAD changes are not visible in this report.",
            "A completed native save is required to refresh database values; solves alone do not.",
            "Older revisions may be pruned. Preserve an external baseline before testing.",
            "The configured CFG path is never replaced by a similarly named copy.",
        ],
    }


def print_markdown(report: dict[str, Any]) -> None:
    project = report["project"]
    cfg = report["configuration"]
    print(f"# SysCAD Project: {project['name']}")
    print(f"- Path: {project['path']}")
    print(f"- Saved version: {project['syscad_version']} (live build not verified)")
    print(f"- Solver: {project['solver_mode']}")
    print(f"- Saved revision: {project['saved_revision']}")
    print(f"- Last save: {project['saved_date']} {project['saved_time']}")
    print(f"- Evidence: {project['evidence']}")
    print(f"- Configuration: {project['configuration_path']}")
    print(f"- Configuration found: {project['configuration_found']}")
    print(f"- Species model: {cfg['species_model']}")
    print(f"- Heat calculations: {cfg['heat_calculations']}")
    missing = "none found in parsed configuration" if cfg["available"] else "unavailable"
    print(f"- PSD definitions: {', '.join(cfg['size_distributions']) or missing}")
    print(f"- Selected species: {', '.join(cfg['species']) or missing}")
    print(f"- Saved models: {report['models']['count']}")
    print("\n## Model Classes")
    for model_class, count in report["models"]["classes"].items():
        print(f"- {model_class}: {count}")
    print(f"\n## Project Logic\n- PGM files: {len(report['files']['controls'])}")
    print(f"- Reaction files: {len(report['files']['reactions'])}")
    if report["model_detail"] is not None:
        print("\n## Requested Model")
        print(json.dumps(report["model_detail"], indent=2, default=str))
    print("\n## Interpretation Limits")
    for limitation in report["limitations"]:
        print(f"- {limitation}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Project folder or a path inside it")
    parser.add_argument("--model", help="Include the saved class-table record for one exact model tag")
    parser.add_argument("--json", action="store_true", help="Emit JSON instead of Markdown")
    args = parser.parse_args()

    try:
        report = collect(find_project(args.root), args.model)
    except (OSError, RuntimeError, sqlite3.Error, KeyError, configparser.Error, UnicodeError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(report, indent=2, default=str))
    else:
        print_markdown(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())