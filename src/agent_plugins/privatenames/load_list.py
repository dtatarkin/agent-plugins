import os
import re
import warnings
from pathlib import Path

from agent_plugins.privatenames.consts import FALLBACK_DISPLAY, VARIABLE
from agent_plugins.privatenames.decode import decode
from agent_plugins.privatenames.errors import NoUsableList
from agent_plugins.privatenames.readable_file import readable_file

_BLANK = re.compile(r"[ \t\n\r\f\v]*")


def load_list() -> re.Pattern[str]:
    """The list's patterns, combined into one expression.

    Raises `NoUsableList` when there is no list to read, it holds no pattern,
    or a pattern is invalid or POSIX-only; a message names the line, never its
    text, because the pattern is itself a private name.
    """
    # The variable, when set, is the only source: a mis-set variable must not
    # silently fall through to another list.
    named = os.environ.get(VARIABLE, "")
    if named:
        path = Path(named)
        if not readable_file(path):
            raise NoUsableList(f"{VARIABLE} names '{named}', which is not a readable file")
    else:
        path = Path.home() / ".config" / "agent-plugins" / "private-names"
        if not readable_file(path):
            raise NoUsableList(f"{VARIABLE} is unset and {FALLBACK_DISPLAY} is not a readable file")

    try:
        text = decode(path.read_bytes())
    except OSError:
        raise NoUsableList(f"the list '{path}' cannot be read") from None

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    # Drop comments and blank lines: a blank pattern would match every line.
    patterns = [
        (number, line)
        for number, line in enumerate(lines, 1)
        if not line.startswith("#") and not _BLANK.fullmatch(line)
    ]
    if not patterns:
        raise NoUsableList(f"the list '{path}' holds no pattern")

    for number, line in patterns:
        kind = _posix_only(line)
        if kind is not None:
            raise NoUsableList(
                f"the list '{path}' line {number} uses {kind}, which is POSIX-only;"
                " rewrite it as a Python regular expression"
            )
        try:
            _compile(line)
        except re.error:
            raise NoUsableList(
                f"the list '{path}' line {number} is not a valid Python regular expression"
            ) from None
    try:
        return _compile("|".join(f"(?:{line})" for _, line in patterns))
    except re.error:
        raise NoUsableList(
            f"the list '{path}' holds patterns that cannot be combined into one expression"
        ) from None


def _posix_only(pattern: str) -> str | None:
    """Name a construct POSIX ERE reads differently from Python, if any."""
    i, n = 0, len(pattern)
    while i < n:
        char = pattern[i]
        if char == "\\":
            escaped = pattern[i + 1 : i + 2]
            if escaped in ("<", ">"):
                return "a GNU word-boundary escape"
            if escaped in ("`", "'"):
                return "a GNU buffer-anchor escape"
            i += 2
        elif char == "[":
            i += 1
            if pattern[i : i + 1] == "^":
                i += 1
            if pattern[i : i + 1] == "]":
                i += 1
            while i < n and pattern[i] != "]":
                if pattern[i] == "\\":
                    i += 2
                    continue
                if pattern[i] == "[" and pattern[i + 1 : i + 2] in (":", ".", "="):
                    return "a POSIX bracket expression"
                i += 1
            i += 1
        else:
            i += 1
    return None


def _compile(pattern: str) -> re.Pattern[str]:
    # A FutureWarning about a possible nested set would only add noise.
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return re.compile(pattern)
