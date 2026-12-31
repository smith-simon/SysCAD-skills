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


def mask(xml):
    """Blank comments, processing instructions and CDATA (same length) so only real elements are matched."""
    return re.sub(r"<!--.*?-->|<\?.*?\?>|<!\[CDATA\[.*?\]\]>", lambda m: "\x01" * len(m.group(0)), xml, flags=re.S)


def children(masked, pattern, what):
    found = list(re.finditer(pattern, masked, re.S))
    if re.sub(pattern, "", masked, flags=re.S).strip("\x01 \t\r\n"):
        raise Refused(f"{what} not in a recognised form")
    return found


def attr(tag, name):
    m = re.search(r"(?<![\w:])%s\s*=\s*(?:\"([^\"]*)\"|'([^']*)')" % re.escape(name), tag)
    return None if m is None else (m.group(1) if m.group(1) is not None else m.group(2))


def parse_ref(ref):
    m = re.fullmatch(r"([A-Z]+)(\d+)(?::([A-Z]+)(\d+))?", ref or "")
    if not m:
        raise Refused(f"cannot parse range '{ref}'")
    return (col_index(m.group(1)), int(m.group(2)),
            col_index(m.group(3) or m.group(1)), int(m.group(4) or m.group(2)))


def col_name(n):
    s = ""
    while n:
        n, rem = divmod(n - 1, 26)
        s = chr(65 + rem) + s
    return s


def sheet_part(z, sheet):
    wb = mask(z.read("xl/workbook.xml").decode("utf-8"))
    rels = mask(z.read("xl/_rels/workbook.xml.rels").decode("utf-8"))
    match = None
    for m in re.finditer(r"<sheet\b[^>]*?/>", wb):
        name, rid = attr(m.group(0), "name"), attr(m.group(0), "r:id")
        if name is not None and rid is not None and name == escape(sheet, {'"': "&quot;"}):
            match = rid
    if match is None:
        raise Refused(f"sheet '{sheet}' not found")
    for m in re.finditer(r"<Relationship\b[^>]*?/>", rels):
        if attr(m.group(0), "Id") == match:
            target = attr(m.group(0), "Target") or ""
            part = target[1:] if target.startswith("/") else posixpath.normpath("xl/" + target)
            if part in z.namelist():
                return part
    raise Refused(f"worksheet part for '{sheet}' not found")


def edit_sheet(xml, cell, value):
    if re.search("[^\t\n\r\u0020-\ud7ff\ue000-\ufffd\U00010000-\U0010ffff]", value):
        raise Refused("value contains characters that are not valid in XML text")
    col, row_no = col_index(cell), int(re.search(r"\d+", cell).group(0))
    text = escape(value, {"\r": "&#13;"})
    space = ' xml:space="preserve"' if re.search(r"^\s|\s$|[\t\n]", value) else ""
    inline = ' t="inlineStr"><is><t%s>%s</t></is></c>' % (space, text)

    def new_cell():
        return '<c r="%s"%s' % (cell, inline)

    m = mask(xml)
    sds = list(re.finditer(r"<sheetData\s*/>|<sheetData>.*?</sheetData>", m, re.S))
    if len(sds) != 1 or len(re.findall(r"<sheetData\b", m)) != 1:
        raise Refused("worksheet data not in a recognised form")
    sd = sds[0]
    for mc in re.finditer(r"<mergeCell\b[^>]*?/>", m):
        c1, r1, c2, r2 = parse_ref(attr(mc.group(0), "ref"))
        if c1 <= col <= c2 and r1 <= row_no <= r2 and (col, row_no) != (c1, r1):
            raise Refused(f"cell {cell} is inside a merged range but is not its top-left cell")
    dims = list(re.finditer(r"<dimension\b[^>]*?/>", m))
    if len(dims) > 1 or (dims and dims[0].end() > sd.start()):
        raise Refused("worksheet dimension not in a recognised form")
    start = sd.start() + len("<sheetData>") if not sd.group(0).endswith("/>") else sd.end()
    end = sd.end() - len("</sheetData>") if not sd.group(0).endswith("/>") else sd.end()
    body, mbody = xml[start:end], m[start:end]
    rows = children(mbody, r"<row\b[^>]*?(?:/>|>.*?</row>)", "worksheet rows")

    new_body = body + '<row r="%d">%s</row>' % (row_no, new_cell())
    for rm in rows:
        r = attr(mbody[rm.start():rm.end()].split(">")[0], "r")
        if not r or not r.isdigit():
            raise Refused("row without a row number")
        n = int(r)
        if n < row_no:
            continue
        if n > row_no:
            new_body = body[: rm.start()] + '<row r="%d">%s</row>' % (row_no, new_cell()) + body[rm.start():]
        else:
            new_body = body[: rm.start()] + edit_row(body[rm.start():rm.end()], mbody[rm.start():rm.end()], cell, new_cell, inline) + body[rm.end():]
        break
    out = xml[: sd.start()] + "<sheetData>" + new_body + "</sheetData>" + xml[sd.end():]
    if dims:
        c1, r1, c2, r2 = parse_ref(attr(dims[0].group(0), "ref"))
        if not (c1 <= col <= c2 and r1 <= row_no <= r2):
            c1, r1, c2, r2 = min(c1, col), min(r1, row_no), max(c2, col), max(r2, row_no)
            ref = f"{col_name(c1)}{r1}:{col_name(c2)}{r2}"
            tag = re.sub(r"((?<![\w:])ref\s*=\s*)([\"'])[^\"']*\2", lambda t: t.group(1) + t.group(2) + ref + t.group(2),
                         xml[dims[0].start():dims[0].end()])
            out = out[: dims[0].start()] + tag + out[dims[0].end():]
    return out


def edit_row(row, mrow, cell, new_cell, inline):
    if mrow.endswith("/>"):
        return row[:-2] + ">" + new_cell() + "</row>"
    head_end = mrow.index(">") + 1
    inner_end = len(row) - len("</row>")
    minner = mrow[head_end:inner_end]
    for cm in children(minner, r"<c\b[^>]*?(?:/>|>.*?</c>)", "row cells"):
        s, e = head_end + cm.start(), head_end + cm.end()
        opening = mrow[s:e].split(">")[0]
        ref = attr(opening, "r")
        if ref is None or not re.fullmatch(r"[A-Z]+\d+", ref):
            raise Refused("cell without a recognised reference")
        if ref == cell:
            if not mrow[s:e].endswith("/>") or attr(opening, "t") is not None:
                raise Refused(f"cell {cell} is not empty")
            return row[:s] + row[s:e - 2].rstrip() + inline + row[e:]
        if col_index(ref) > col_index(cell):
            return row[:s] + new_cell() + row[s:]
    return row[:inner_end] + new_cell() + row[inner_end:]

def in_git(path):
    try:
        r = subprocess.run(["git", "-C", os.path.dirname(path), "ls-files", "--error-unmatch", "--",
                            ":(literal)" + os.path.basename(path)], capture_output=True)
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
                out.comment = z.comment
                for info in z.infolist():
                    out.writestr(info, new_sheet if info.filename == part else z.read(info.filename))
            with zipfile.ZipFile(tmp) as chk, zipfile.ZipFile(path) as orig:
                if chk.testzip() or chk.namelist() != orig.namelist() or chk.comment != orig.comment or any(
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
