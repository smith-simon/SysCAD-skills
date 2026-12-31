import argparse
import csv
import json
import re
import sys
from pathlib import Path

WARNINGS = [
    "You cannot distinguish inputs from calculated values using a tag list or export alone; confirm each tag's role in SysCAD.",
    "A saved or exported value may not be the value in effect: PGM, PID, SetTagList and demand connections can override it.",
]


def emit(payload, exit_code):
    print(json.dumps(payload, indent=2))
    return exit_code


def read_tag_list(path):
    sections = {}
    current = None
    general = {}
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if line.startswith("[") and line.endswith("]"):
            name = line[1:-1]
            current = name
            if re.fullmatch(r"Value\d+", name, re.I):
                sections[name] = {}
        elif "=" in line and current is not None:
            key, value = line.split("=", 1)
            if current in sections:
                sections[current][key.strip().lower()] = value
            elif current.lower() == "general":
                general[key.strip().lower()] = value
    entries = []
    blanks = 0
    for fields in sections.values():
        if fields.get("blank") == "1":
            blanks += 1
        if fields.get("tag"):
            entries.append(
                {
                    "tag": fields["tag"],
                    "description": fields.get("desc"),
                    "ref": fields.get("ref"),
                    "format": fields.get("fmt"),
                }
            )
    declared = general.get("count")
    return {
        "kind": "tag-list",
        "path": str(path),
        "declaredCount": int(declared) if declared and declared.isdigit() else None,
        "sections": len(sections),
        "blankSlots": blanks,
        "entries": entries,
    }


def read_tag_export(path):
    with path.open(newline="", encoding="utf-8-sig", errors="replace") as handle:
        rows = list(csv.reader(handle))
    if not rows:
        return {"kind": "tag-export", "path": str(path), "layout": "empty", "cases": [], "values": []}
    header = rows[0]
    layout = "tag-value" if [h.strip().lower() for h in header[:2]] == ["tag", "value"] and len(header) == 2 else "case-columns"
    cases = ["Value"] if layout == "tag-value" else [h.strip() for h in header[1:]]
    values = []
    for row in rows[1:]:
        if not row or not row[0].strip():
            continue
        for index, case in enumerate(cases, start=1):
            values.append({"tag": row[0].strip(), "case": case, "raw": row[index] if index < len(row) else ""})
    return {"kind": "tag-export", "path": str(path), "layout": layout, "cases": cases, "values": values}


def decimals(text):
    return len(text.split(".", 1)[1].split("e")[0].split("E")[0]) if "." in text else 0


def differs(a, b):
    """True when two displayed values differ by more than display rounding."""
    try:
        x, y = float(a), float(b)
    except ValueError:
        return a.strip() != b.strip()
    places = max(min(decimals(a.strip()), decimals(b.strip())), 0)
    tolerance = max(0.5 * 10 ** -places if places else 0.0, 1e-12 * max(abs(x), abs(y)))
    return abs(x - y) > tolerance


def comparable_values(source):
    """Values keyed by (tag, case); a single-case source compares against any other single-case source."""
    if source["kind"] == "tag-list":
        return [(e["tag"], "", e["ref"]) for e in source["entries"] if e["ref"] not in (None, "")]
    single = len(source["cases"]) == 1
    return [(v["tag"], "" if single else v["case"], v["raw"]) for v in source["values"] if v["raw"] != ""]


def find_disagreements(sources):
    seen = {}
    for source in sources:
        for tag, case, raw in comparable_values(source):
            seen.setdefault((tag, case), []).append({"source": source["path"], "raw": raw})
    result = []
    for (tag, case), values in seen.items():
        if len(values) > 1 and any(differs(values[0]["raw"], v["raw"]) for v in values[1:]):
            result.append({"tag": tag, "case": case or None, "values": values})
    return sorted(result, key=lambda d: (d["tag"], d["case"] or ""))


def main():
    parser = argparse.ArgumentParser(description="Read SysCAD tag lists and tag export CSVs (read-only).")
    parser.add_argument("--tag-list", action="append", default=[], help="A .lst tag list (repeatable)")
    parser.add_argument("--tag-export", action="append", default=[], help="A tag export CSV (repeatable)")
    args = parser.parse_args()

    sources = []
    for kind, paths, reader in (("tag-list", args.tag_list, read_tag_list), ("tag-export", args.tag_export, read_tag_export)):
        for name in paths:
            path = Path(name).expanduser().resolve()
            if not path.is_file():
                return emit({"status": "unavailable", "sources": [], "error": f"File not found: {path}"}, 1)
            sources.append(reader(path))

    return emit(
        {"status": "ok", "sources": sources, "disagreements": find_disagreements(sources), "warnings": WARNINGS}, 0
    )


if __name__ == "__main__":
    sys.exit(main())
