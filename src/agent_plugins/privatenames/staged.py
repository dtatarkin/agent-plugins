from collections.abc import Sequence

from agent_plugins.privatenames.consts import MODE_GITLINK, MODE_LINK
from agent_plugins.privatenames.decode import decode
from agent_plugins.privatenames.git import git
from agent_plugins.privatenames.objects import Objects
from agent_plugins.privatenames.report import Report
from agent_plugins.privatenames.types import Entry


def staged(report: Report, paths: Sequence[str]) -> None:
    """Match PATHS, and their content as it stands in the index."""
    if not paths:
        return
    report.paths("", paths)
    index = _entries_after_tab(
        git("--literal-pathspecs", "ls-files", "-s", "-z", "--", *paths, what="git ls-files")
    )
    objects = Objects()
    # git grep reads neither a symbolic link's blob nor a submodule; the link
    # target is matched separately, after the content.
    for mode, path, oid in index:
        if mode in (MODE_LINK, MODE_GITLINK):
            continue
        scan = report.scan(objects.text(oid))
        report.note(scan, (f"{path}:{n}: {m}" for n, m in scan.hits))
    for mode, path, oid in index:
        if mode == MODE_LINK:
            scan = report.scan(objects.text(oid))
            report.note(scan, (f"{path}: link target matches: {m}" for _, m in scan.hits))
    objects.close()


def _entries_after_tab(records: bytes) -> list[Entry]:
    """Parse NUL-separated "mode object stage TAB path" (ls-files -s) records."""
    entries: list[Entry] = []
    for record in records.split(b"\0"):
        if not record:
            continue
        meta, _, path = record.partition(b"\t")
        fields = meta.split()
        entries.append(Entry(fields[0].decode(), decode(path), fields[1].decode()))
    return entries
