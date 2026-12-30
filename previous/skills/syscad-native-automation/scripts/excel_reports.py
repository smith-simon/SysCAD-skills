"""Inspect a conservative, macro-free XLSX report subset without opening Excel."""

from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile


def inspect_workbook(path: Path) -> None:
    if path.suffix.casefold() != ".xlsx":
        raise ValueError("Only reviewed .xlsx report copies are supported; no XLS/XLSM macros.")
    with ZipFile(path) as archive:
        members = archive.infolist()
        names = {member.filename for member in members}
        if not {"[Content_Types].xml", "xl/workbook.xml"} <= names:
            raise ValueError("Not an XLSX workbook.")
        if len(names) != len(members) or sum(member.file_size for member in members) > 64 * 1024 * 1024:
            raise ValueError("Workbook is duplicate-entry or exceeds the inspection limit.")
        for member in members:
            name = member.filename.casefold()
            if any(token in name for token in ("vba", "macrosheet", "externallink", "embedding", "connection", "customui", "activex")):
                raise ValueError("Workbook contains macros, external data or embedded executable content.")
            if not name.endswith((".xml", ".rels")):
                continue
            root = ElementTree.fromstring(archive.read(member))
            for element in root.iter():
                tag = element.tag.rsplit("}", 1)[-1].casefold()
                text = "".join(element.itertext()).casefold()
                attributes = " ".join(element.attrib.values()).casefold()
                if tag.startswith("dde") or (tag == "f" and "|" in text and "!" in text):
                    raise ValueError("Workbook contains DDE execution content.")
                if any(token in text or token in attributes for token in (
                    "syscad_set", "processsettags", "executemacro", "macroenabled",
                    "macrosheet", "webservice(", "rtd(", "register.id(", "call(",
                )):
                    raise ValueError("Workbook contains import/macro/external execution content.")
                if element.attrib.get("TargetMode", "").casefold() == "external":
                    raise ValueError("External workbook relationships require a separate reviewed workflow.")