#!/usr/bin/env python3
"""Add a course, book or other source to the Source Links table of a subject's Master Index.

Usage: python engine/scripts/add_source_link.py            asks for each value
       python engine/scripts/add_source_link.py --url URL --folder "PATH"
       add --dry-run to see the row without writing anything

The row goes to the Google Doc first, then to the local .docx copy, which is committed and pushed.
The subject's settings (engine/subjects/) name the Google Doc and the local file.

One-time setup:
  1. pip install google-auth-oauthlib google-api-python-client python-docx
  2. In Google Cloud Console enable the Google Docs API and create an OAuth client of type "Desktop app".
  3. Save its JSON file as  ~/.ai-age-notebook/google_client.json  (never inside the repository).
The first run opens the browser: sign in with the account that owns the Master Index (Rule 95).
"""
import argparse
import copy
import subprocess
import sys
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import subject

HEADER = ["Category", "Course Name", "Course URL", "Course Location"]
TAB_TITLE = "Source Links"
ROOT = Path(__file__).resolve().parents[2]
SECRETS = Path.home() / ".ai-age-notebook"
CLIENT, TOKEN = SECRETS / "google_client.json", SECRETS / "google_token.json"
SCOPES = ["https://www.googleapis.com/auth/documents"]
TRACKING = {"couponcode", "referralcode", "fbclid", "gclid", "si", "ref", "affcode",
            "im_ref", "ranmid", "raneaid", "ransiteid", "srsltid"}
SMALL_WORDS = {"a", "an", "and", "as", "at", "by", "for", "from", "in", "of", "on", "or", "the", "to", "with"}


def rgb(red, green, blue):
    return {"color": {"rgbColor": {"red": red / 255, "green": green / 255, "blue": blue / 255}}}


INDIGO, DARK, BLUE = rgb(48, 46, 130), rgb(30, 41, 59), rgb(17, 85, 204)
BORDER, WHITE, ZEBRA = rgb(203, 213, 225), rgb(255, 255, 255), rgb(242, 245, 250)


# ------------------------------------------------------------------ inputs
def clean_url(text: str) -> str:
    """The page address without tracking parts. Empty is allowed (a book may have none)."""
    text = text.strip().strip('"')
    if not text:
        return ""
    parts = urlsplit(text)
    if parts.scheme not in ("http", "https") or "." not in parts.netloc or "@" in parts.netloc or " " in text:
        raise ValueError(f"Not a web address: {text}")
    if parts.netloc.lower() in ("drive.google.com", "docs.google.com"):
        raise ValueError("A Drive or Docs share link is never saved: the repository is public.")
    query = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
             if not k.lower().startswith("utm_") and k.lower() not in TRACKING]
    return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(query), ""))


def name_from_url(url: str) -> str:
    """A first guess at the course name. Udemy blocks automated reading, so the user confirms it."""
    pieces = [p for p in urlsplit(url).path.split("/") if p]
    words = pieces[-1].replace("_", "-").split("-") if pieces else []
    return " ".join(w if i and w in SMALL_WORDS else w[:1].upper() + w[1:] for i, w in enumerate(words) if w)


def drive_location(path: str) -> str:
    """The folder starting from 'My Drive', whatever drive letter or folder comes before it."""
    text = path.strip().lstrip("@").strip().strip("\"'").strip()
    if text.lower().startswith(("http://", "https://")):
        raise ValueError("Give the folder path, never a share link.")
    pieces = [p for p in text.replace("\\", "/").split("/") if p]
    if "My Drive" not in pieces:
        raise ValueError("The folder must be inside 'My Drive'.")
    location = "/".join(pieces[pieces.index("My Drive"):])
    if "@" in location:
        raise ValueError("The folder path holds '@': an email address must not be published.")
    return location


def category_from(location: str) -> str:
    pieces = location.split("/")
    return pieces[-2] if len(pieces) > 2 else ""


def has_row(rows: list[list[str]], values: list[str]) -> bool:
    """The same source: same address, or same folder."""
    url, place = values[2].rstrip("/").lower(), values[3].lower()
    return any((url and r[2].rstrip("/").lower() == url) or (place and r[3].lower() == place) for r in rows[1:])


# ------------------------------------------------------------------ Google Doc
def all_tabs(tabs):
    for tab in tabs:
        yield tab
        yield from all_tabs(tab.get("childTabs", []))


def table_texts(table: dict) -> list[list[str]]:
    return [["".join(e.get("textRun", {}).get("content", "")
                     for part in cell["content"] for e in part["paragraph"]["elements"]).strip()
             for cell in row["tableCells"]] for row in table["table"]["tableRows"]]


def find_table(doc: dict) -> tuple[str, dict]:
    for tab in all_tabs(doc.get("tabs", [])):
        if tab["tabProperties"].get("title") != TAB_TITLE:
            continue
        for element in tab["documentTab"]["body"]["content"]:
            if "table" in element:
                if table_texts(element)[0] != HEADER:
                    raise RuntimeError(f"The table's columns are not {HEADER}. Nothing was written.")
                return tab["tabProperties"]["tabId"], element
    raise RuntimeError(f"No table on a tab named '{TAB_TITLE}'. Nothing was written.")


def add_row_request(tab_id: str, table: dict) -> dict | None:
    """A request for a new last row, or None when the last row is still empty."""
    rows = table_texts(table)
    if len(rows) > 1 and not any(rows[-1]):
        return None
    return {"insertTableRow": {"insertBelow": True, "tableCellLocation": {
        "tableStartLocation": {"index": table["startIndex"], "tabId": tab_id},
        "rowIndex": len(rows) - 1, "columnIndex": 0}}}


def fill_row_requests(tab_id: str, table: dict, values: list[str]) -> list[dict]:
    """Style and fill the last row. Cells are written last to first, so earlier positions do not move."""
    rows = table["table"]["tableRows"]
    edge = {"color": BORDER, "width": {"magnitude": 0.5, "unit": "PT"}, "dashStyle": "SOLID"}
    cell_style = {"contentAlignment": "MIDDLE", "backgroundColor": ZEBRA if (len(rows) - 1) % 2 == 0 else WHITE}
    for side, size in (("Top", 5), ("Bottom", 5), ("Left", 8), ("Right", 8)):
        cell_style["padding" + side] = {"magnitude": size, "unit": "PT"}
        cell_style["border" + side] = edge
    requests = [{"updateTableCellStyle": {
        "tableRange": {"tableCellLocation": {"tableStartLocation": {"index": table["startIndex"], "tabId": tab_id},
                                             "rowIndex": len(rows) - 1, "columnIndex": 0},
                       "rowSpan": 1, "columnSpan": len(HEADER)},
        "tableCellStyle": cell_style, "fields": ",".join(cell_style)}}]
    for column in reversed(range(len(HEADER))):
        text = values[column]
        if not text:
            continue
        start = rows[-1]["tableCells"][column]["content"][0]["startIndex"]
        style = {"bold": column == 0, "underline": False, "fontSize": {"magnitude": 10, "unit": "PT"},
                 "foregroundColor": INDIGO if column == 0 else DARK}
        if column == 2:
            style.update(underline=True, foregroundColor=BLUE, link={"url": text})
        end = start + len(text.encode("utf-16-le")) // 2
        requests.append({"insertText": {"location": {"index": start, "tabId": tab_id}, "text": text}})
        requests.append({"updateTextStyle": {"range": {"startIndex": start, "endIndex": end, "tabId": tab_id},
                                             "textStyle": style, "fields": ",".join(style)}})
    return requests


def docs_service():
    try:
        from google.auth.exceptions import RefreshError
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
    except ImportError as missing:
        raise SystemExit(f"A library is missing ({missing.name}). Run:\n"
                         "  pip install google-auth-oauthlib google-api-python-client")
    creds = Credentials.from_authorized_user_file(TOKEN, SCOPES) if TOKEN.exists() else None
    if creds and not creds.valid and creds.refresh_token:
        try:
            creds.refresh(Request())
        except RefreshError:
            creds = None  # an app in "testing" mode loses its sign-in after 7 days
    if not creds or not creds.valid:
        if not CLIENT.exists():
            raise SystemExit(f"One-time setup is not done. Missing file: {CLIENT}\n\n{__doc__}")
        creds = InstalledAppFlow.from_client_secrets_file(CLIENT, SCOPES).run_local_server(port=0)
    SECRETS.mkdir(exist_ok=True)
    TOKEN.write_text(creds.to_json(), encoding="utf-8")
    return build("docs", "v1", credentials=creds, cache_discovery=False)


def add_cloud_row(doc_id: str, values: list[str]) -> bool:
    documents = docs_service().documents()
    read = lambda: documents.get(documentId=doc_id, includeTabsContent=True).execute()

    def write(doc, requests):
        body = {"requests": requests, "writeControl": {"requiredRevisionId": doc["revisionId"]}}
        documents.batchUpdate(documentId=doc_id, body=body).execute()

    doc = read()
    tab_id, table = find_table(doc)
    if has_row(table_texts(table), values):
        return False
    request = add_row_request(tab_id, table)
    if request:
        write(doc, [request])
        doc = read()
        tab_id, table = find_table(doc)
    write(doc, fill_row_requests(tab_id, table, values))
    return True


# ------------------------------------------------------------------ local copy
def add_local_row(path: Path, values: list[str]) -> bool:
    from docx import Document
    from docx.opc.constants import RELATIONSHIP_TYPE
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    document = Document(path)
    table = next((t for t in document.tables if [c.text.strip() for c in t.rows[0].cells] == HEADER), None)
    if table is None:
        raise RuntimeError(f"No Source Links table in {path.name}. The local copy was not changed.")
    rows = [[c.text.strip() for c in r.cells] for r in table.rows]
    if has_row(rows, values):
        return False
    if len(rows) > 1 and not any(rows[-1]):
        row = table.rows[-1]
    elif len(rows) > 1:
        table._tbl.append(copy.deepcopy(table.rows[-1]._tr))
        row = table.rows[-1]
    else:
        row = table.add_row()
    for column, (cell, text) in enumerate(zip(row.cells, values)):
        paragraph = cell.paragraphs[0]._p
        look = next(iter(paragraph.iter(qn("w:rPr"))), None)
        for child in list(paragraph):
            if child.tag != qn("w:pPr"):
                paragraph.remove(child)
        run = OxmlElement("w:r")
        if look is not None:
            run.append(copy.deepcopy(look))
        words = OxmlElement("w:t")
        words.text = text
        run.append(words)
        if column == 2 and text:
            link = OxmlElement("w:hyperlink")
            link.set(qn("r:id"), document.part.relate_to(text, RELATIONSHIP_TYPE.HYPERLINK, is_external=True))
            link.append(run)
            paragraph.append(link)
        else:
            paragraph.append(run)
        for shade in cell._tc.iter(qn("w:shd")):
            shade.set(qn("w:fill"), "F2F5FA" if (len(table.rows) - 1) % 2 == 0 else "FFFFFF")
    document.save(path)
    return True


# ------------------------------------------------------------------ run
def progress(done: int, total: int, label: str) -> None:
    bar = "#" * (20 * done // total)
    print(f"[{bar:-<20}] {100 * done // total}% ({done}/{total}) {label}", flush=True)


def publish(path: Path, name: str) -> None:
    """Commit and push the local index only. The auto-push watcher may have done it already."""
    git = lambda *args: subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True,
                                       encoding="utf-8", errors="replace")
    file = path.relative_to(ROOT).as_posix()
    git("add", "--", file)
    if git("diff", "--cached", "--quiet", "--", file).returncode:
        git("commit", "-m", f"Add source link: {name}", "--", file)
    for step in (("pull", "--rebase", "--autostash", "origin", "main"), ("push", "origin", "main")):
        result = git(*step)
        if result.returncode:
            print(f"Git {step[0]} failed, the row is saved but not on GitHub yet:\n{result.stderr.strip()}")
            return


def ask(label: str, given: str | None, convert, default: str = "") -> str:
    """The value from the command line, or asked until it is acceptable."""
    while True:
        answer = given if given is not None else input(f"{label}{f' [{default}]' if default else ''}: ")
        try:
            return convert(answer.strip() or default)
        except ValueError as problem:
            if given is not None:
                raise SystemExit(str(problem))
            print(f"  {problem}")


def required(text: str) -> str:
    if not text:
        raise ValueError("This value is needed.")
    if "@" in text:
        raise ValueError("No email addresses: the repository is public.")
    return text


def main() -> None:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Add a source to a Master Index's Source Links table.")
    parser.add_argument("--subject", help=f"one of: {', '.join(subject.keys())}")
    parser.add_argument("--url")
    parser.add_argument("--folder", help="the folder in Google Drive, containing 'My Drive'")
    parser.add_argument("--category")
    parser.add_argument("--name")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    def known(key: str) -> str:
        if key not in subject.keys():
            raise ValueError(f"Choose one of: {', '.join(subject.keys())}")
        return key

    key = ask(f"Subject ({', '.join(subject.keys())})", args.subject, known, subject.DEFAULT)
    settings = subject.load(key)
    if not settings.get("index_doc_id") or not settings.get("index_file"):
        raise SystemExit(f"'{key}' has no Master Index yet. Add index_doc_id and index_file to engine/subjects/{key}.json.")
    url = ask("Course URL (leave empty if there is none)", args.url, clean_url)
    location = ask("Folder in Google Drive", args.folder, drive_location)
    category = ask("Category", args.category, required, category_from(location))
    name = ask("Course name (full name from the course page)", args.name, required,
               name_from_url(url) or location.split("/")[-1])
    values = [category, name, url, location]

    print()
    for title, value in zip(HEADER, values):
        print(f"  {title:<16} {value}")
    if args.dry_run:
        print("\nDry run: nothing was written.")
        return
    if input(f"\nSave this row to the {key} Master Index? [y/N]: ").strip().lower() != "y":
        print("Nothing was written.")
        return

    path = ROOT / settings["index_file"]
    progress(0, 3, "writing the Google Doc")
    cloud = add_cloud_row(settings["index_doc_id"], values)
    progress(1, 3, "Google Doc " + ("updated" if cloud else "already had it"))
    try:
        local = add_local_row(path, values)
    except PermissionError:
        raise SystemExit(f"{path.name} is open in another program. Close it and run the same command again.")
    progress(2, 3, "local copy " + ("updated" if local else "already had it"))
    publish(path, name)
    progress(3, 3, "done")


if __name__ == "__main__":
    main()
