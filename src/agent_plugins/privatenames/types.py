from typing import NamedTuple


class Hit(NamedTuple):
    """A match found on a line."""

    line: int  # 1-based
    text: str


class Scan(NamedTuple):
    # An empty match counts towards `matched`, so a pattern that matches the
    # empty string fails the check; only the non-empty matches are shown.
    matched: bool
    hits: list[Hit]


class Entry(NamedTuple):
    """One file of a tree or the index."""

    mode: str
    path: str
    oid: str


class Findings(NamedTuple):
    """A tree's finding lines, and whether anything matched at all."""

    matched: bool
    lines: list[str]
