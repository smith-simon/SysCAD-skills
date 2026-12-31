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
from xml.sax.saxutils import escape, unescape

MAX_COL, MAX_ROW = 16384, 1048576  # XFD, 1048576

# A start tag whose attribute values are quoted strings (values cannot contain '<'),
# so '>' or r='B1' inside another attribute's value is never mistaken for markup.
ATTRS = r"(?:\s+[\w:.\-]+\s*=\s*(?:\"[^\"<]*\"|'[^'<]*'))*"


class Refused(Exception):
    pass


def open_tag(name):
    return r"<%s%s\s*/?>" % (name, ATTRS)


def attrs(tag):
    found = {}
    for m in re.finditer(r"\s([\w:.\-]+)\s*=\s*(?:\"([^\"]*)\"|'([^']*)')", re.sub(r"^<[\w:.\-]+", "", tag)):
        if m.group(1) in found:
            raise Refused(f"duplicate attribute '{m.group(1)}'")
        found[m.group(1)] = m.group(2) if m.group(2) is not None else m.group(3)
    return found


def attr(tag, name):
    return attrs(tag).get(name)


def col_index(ref):
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group(0):
        n = n * 26 + ord(ch) - 64
    return n


def parse_ref(ref):
    m = re.fullmatch(r"([A-Z]+)([1-9]\d*)(?::([A-Z]+)([1-9]\d*))?", ref or "")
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


def mask(xml):
    """Blank comments, processing instructions and CDATA (same length) so only real elements are matched."""
    return re.sub(r"<!--.*?-->|<\?.*?\?>|<!\[CDATA\[.*?\]\]>", lambda m: "\x01" * len(m.group(0)), xml, flags=re.S)


def children(masked, pattern, what):
    found = list(re.finditer(pattern, masked, re.S))
    if re.sub(pattern, "", masked, flags=re.S).strip("\x01 \t\r\n"):
        raise Refused(f"{what} not in a recognised form")
    return found


def sheet_part(z, sheet):
    wb = mask(z.read("xl/workbook.xml").decode("utf-8"))
    rels = mask(z.read("xl/_rels/workbook.xml.rels").decode("utf-8"))
    match = None
    for m in re.finditer(open_tag("sheet"), wb):
        a = attrs(m.group(0))
        name = unescape(a.get("name", ""), {"&quot;": '"', "&apos;": "'"})
        if "r:id" in a and name == sheet:
            match = a["r:id"]
    if match is None:
        raise Refused(f"sheet '{sheet}' not found")
    for m in re.finditer(open_tag("Relationship"), rels):
        a = attrs(m.group(0))
        if a.get("Id") == match:
            target = a.get("Target", "")
            part = target[1:] if target.startswith("/") else posixpath.normpath("xl/" + target)
            if part in z.namelist():
                return part
    raise Refused(f"worksheet part for '{sheet}' not found")


def start_tags(masked, name):
    """Every start tag of element `name`; refuse if any occurrence is not in the recognised form."""
    tags = list(re.finditer(open_tag(name), masked))
    if len(tags) != len(re.findall(r"<%s(?![\w:.\-])" % name, masked)):
        raise Refused(f"<{name}> not in a recognised form")
    return tags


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
    if re.search(r"<[\w.\-]+:(?:sheetData|row|c|mergeCell|dimension)(?![\w:.\-])", m):
        raise Refused("namespace-prefixed worksheet elements are not supported")
    sds = list(re.finditer(r"<sheetData\s*/>|<sheetData\s*>.*?</sheetData>", m, re.S))
    if len(sds) != 1 or len(re.findall(r"<sheetData(?![\w:.\-])", m)) != 1:
        raise Refused("worksheet data not in a recognised form")
    sd = sds[0]
    for mc in start_tags(m, "mergeCell"):
        c1, r1, c2, r2 = parse_ref(attr(mc.group(0), "ref"))
        if c1 <= col <= c2 and r1 <= row_no <= r2 and (col, row_no) != (c1, r1):
            raise Refused(f"cell {cell} is inside a merged range but is not its top-left cell")
    dims = start_tags(m, "dimension")
    if len(dims) > 1 or (dims and dims[0].end() > sd.start()):
        raise Refused("worksheet dimension not in a recognised form")
    self_closed = re.fullmatch(r"<sheetData\s*/>", sd.group(0)) is not None
    start = sd.end() if self_closed else m.index(">", sd.start()) + 1
    end = sd.end() if self_closed else sd.end() - len("</sheetData>")
    body, mbody = xml[start:end], m[start:end]
    rows = children(mbody, r"<row%s\s*/>|<row%s\s*>.*?</row>" % (ATTRS, ATTRS), "worksheet rows")

    new_body = body + '<row r="%d">%s</row>' % (row_no, new_cell())
    for rm in rows:
        r = attr(re.match(open_tag("row"), mbody[rm.start():]).group(0), "r")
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
            tag = re.sub(r"((?<![\w:])ref\s*=\s*)([\"'])[^\"'<]*\2", lambda t: t.group(1) + t.group(2) + ref + t.group(2),
                         xml[dims[0].start():dims[0].end()])
            out = out[: dims[0].start()] + tag + out[dims[0].end():]
    return out


def edit_row(row, mrow, cell, new_cell, inline):
    opening = re.match(open_tag("row"), mrow)
    if opening.group(0).endswith("/>"):
        return row[: opening.end() - 2].rstrip() + ">" + new_cell() + "</row>"
    head_end = opening.end()
    inner_end = len(row) - len("</row>")
    minner = mrow[head_end:inner_end]
    for cm in children(minner, r"<c%s\s*/>|<c%s\s*>.*?</c>" % (ATTRS, ATTRS), "row cells"):
        s, e = head_end + cm.start(), head_end + cm.end()
        copen = re.match(open_tag("c"), mrow[s:e]).group(0)
        ref = attr(copen, "r")
        if ref is None or not re.fullmatch(r"[A-Z]+[1-9]\d*", ref):
            raise Refused("cell without a recognised reference")
        if ref == cell:
            if not copen.endswith("/>") or mrow[s:e] != copen or attr(copen, "t") is not None:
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
    if not re.fullmatch(r"[A-Z]+[1-9]\d*", args.cell) or col_index(args.cell) > MAX_COL \
            or int(re.search(r"\d+", args.cell).group(0)) > MAX_ROW:
        raise Refused("cell must be a valid address between A1 and XFD1048576")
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
