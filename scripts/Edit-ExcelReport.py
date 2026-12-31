#!/usr/bin/env python3
"""Write one tag string into an empty cell of an Excel report workbook.

Only the target worksheet part is rewritten; every other package part (macros,
styles, charts, formulas elsewhere) is copied unchanged. The workbook is
refused, and left untouched, when that cannot be guaranteed. Standard library
only. Exit 0 = edited, 2 = refused.
"""
import argparse
import datetime
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from xml.sax.saxutils import escape


class Refused(Exception):
    pass


def col_index(ref):
    letters = re.match(r"[A-Z]+", ref).group(0)
    n = 0
    for ch in letters:
        n = n * 26 + ord(ch) - 64
    return n


def sheet_part(z, sheet):
    wb = z.read("xl/workbook.xml").decode("utf-8")
    rels = z.read("xl/_rels/workbook.xml.rels").decode("utf-8")
    match = None
    for m in re.finditer(r"<sheet\b[^>]*?/>", wb):
        name = re.search(r'\bname="([^"]*)"', m.group(0))
        rid = re.search(r'\br:id="([^"]*)"', m.group(0))
        if name and rid and name.group(1) == escape(sheet, {'"': "&quot;"}):
            match = rid.group(1)
    if match is None:
        raise Refused(f"sheet '{sheet}' not found")
    for m in re.finditer(r"<Relationship\b[^>]*?/>", rels):
        if re.search(r'\bId="%s"' % re.escape(match), m.group(0)):
            target = re.search(r'\bTarget="([^"]*)"', m.group(0)).group(1)
            part = target[1:] if target.startswith("/") else posixpath.normpath("xl/" + target)
            if part in z.namelist():
                return part
    raise Refused(f"worksheet part for '{sheet}' not found")


def edit_sheet(xml, cell, value):
    row_no = int(re.search(r"\d+", cell).group(0))
    def new_cell(attrs=""):
        text = escape(value)
        space = ' xml:space="preserve"' if text != text.strip() else ""
        return '<c r="%s"%s t="inlineStr"><is><t%s>%s</t></is></c>' % (cell, attrs, space, text)

    sd = re.search(r"<sheetData\s*/>|<sheetData>(.*?)</sheetData>", xml, re.S)
    if not sd:
        raise Refused("worksheet data not in a recognised form")
    body = sd.group(1) or ""
    rows = list(re.finditer(r"<row\b[^>]*?(?:/>|>.*?</row>)", body, re.S))
    if "".join(m.group(0) for m in rows) != body:
        raise Refused("worksheet rows not in a recognised form")

    new_body = None
    for i, m in enumerate(rows):
        r = re.search(r'\br="(\d+)"', m.group(0).split(">")[0])
        if not r:
            raise Refused("row without a row number")
        n = int(r.group(1))
        if n < row_no:
            continue
        if n > row_no:
            new_body = body[: m.start()] + '<row r="%d">%s</row>' % (row_no, new_cell()) + body[m.start():]
            break
        new_body = body[: m.start()] + edit_row(m.group(0), cell, new_cell) + body[m.end():]
        break
    if new_body is None:
        new_body = body + '<row r="%d">%s</row>' % (row_no, new_cell())
    return xml[: sd.start()] + "<sheetData>" + new_body + "</sheetData>" + xml[sd.end():]


def edit_row(row, cell, new_cell):
    if row.endswith("/>"):
        return row[:-2] + ">" + new_cell() + "</row>"
    head_end = row.index(">") + 1
    head, inner = row[:head_end], row[head_end:-len("</row>")]
    cells = list(re.finditer(r"<c\b[^>]*?(?:/>|>.*?</c>)", inner, re.S))
    if "".join(m.group(0) for m in cells) != inner:
        raise Refused("row cells not in a recognised form")
    for m in cells:
        opening = m.group(0).split(">")[0]
        ref = re.search(r'\br="([A-Z]+\d+)"', opening).group(1)
        if ref == cell:
            if not m.group(0).endswith("/>") or re.search(r'\bt="', opening):
                raise Refused(f"cell {cell} is not empty")
            style = re.search(r'\bs="\d+"', opening)
            return head + inner[: m.start()] + new_cell(" " + style.group(0) if style else "") + inner[m.end():] + "</row>"
        if col_index(ref) > col_index(cell):
            return head + inner[: m.start()] + new_cell() + inner[m.start():] + "</row>"
    return head + inner + new_cell() + "</row>"


def in_git(path):
    try:
        r = subprocess.run(["git", "-C", os.path.dirname(path), "ls-files", "--error-unmatch", os.path.basename(path)],
                           capture_output=True)
        return r.returncode == 0
    except OSError:
        return False


def make_backup(path):
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    n, backup = 0, f"{path}.bak-{stamp}"
    while os.path.exists(backup):
        n += 1
        backup = f"{path}.bak-{stamp}-{n}"
    shutil.copy2(path, backup)
    return backup


def run(args):
    path = os.path.abspath(args.workbook)
    if not os.path.isfile(path):
        raise Refused("workbook not found")
    if not re.fullmatch(r"[A-Z]+[1-9]\d*", args.cell):
        raise Refused("cell must look like B7")
    if not zipfile.is_zipfile(path) or path.lower().endswith(".xlsb"):
        raise Refused("not an Open XML workbook (binary or encrypted formats cannot be edited without loss)")
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        if any(n.startswith("_xmlsignatures/") for n in names):
            raise Refused("workbook is digitally signed; editing would invalidate the signature")
        part = sheet_part(z, args.sheet)
        new_sheet = edit_sheet(z.read(part).decode("utf-8"), args.cell, args.value).encode("utf-8")
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), suffix=".tmp")
        os.close(fd)
        try:
            with zipfile.ZipFile(tmp, "w") as out:
                for info in z.infolist():
                    out.writestr(info, new_sheet if info.filename == part else z.read(info.filename))
            with zipfile.ZipFile(tmp) as chk, zipfile.ZipFile(path) as orig:
                if chk.testzip() or chk.namelist() != orig.namelist() or any(
                        chk.read(n) != orig.read(n) for n in names if n != part):
                    raise Refused("verification of the rewritten workbook failed")
            backup = None if in_git(path) else make_backup(path)
        except BaseException:
            os.remove(tmp)
            raise
    os.replace(tmp, path)
    return {"status": "edited", "workbook": path, "sheet": args.sheet, "cell": args.cell,
            "value": args.value, "part": part, "backup": backup}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--workbook", required=True)
    p.add_argument("--sheet", required=True)
    p.add_argument("--cell", required=True)
    p.add_argument("--value", required=True)
    try:
        result, code = run(p.parse_args()), 0
    except Refused as e:
        result, code = {"status": "refused", "reason": str(e)}, 2
    except (KeyError, zipfile.BadZipFile) as e:
        result, code = {"status": "refused", "reason": f"unreadable workbook structure: {e}"}, 2
    print(json.dumps(result))
    return code


if __name__ == "__main__":
    sys.exit(main())
