import re
import sys
from collections.abc import Iterable
from typing import IO

from agent_plugins.privatenames.consts import ENCODING, ERRORS
from agent_plugins.privatenames.types import Hit, Scan


class Report:
    """Matches text against the list, prints each finding, and remembers
    whether anything matched at all.
    """

    def __init__(self, patterns: re.Pattern[str]) -> None:
        self.patterns = patterns
        self.found = False
        self.out: IO[bytes] = sys.stdout.buffer

    def scan(self, text: str) -> Scan:
        """Every match on each line of TEXT, numbered from 1; a trailing newline opens no line."""
        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        hit = False
        hits: list[Hit] = []
        for number, line in enumerate(lines, 1):
            for match in self.patterns.finditer(line):
                hit = True
                if match.group():
                    hits.append(Hit(number, match.group()))
        return Scan(hit, hits)

    def emit(self, line: str) -> None:
        self.out.write(line.encode(ENCODING, ERRORS) + b"\n")

    def note(self, scan: Scan, lines: Iterable[str]) -> None:
        if scan.matched:
            self.found = True
        for line in lines:
            self.emit(line)

    def paths(self, prefix: str, paths: Iterable[str]) -> None:
        for path in paths:
            scan = self.scan(path)
            self.note(scan, (f"{prefix}{path}: path matches: {m}" for _, m in scan.hits))

    def lines(self, prefix: str, text: str) -> None:
        """Print each match as "PREFIX LINE: MATCH"."""
        scan = self.scan(text)
        self.note(scan, (f"{prefix}{n}: {m}" for n, m in scan.hits))
