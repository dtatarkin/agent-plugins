from pathlib import Path

from agent_plugins.privatenames.consts import SCISSORS
from agent_plugins.privatenames.decode import decode
from agent_plugins.privatenames.errors import GuardCannotRun
from agent_plugins.privatenames.readable_file import readable_file
from agent_plugins.privatenames.report import Report


def message(report: Report, file: str) -> None:
    """Match the commit message in FILE as git will keep it."""
    path = Path(file)
    if not readable_file(path):
        raise GuardCannotRun(f"cannot read the commit message file '{file}'")
    try:
        text = decode(path.read_bytes())
    except OSError:
        raise GuardCannotRun("cannot read the commit message") from None
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    # Keep what git keeps: stop at the scissors line, drop '#' comment lines.
    # Each kept line is matched alone and reported under its original number.
    for number, line in enumerate(lines, 1):
        if line == SCISSORS:
            break
        if line.startswith("#"):
            continue
        scan = report.scan(line)
        report.note(scan, (f"commit message:{number}: {m}" for _, m in scan.hits))
