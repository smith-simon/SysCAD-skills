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
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape, unescape

MAX_COL, MAX_ROW = 16384, 1048576  # XFD, 1048576

# A start tag whose attribute values are quoted strings (values cannot contain '<'),
# so '>' or r='B1' inside another attribute's value is never mistaken for markup.
ATTRS = r"(?:\s+[\w:.\-]+\s*=\s*(?:\"[^\"<]*\"|'[^'<]*'))*"


class Refused(Exception):
    pass


def open_tag(name):
    return r"<%s%s\s*/?>" % (name, ATTRS)


def attr_matches(tag):
    """Attribute matches of one start tag, with offsets into `tag`; a duplicate attribute is refused."""
    off = re.match(r"<[\w:.\-]+", tag).end()
    seen = set()
    for m in re.finditer(r"\s([\w:.\-]+)\s*=\s*(\"([^\"]*)\"|'([^']*)')", tag[off:]):
        if m.group(1) in seen:
            raise Refused(f"duplicate attribute '{m.group(1)}'")
        seen.add(m.group(1))
        yield m, off


def decode(v):
    """XML-decode an attribute value (named and numeric references) for semantic comparison."""
    names = {"lt": "<", "gt": ">", "amp": "&", "quot": '"', "apos": "'"}

    def one(m):
        b = m.group(1)
        if b[0] == "#":
            try:
                return chr(int(b[2:], 16) if b[1] in "xX" else int(b[1:]))
            except (ValueError, OverflowError):
                raise Refused("invalid character reference in attribute")
        if b in names:
            return names[b]
        raise Refused(f"unsupported entity &{b}; in attribute")
    return re.sub(r"&(#[xX][0-9A-Fa-f]+|#\d+|\w+);", one, v)


def attrs(tag):
    return {m.group(1): decode(m.group(3) if m.group(3) is not None else m.group(4)) for m, _ in attr_matches(tag)}


def set_attr(tag, name, value):
    for m, off in attr_matches(tag):
        if m.group(1) == name:
            return tag[: off + m.start(2) + 1] + value + tag[off + m.end(2) - 1:]
    raise Refused(f"attribute '{name}' not found")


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


def check_utf8(data, what):
    """Only UTF-8 parts are supported; any other encoding is refused rather than risk a lossy save."""
    if data[:2] in (b"\xff\xfe", b"\xfe\xff") or data[:4] in (b"\x00\x00\xfe\xff", b"\xff\xfe\x00\x00") \
            or data[:2] in (b"<\x00", b"\x00<") or data[:1] == b"\x00":
        raise Refused(f"{what} is not UTF-8 encoded")
    m = re.match(rb"(?:\xef\xbb\xbf)?\s*<\?xml[^>]*?encoding\s*=\s*[\"']([^\"']+)", data)
    if m and m.group(1).lower() not in (b"utf-8", b"utf8"):
        raise Refused(f"{what} is not UTF-8 encoded")


def parse_part(data, what):
    check_utf8(data, what)

    class NoDtd(ET.TreeBuilder):
        def doctype(self, *_):
            raise Refused(f"{what} declares a DTD")
    parser = ET.XMLParser(target=NoDtd())
    try:
        parser.feed(data)
        return parser.close()
    except (ET.ParseError, ValueError) as e:
        raise Refused(f"{what} is not well-formed XML: {e}")


def sheet_part(z, sheet):
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    rel = "{http://schemas.openxmlformats.org/package/2006/relationships}"
    rid = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
    wb = parse_part(z.read("xl/workbook.xml"), "workbook.xml")
    rels = parse_part(z.read("xl/_rels/workbook.xml.rels"), "workbook relationships")
    if wb.tag != ns + "workbook" or rels.tag != rel + "Relationships":
        raise Refused("workbook or relationships root element not recognised")
    lists = [e for e in wb if e.tag == ns + "sheets"]
    if len(lists) != 1:
        raise Refused("workbook sheet list not in a recognised form")
    ids = [e.get(rid) for e in lists[0] if e.tag == ns + "sheet" and e.get("name") == sheet]
    if len(ids) > 1:
        raise Refused(f"sheet name '{sheet}' is ambiguous")
    if not ids or ids[0] is None:
        raise Refused(f"sheet '{sheet}' not found")
    parts = []
    for e in rels:
        if e.tag == rel + "Relationship" and e.get("Id") == ids[0]:
            target = e.get("Target", "")
            parts.append(target[1:] if target.startswith("/") else posixpath.normpath("xl/" + target))
    if len(parts) != 1 or parts[0] not in z.namelist():
        raise Refused(f"worksheet part for '{sheet}' not found or ambiguous")
    return parts[0]

def start_tags(masked, name):
    """Every start tag of element `name`; refuse if any occurrence is not in the recognised form."""
    tags = list(re.finditer(open_tag(name), masked))
    if len(tags) != len(re.findall(r"<%s(?![\w:.\-])" % name, masked)):
        raise Refused(f"<{name}> not in a recognised form")
    return tags


def local(tag):
    return tag.rsplit("}", 1)[-1]


def parse_sheet(xml):
    """Parse the whole worksheet with expat and validate every row, cell and range structurally."""
    root = parse_part(xml.encode("utf-8"), "worksheet")
    if local(root.tag) != "worksheet":
        raise Refused("worksheet root element not recognised")
    sds = [e for e in root.iter() if local(e.tag) == "sheetData"]
    if len(sds) != 1 or sds[0] not in list(root):
        raise Refused("worksheet data not in a recognised form")
    seen, prev_row = set(), 0
    for row in sds[0]:
        r = row.get("r")
        if local(row.tag) != "row" or not r or not r.isdigit() or int(r) <= prev_row:
            raise Refused("rows are missing a number or are not in strictly ascending order")
        prev_row, prev_col = int(r), 0
        for c in row:
            ref = c.get("r")
            m = re.fullmatch(r"([A-Z]+)([1-9]\d*)", ref or "")
            if local(c.tag) != "c" or not m or m.group(2) != r:
                raise Refused("cell without a recognised reference in its row")
            if col_index(ref) <= prev_col or ref in seen:
                raise Refused("cells are duplicated or not in strictly ascending order")
            prev_col = col_index(ref)
            seen.add(ref)
            parse_ref(ref)
    for f in (e for e in sds[0].iter() if local(e.tag) == "f"):
        if f.get("t") in ("array", "dataTable"):
            parse_ref(f.get("ref"))
    return root, sds[0]


def sig(el):
    return (local(el.tag), tuple(sorted(el.attrib.items())), el.text, el.tail, tuple(sig(c) for c in el))


def verify_edit(before, after, cell, value):
    """The edited worksheet must equal the original except for the target cell and the dimension ref."""
    row_no = re.search(r"\d+", cell).group(0)

    def rest(root, sd):
        out = []
        for e in root:
            if e is sd:
                for row in e:
                    out.append((local(row.tag), tuple(sorted(row.attrib.items())) if row.get("r") != row_no else None,
                                tuple(sig(c) for c in row if c.get("r") != cell) if row.get("r") == row_no else sig(row)))
            elif local(e.tag) == "dimension":
                out.append(("dimension", tuple(sorted((k, v) for k, v in e.attrib.items() if k != "ref"))))
            else:
                out.append(sig(e))
        return out

    old, new = rest(*before), rest(*after)
    old = [x for x in old if not (x[0] == "row" and x[2] == ())]
    new = [x for x in new if not (x[0] == "row" and x[2] == ())]
    if old != new:
        raise Refused("edit would change content other than the target cell")
    cells = [c for row in after[1] for c in row if c.get("r") == cell]
    texts = ["".join(t.text or "" for t in c.iter() if local(t.tag) == "t") for c in cells]
    if len(cells) != 1 or cells[0].get("t") != "inlineStr" or texts != [value]:
        raise Refused("edited cell could not be verified")


def edit_sheet(xml, cell, value):
    before = parse_sheet(xml)
    out = edit_sheet_text(xml, cell, value)
    verify_edit(before, parse_sheet(out), cell, value)
    return out


def edit_sheet_text(xml, cell, value):
    if re.search("[^\t\n\r\u0020-\ud7ff\ue000-\ufffd\U00010000-\U0010ffff]", value):
        raise Refused("value contains characters that are not valid in XML text")
    if len(value.encode("utf-16-le")) // 2 > 32767 or value.count("\n") > 253:
        raise Refused("value exceeds Excel's cell limits (32,767 characters, 253 line feeds)")
    col, row_no = col_index(cell), int(re.search(r"\d+", cell).group(0))
    text = escape(value, {"\r": "&#13;"})
    space = ' xml:space="preserve"' if re.search(r"^\s|\s$|[\t\n]", value) else ""
    inline = ' t="inlineStr"><is><t%s>%s</t></is></c>' % (space, text)

    def new_cell():
        return '<c r="%s"%s' % (cell, inline)

    m = mask(xml)
    if re.search(r"<[\w.\-]+:(?:sheetData|row|c|f|mergeCell|dimension)(?![\w:.\-])", m):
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

    for f in start_tags(mbody, "f"):
        if attr(f.group(0), "t") in ("array", "dataTable"):
            c1, r1, c2, r2 = parse_ref(attr(f.group(0), "ref"))
            if c1 <= col <= c2 and r1 <= row_no <= r2:
                raise Refused(f"cell {cell} is inside an array or data-table formula range")

    new_body = body + '<row r="%d">%s</row>' % (row_no, new_cell())
    prev = 0
    for rm in rows:
        r = attr(re.match(open_tag("row"), mbody[rm.start():]).group(0), "r")
        if not r or not r.isdigit() or int(r) <= prev:
            raise Refused("rows are missing a number or are not in strictly ascending order")
        prev = int(r)
    for rm in rows:
        n = int(attr(re.match(open_tag("row"), mbody[rm.start():]).group(0), "r"))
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
            tag = set_attr(xml[dims[0].start():dims[0].end()], "ref", ref)
            out = out[: dims[0].start()] + tag + out[dims[0].end():]
    return out


def edit_row(row, mrow, cell, new_cell, inline):
    opening = re.match(open_tag("row"), mrow)
    if opening.group(0).endswith("/>"):
        return row[: opening.end() - 2].rstrip() + ">" + new_cell() + "</row>"
    head_end = opening.end()
    inner_end = len(row) - len("</row>")
    minner = mrow[head_end:inner_end]
    row_no = attr(opening.group(0), "r")
    cells, prev = [], 0
    for cm in children(minner, r"<c%s\s*/>|<c%s\s*>.*?</c>" % (ATTRS, ATTRS), "row cells"):
        s, e = head_end + cm.start(), head_end + cm.end()
        copen = re.match(open_tag("c"), mrow[s:e]).group(0)
        ref = attr(copen, "r")
        if ref is None or not re.fullmatch(r"[A-Z]+[1-9]\d*", ref) or ref.lstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ") != row_no:
            raise Refused("cell without a recognised reference in its row")
        if col_index(ref) <= prev:
            raise Refused("cells are not in strictly ascending order")
        prev = col_index(ref)
        cells.append((s, e, copen, ref))
    for s, e, copen, ref in cells:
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
    if len(args.cell) > 10 or not re.fullmatch(r"[A-Z]+[1-9]\d*", args.cell) or col_index(args.cell) > MAX_COL \
            or int(re.search(r"\d+", args.cell).group(0)) > MAX_ROW:
        raise Refused("cell must be a valid address between A1 and XFD1048576")
    if not zipfile.is_zipfile(path) or path.lower().endswith(".xlsb"):
        raise Refused("not an Open XML workbook (binary or encrypted formats cannot be edited without loss)")
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        if len(set(names)) != len(names):
            raise Refused("workbook has duplicate ZIP part names")
        if any(n.startswith("_xmlsignatures/") for n in names):
            raise Refused("workbook is digitally signed; editing would invalidate the signature")
        part = sheet_part(z, args.sheet)
        raw = z.read(part)
        check_utf8(raw, "worksheet")
        try:
            sheet_xml = raw.decode("utf-8")
        except UnicodeDecodeError:
            raise Refused("worksheet is not valid UTF-8")
        new_sheet = edit_sheet(sheet_xml, args.cell, args.value).encode("utf-8")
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
