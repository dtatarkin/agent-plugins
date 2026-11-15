"""A throwaway clone: a small tree of rule files under `plugins/`, and the
linker's CLI built for it.

The CLI is built from a module path inside the throwaway clone, so it links
that clone's tree; nothing is copied. `HOME` and `CLAUDE_CONFIG_DIR` point at
throwaway directories, so the real rules directory is never touched.
"""

import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import pytest
from typer.testing import CliRunner

from agent_plugins.linkrules.cli import build_app
from agent_plugins.linkrules.consts import PROG

SCOPED = "---\npaths:\n  - '**/*.alpha'\n---\n\n# A scoped topic\n"
NO_FRONTMATTER = "# An unscoped topic\n"
NO_PATHS = "---\ntitle: unscoped\n---\n\n# Frontmatter without paths\n"

# The tree the fixture builds: plugin -> topic -> content.
TREE = {
    "alpha-rules": {"one": SCOPED, "two": SCOPED, "plain": NO_FRONTMATTER},
    "beta-rules": {"three": SCOPED, "titled": NO_PATHS},
}

# Where the package's modules lie in a clone, relative to its root.
PACKAGE = Path("src") / "agent_plugins" / "linkrules"


@dataclass
class Setup:
    repo: Path
    home: Path
    config: Path

    @property
    def rules(self) -> Path:
        return self.config / "rules"

    def rule_file(self, plugin: str, topic: str) -> Path:
        return self.repo / "plugins" / plugin / "skills" / "topics" / "references" / f"{topic}.md"

    def run(
        self, *args: str, env: dict[str, str] | None = None
    ) -> subprocess.CompletedProcess[str]:
        """Run the CLI built for this clone; ENV replaces `HOME` and `CLAUDE_CONFIG_DIR`."""
        if env is None:
            env = {"HOME": str(self.home), "CLAUDE_CONFIG_DIR": str(self.config)}
        # A variable ENV leaves out is unset for the run, not inherited.
        scoped: dict[str, str | None] = {"HOME": None, "CLAUDE_CONFIG_DIR": None, **env}
        app = build_app(self.repo / PACKAGE / "__main__.py")
        result = CliRunner().invoke(app, list(args), env=scoped, prog_name=PROG)
        return subprocess.CompletedProcess(
            list(args), result.exit_code, stdout=result.stdout, stderr=result.stderr
        )


def run_module(*args: str, env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    """Run the real `python -m agent_plugins.linkrules`, over the real clone."""
    return subprocess.run(
        [sys.executable, "-m", "agent_plugins.linkrules", *args],
        env={"PATH": os.environ["PATH"], **env},
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.fixture
def link_setup(tmp_path: Path) -> Setup:
    # Resolved, because the script writes physical targets.
    base = tmp_path.resolve()
    repo = base / "repo"
    (repo / PACKAGE).mkdir(parents=True)
    built = Setup(repo=repo, home=base / "home", config=base / "config")
    for plugin, topics in TREE.items():
        for topic, content in topics.items():
            path = built.rule_file(plugin, topic)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
    built.home.mkdir()
    return built
