from agent_plugins.privatenames.consts import MODE_GITLINK, MODE_LINK, MODE_TREE
from agent_plugins.privatenames.decode import decode
from agent_plugins.privatenames.git import git
from agent_plugins.privatenames.objects import Objects
from agent_plugins.privatenames.report import Report
from agent_plugins.privatenames.types import Entry, Findings, Scan


class History:
    """The history mode: every reachable commit's tree, identities and message,
    every ref name and every annotated tag message.
    """

    def __init__(self, report: Report) -> None:
        self.report = report
        self.objects = Objects()
        object_format = git("rev-parse", "--show-object-format", what="git rev-parse").strip()
        self.hash_bytes = 32 if object_format == b"sha256" else 20
        # Every cache is keyed by object id: a blob or tree shared by many
        # commits is read and matched once.
        self.subtrees: dict[str, list[Entry]] = {}
        self.blob_scans: dict[str, Scan] = {}
        self.tree_lines: dict[str, Findings] = {}

    def flatten(self, tree: str) -> list[Entry]:
        """The recursive listing of TREE, in `git ls-tree -r` order."""
        cached = self.subtrees.get(tree)
        if cached is not None:
            return cached
        data = self.objects.read(tree, "tree")
        entries: list[Entry] = []
        pos = 0
        while pos < len(data):
            space = data.index(b" ", pos)
            nul = data.index(b"\0", space)
            mode = data[pos:space].decode()
            name = decode(data[space + 1 : nul])
            oid = data[nul + 1 : nul + 1 + self.hash_bytes].hex()
            pos = nul + 1 + self.hash_bytes
            if mode == MODE_TREE:
                entries.extend(Entry(m, f"{name}/{p}", o) for m, p, o in self.flatten(oid))
            else:
                entries.append(Entry(mode, name, oid))
        self.subtrees[tree] = entries
        return entries

    def blob(self, oid: str) -> Scan:
        cached = self.blob_scans.get(oid)
        if cached is None:
            cached = self.report.scan(self.objects.text(oid))
            self.blob_scans[oid] = cached
        return cached

    def tree(self, tree: str) -> Findings:
        """A tree's findings without the commit prefix: content, paths, links."""
        cached = self.tree_lines.get(tree)
        if cached is not None:
            return cached
        entries = self.flatten(tree)
        hit = False
        lines: list[str] = []
        for mode, path, oid in entries:
            if mode in (MODE_LINK, MODE_GITLINK):
                continue
            scan = self.blob(oid)
            hit = hit or scan.matched
            lines.extend(f"{path}:{n}: {m}" for n, m in scan.hits)
        for _, path, _ in entries:
            scan = self.report.scan(path)
            hit = hit or scan.matched
            lines.extend(f"{path}: path matches: {m}" for _, m in scan.hits)
        for mode, path, oid in entries:
            if mode == MODE_LINK:
                scan = self.blob(oid)
                hit = hit or scan.matched
                lines.extend(f"{path}: link target matches: {m}" for _, m in scan.hits)
        findings = Findings(hit, lines)
        self.tree_lines[tree] = findings
        return findings

    def run(self) -> None:
        report = self.report
        # One walk for every commit: id, tree, then the block the identities
        # and message are matched in, numbered from its "author" line.
        log = git(
            "log",
            "--all",
            "-z",
            "--format=tformat:%H %T%nauthor %an <%ae>%ncommitter %cn <%ce>%n%B",
            what="git log",
        )
        for record in log.split(b"\0"):
            if not record:
                continue
            head, _, block = decode(record).partition("\n")
            commit, _, tree = head.partition(" ")
            findings = self.tree(tree)
            report.note(
                Scan(findings.matched, []), (f"{commit}: {line}" for line in findings.lines)
            )
            report.lines(f"{commit}: identity and message line ", block)

        refs = decode(git("for-each-ref", "--format=%(refname)", what="git for-each-ref"))
        report.paths("ref ", refs.splitlines())

        tags = decode(
            git(
                "for-each-ref",
                "refs/tags",
                "--format=%(if:equals=tag)%(objecttype)%(then)%(refname)%(end)",
                what="git for-each-ref",
            )
        )
        for tag in tags.splitlines():
            if tag:
                report.lines(f"{tag}: tag object line ", decode(self.objects.read(tag, "tag")))
        self.objects.close()
