import subprocess

from agent_plugins.privatenames.consts import ENCODING, ERRORS
from agent_plugins.privatenames.decode import decode
from agent_plugins.privatenames.errors import GuardCannotRun


class Objects:
    """One `git cat-file --batch` process serving every object read."""

    def __init__(self) -> None:
        try:
            self.proc = subprocess.Popen(
                ["git", "cat-file", "--batch"],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
            )
        except OSError:
            raise GuardCannotRun("git cat-file failed (git cannot be run)") from None
        if self.proc.stdin is None or self.proc.stdout is None:
            raise GuardCannotRun("git cat-file failed (no pipes)")
        self.stdin = self.proc.stdin
        self.stdout = self.proc.stdout

    def read(self, name: str, kind: str) -> bytes:
        try:
            self.stdin.write(name.encode(ENCODING, ERRORS) + b"\n")
            self.stdin.flush()
            header = self.stdout.readline().split()
        except OSError:
            raise GuardCannotRun("git cat-file failed") from None
        if len(header) != 3 or header[1].decode() != kind:
            raise GuardCannotRun(f"git cat-file failed to read a {kind}")
        size = int(header[2])
        data = self.stdout.read(size + 1)
        if len(data) != size + 1:
            raise GuardCannotRun("git cat-file failed")
        return data[:size]

    def text(self, oid: str) -> str:
        return decode(self.read(oid, "blob"))

    def close(self) -> None:
        self.stdin.close()
        self.proc.wait()
