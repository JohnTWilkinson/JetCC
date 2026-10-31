"""Small HTML and SQLite helpers shared by assertions."""

import sqlite3
from contextlib import closing
from html.parser import HTMLParser
from pathlib import Path

SRC = Path(__file__).resolve().parents[1]


class Document(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.links = []
        self.forms = []
        self.rows = []
        self.text = []
        self._form = None
        self._row = None
        self._cell = None
        self.feed(html)

def handle_starttag(
    self, tag: str, attrs: list[tuple[str, str | None]]
) -> None:
    attributes = dict(attrs)
    href = attributes.get("href")
    if tag == "a" and href:
        self.links.append(href)
    if tag == "form":
        self._form = {
            "action": attributes.get("action") or "",
            "method": (attributes.get("method") or "get").upper(),
            "fields": [],
        }
        self.forms.append(self._form)
        if tag in ("input", "select", "textarea") and self._form is not None:
            self._form["fields"].append(attrs)
        if tag == "tr":
            self._row = []
        if tag in ("td", "th"):
            self._cell = []

    def handle_data(self, data):
        self.text.append(data)
        if self._cell is not None:
            self._cell.append(data)

    def handle_endtag(self, tag):
        if tag == "form":
            self._form = None
        if tag in ("td", "th") and self._cell is not None:
            if self._row is not None:
                self._row.append("".join(self._cell).strip())
            self._cell = None
        if tag == "tr" and self._row is not None:
            self.rows.append(self._row)
            self._row = None


def template_document(name):
    return Document((SRC / "Templates" / name).read_text(encoding="utf-8"))


def rows(filename, query, parameters=()):
    with closing(sqlite3.connect(filename)) as connection:
        return connection.execute(query, parameters).fetchall()


def assert_rejected(response):
    assert response.status_code in (400, 401, 403, 409, 422), (
        f"Expected a controlled rejection, received {response.status_code}"
    )
