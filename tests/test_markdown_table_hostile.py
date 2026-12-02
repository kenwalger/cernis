"""Hostile content in the Markdown report's per-target tables (``_cell``, ``_table``).

Each value comes from a page: a robots.txt rule (the site's robots.txt) and a
link (the article). Each must stay inside its cell, keep the table's column
count, and read as text, never as Markdown or HTML. Every finding is
synthetic, built directly.
"""

import pytest

from cernis.model import Actor, Evidence, Finding, Status
from cernis.report.layout import LINKS_TABLE, ROBOTS_TABLE, TargetTable
from cernis.report.markdown import _table

PAGE = "https://blog.example.com/a-post/"

HOSTILE = {
    "pipe": "a|b | c\\|d",
    "newline and carriage return": "line one\nline two\r\nline three\rend",
    "backtick": "`code` and ``two``",
    "html tag": "<img src=x onerror=alert(1)>",
    "markdown link": "[text](javascript:alert(1))",
    "leading hash": "# not a heading",
    "leading dash": "- not a list item",
}
"""Each hostile value, by what it tries."""

ACTIVE = set("\\`*<>[]|")
"""Characters that must never stand unescaped in a cell: Markdown and HTML punctuation
the report escapes, and the table's own separator."""


def robots_finding(rule: str) -> Finding:
    """Build a crawler's finding whose deciding rule came from a hostile robots.txt.

    :param rule: The rule, as the site's robots.txt wrote it.
    :return: The finding.
    """
    return Finding(
        id="f-001",
        check_id="epi.robots.access",
        check_version="2",
        status=Status.OBSERVED,
        actor=Actor.PLATFORM,
        subject_url=PAGE,
        summary="robots.txt allows GPTBot (OpenAI) to fetch this page: a group names GPTBot.",
        target="GPTBot",
        evidence=(
            Evidence(
                receipt_id="r-001",
                location="https://blog.example.com/robots.txt, group for GPTBot",
                observed=rule,
            ),
        ),
    )


def link_finding(tail: str) -> Finding:
    """Build one link's finding, the link ending in a hostile value.

    :param tail: What the article's link ends with.
    :return: The finding.
    """
    url = f"https://blog.example.com/{tail}"
    return Finding(
        id="f-002",
        check_id="epi.links.resolve",
        check_version="4",
        status=Status.OBSERVED,
        actor=Actor.AUTHOR,
        subject_url=PAGE,
        summary=f"The link {url} answers 200.",
        target=url,
        evidence=(Evidence(receipt_id="r-002", location="HTTP status", observed="200"),),
    )


def cells(row: str) -> list[str]:
    """Split a table row into cells, as a GFM table does: a backslash escapes the next character.

    :param row: The row, ``| a | b |``.
    :return: The cells' raw text, trimmed.
    """
    found: list[str] = []
    current = ""
    escaped = False
    for char in row.strip()[1:]:
        if escaped:
            current += char
            escaped = False
        elif char == "\\":
            current += char
            escaped = True
        elif char == "|":
            found.append(current.strip())
            current = ""
        else:
            current += char
    return found


def unescaped(cell: str) -> str:
    """Read a cell as Markdown shows it: each backslash escape becomes its character.

    :param cell: The raw cell.
    :return: The text shown.
    """
    shown, escaped = "", False
    for char in cell:
        if escaped:
            shown, escaped = shown + char, False
        elif char == "\\":
            escaped = True
        else:
            shown += char
    return shown


def bare_active(cell: str) -> list[str]:
    """List the active characters in a cell that no backslash escapes.

    :param cell: The raw cell.
    :return: Each such character.
    """
    bare, escaped = [], False
    for char in cell:
        if escaped:
            escaped = False
        elif char == "\\":
            escaped = True
        elif char in ACTIVE:
            bare.append(char)
    return bare


def the_row(table: TargetTable, finding: Finding) -> str:
    """Render a one-row table and return its row.

    :param table: The table.
    :param finding: The finding.
    :return: The data row.
    """
    lines = _table(table, [finding])
    header = "| " + " | ".join((*table.columns, "Finding")) + " |"
    rows = lines[lines.index(header) + 2 :]
    assert len(rows) == 1, rows
    return rows[0]


@pytest.mark.parametrize("value", list(HOSTILE.values()), ids=list(HOSTILE))
def test_a_hostile_robots_rule_stays_one_cell_of_text(value: str) -> None:
    """The rule column holds the value, as text; the row keeps its six columns."""
    row = the_row(ROBOTS_TABLE, robots_finding(value))
    found = cells(row)

    assert "\n" not in row
    assert "\r" not in row
    assert row.startswith("| ")
    assert len(found) == len(ROBOTS_TABLE.columns) + 1
    rule = found[ROBOTS_TABLE.columns.index("Rule")]
    assert unescaped(rule) == " ".join(value.split())
    assert bare_active(rule) == []
    assert found[-1] == "f-001"


@pytest.mark.parametrize("value", list(HOSTILE.values()), ids=list(HOSTILE))
def test_a_hostile_link_stays_one_cell_of_text(value: str) -> None:
    """The link column holds the link, as text; the row keeps its four columns."""
    finding = link_finding(value)
    row = the_row(LINKS_TABLE, finding)
    found = cells(row)

    assert "\n" not in row
    assert "\r" not in row
    assert row.startswith("| ")
    assert len(found) == len(LINKS_TABLE.columns) + 1
    assert unescaped(found[0]) == " ".join(finding.target.split())
    assert bare_active(found[0]) == []
    assert found[-1] == "f-002"


def test_the_scanner_sees_an_unescaped_pipe() -> None:
    """The test's own splitter is not lenient: a bare pipe makes an extra cell."""
    assert len(cells("| a | b|c | d |")) == 4
    assert len(cells("| a | b\\|c | d |")) == 3
    assert bare_active("b|c") == ["|"]
