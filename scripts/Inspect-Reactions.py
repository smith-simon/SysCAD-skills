import argparse
import json
import re
import sqlite3
import sys
from contextlib import closing
from pathlib import Path


def emit(payload, exit_code):
    print(json.dumps(payload, indent=2))
    return exit_code


def unavailable(error, **extra):
    return emit({"status": "unavailable", "files": [], "error": error, **extra}, 1)


def latest_revision(connection):
    row = connection.execute(
        'SELECT RevNo FROM "$Revisions" '
        "WHERE ModelTblState='Done' AND ConnectTblState='Done' "
        "ORDER BY RevNo DESC LIMIT 1"
    ).fetchone()
    return row[0] if row else None


def saved_reaction_links(database):
    """Return (revision, [(unit tag, RCT_Name)]) from the latest complete saved revision."""
    uri = database.as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as connection:
        connection.execute("PRAGMA query_only = ON")
        tables = [r[0] for r in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")]
        if "$Revisions" not in tables:
            return None, None, "Unsupported database schema: missing $Revisions"
        revision = latest_revision(connection)
        if revision is None:
            return None, None, "No revision has both ModelTblState and ConnectTblState equal to Done"
        links = []
        for table in tables:
            columns = {r[1] for r in connection.execute(f'PRAGMA table_info("{table}")')}
            if {"RevNo", "Tag", "RCT_Name"}.issubset(columns):
                links += connection.execute(
                    f'SELECT Tag, RCT_Name FROM "{table}" WHERE RevNo=? AND RCT_Name IS NOT NULL AND RCT_Name<>""',
                    (revision,),
                ).fetchall()
        return revision, links, None


def resolve_reaction_path(value, project):
    """Resolve $Prj only; any other token or relative path is reported, not guessed."""
    if value.startswith("$Prj"):
        return (project / value[4:].lstrip("\\/").replace("\\", "/")), None
    if value.startswith("$"):
        return None, f"Unresolved path token: {value}"
    path = Path(value.replace("\\", "/"))
    return (path if path.is_absolute() else project / path), None


def split_species(side):
    species = []
    for term in re.split(r"\s+\+\s+", side.strip()):
        term = re.sub(r"^\s*[\d.]+\s+", "", term.strip())
        if term:
            species.append(term)
    return species


def parse_reactions(text):
    reactions = []
    in_block = False
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith(";"):
            continue
        keyword = line.lower()
        if keyword.startswith("reactions:"):
            in_block = True
            continue
        if keyword.startswith("heatexchange:") or keyword == "end":
            in_block = False
            continue
        if not in_block:
            continue
        if keyword.startswith("extent") and reactions:
            reactions[-1]["extent"] = line.split(":", 1)[1].strip()
            continue
        if "=" in line:
            equation, _, extent = line.partition("Extent :")
            equation = equation.strip()
            left, _, right = equation.partition("=")
            reactions.append(
                {
                    "equation": equation,
                    "extent": extent.strip() or None,
                    "species": sorted(set(split_species(left) + split_species(right))),
                }
            )
    return reactions


def ini_lines(path, section):
    current = None
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if line.startswith("[") and line.endswith("]"):
            current = line[1:-1].lower()
        elif current == section.lower() and "=" in line:
            yield line.split("=", 1)


def cfg_selected_species(project):
    """Species selected in the Cfg [SpecieList]; these are a selection, not flowsheet instances."""
    spj = project / "Project.spj"
    if not spj.is_file():
        return None, f"Project.spj not found: {spj}", None
    value = next((v.strip() for k, v in ini_lines(spj, "General") if k.strip().lower() == "cfgfile"), None)
    if not value:
        return None, "CfgFile is not set in Project.spj", None
    path, problem = resolve_reaction_path(value, project)
    if problem:
        return None, problem, value
    path = path.resolve()
    if not path.is_file():
        return None, f"Cfg not found: {path}", value
    species = set()
    for _, v in ini_lines(path, "SpecieList"):
        fields = v.split(",")
        if fields[0] == "Specie" and len(fields) > 4:
            species.add(fields[4] or fields[3])
    return sorted(species), None, str(path)


def other_files(project):
    spj = project / "Project.spj"
    if not spj.is_file():
        return []
    return [v.strip() for _, v in ini_lines(spj, "Other_Files")]


def project_species_data(project):
    """Read SpeciesData.ini: a listing in Project.spj [Other_Files] wins, else the observed Reactions location."""
    listed = [v for v in other_files(project) if v.replace("\\", "/").lower().endswith("/speciesdata.ini")]
    if listed:
        path, problem = resolve_reaction_path(listed[0], project)
        source = "Project.spj [Other_Files]"
    else:
        path, problem = project / "Reactions" / "SpeciesData.ini", None
        source = "observed default location, not listed in Project.spj"
    info = {"source": source, "path": str(path) if path else listed[0], "exists": False, "species": []}
    if problem:
        info["error"] = problem
    elif path.is_file():
        info["exists"] = True
        for _, v in ini_lines(path, "Species"):
            fields = v.split(",")
            if fields[0] == "Specie" and len(fields) > 2:
                info["species"].append(fields[2])
        info["species"] = sorted(set(info["species"]))
    else:
        info["error"] = f"SpeciesData.ini not found: {path}"
    return info


def database_species(cfg_path):
    """Species tags in SysCAD.93.db3 beside the Cfg (help.syscad.net/Species_Database); tag is ShortName(Phase)."""
    if not cfg_path:
        return None, {"error": "Species database location unknown because the Cfg is unavailable"}
    path = Path(cfg_path).parent / "SysCAD.93.db3"
    info = {"path": str(path), "source": "SysCAD.93.db3 in the Cfg folder"}
    if not path.is_file():
        info["error"] = f"Species database not found: {path}"
        return None, info
    try:
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as connection:
            rows = connection.execute("SELECT ShortName, Phase FROM SpeciesData").fetchall()
    except sqlite3.Error as exc:
        info["error"] = f"Species database unreadable: {exc}"
        return None, info
    return {f"{name}({phase})" for name, phase in rows}, info


UNSUPPORTED_CHECKS = [
    "Hardwired species built into SysCAD are not checked; a species absent from the database may still be a hardwired species that SysCAD adds to it when selected.",
    "Default.93.db3 (BaseFiles) is not consulted; it is an import source, not the project database.",
    "How SpeciesData.ini overrides database values, and the effective species properties, are not determined; confirm them in SysCAD's Species Database viewer.",
    "The SpeciesData.ini location is observed in packaged examples (listed in Project.spj [Other_Files]) but is not documented in the official help.",
]


def classify(used, selected, database, ini_species):
    status = []
    for species in sorted(used):
        status.append(
            {
                "species": species,
                "selectedInCfg": None if selected is None else species in selected,
                "inDatabase": None if database is None else species in database,
                "inProjectSpeciesData": species in ini_species,
            }
        )
    return {
        "speciesStatus": status,
        "present": [s["species"] for s in status if s["selectedInCfg"] and s["inDatabase"]],
        "notSelectedInCfg": [s["species"] for s in status if s["selectedInCfg"] is False],
        "notInDatabase": [s["species"] for s in status if s["inDatabase"] is False],
    }


def main():
    parser = argparse.ArgumentParser(description="Read reactions linked in a saved SysCAD project (read-only).")
    parser.add_argument("--project", required=True, help="Path to the .spf project folder")
    args = parser.parse_args()

    project = Path(args.project).expanduser().resolve()
    database = project / "ModelData.db3"
    if not database.is_file():
        return unavailable(f"Database not found: {database}")

    revision, links, error = saved_reaction_links(database)
    if error:
        return unavailable(error)

    by_file = {}
    for unit, name in links:
        by_file.setdefault(name, []).append(unit)

    selected, cfg_error, cfg_path = cfg_selected_species(project)
    ini = project_species_data(project)
    database, database_info = database_species(cfg_path)
    cfg = {"path": cfg_path, "selectedSpecies": selected}
    if cfg_error:
        cfg["error"] = cfg_error

    files = []
    for name, units in sorted(by_file.items()):
        entry = {"file": name, "units": sorted(units), "reactions": []}
        path, problem = resolve_reaction_path(name, project)
        if problem:
            entry["error"] = problem
        elif not path.is_file():
            entry["error"] = f"Reaction file not found: {path}"
        else:
            entry["resolvedPath"] = str(path)
            entry["reactions"] = parse_reactions(path.read_text(encoding="utf-8", errors="replace"))
        used = {s for r in entry["reactions"] for s in r["species"]}
        entry["projectSpeciesData"] = sorted(used & set(ini["species"]))
        entry.update(classify(used, None if selected is None else set(selected), database, set(ini["species"])))
        files.append(entry)

    return emit(
        {
            "status": "ok",
            "revision": revision,
            "cfg": cfg,
            "speciesDatabase": database_info,
            "speciesDataIni": {k: v for k, v in ini.items() if k != "species"},
            "unsupportedChecks": UNSUPPORTED_CHECKS,
            "files": files,
        },
        0,
    )


if __name__ == "__main__":
    sys.exit(main())
