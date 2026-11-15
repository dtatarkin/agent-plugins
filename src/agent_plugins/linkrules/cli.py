"""The linker's command line.

Exit codes: 0 done, 1 done but at least one name was held by something else
and skipped, 2 cannot run (usage, an unknown plugin, not a clone, a rules
directory or link that cannot be written).
"""

import os
import sys
from pathlib import Path
from typing import Annotated

import typer

from agent_plugins.linkrules.clone_root import clone_root
from agent_plugins.linkrules.consts import PROG
from agent_plugins.linkrules.errors import LinkRulesCannotRun
from agent_plugins.linkrules.link_files import link_files
from agent_plugins.linkrules.prune import prune
from agent_plugins.linkrules.rules_dir import rules_dir
from agent_plugins.linkrules.unlink_all import unlink_all


def build_app(module_file: Path) -> typer.Typer:
    """The CLI for the clone MODULE_FILE lies in.

    The clone is found when the command runs, not here, so that a run outside
    a clone fails as a usage-level error (exit 2) and `--help` still works.
    Tests hand a file inside a throwaway tree's `src/agent_plugins/linkrules/`.
    """
    app = typer.Typer(
        add_completion=False,
        rich_markup_mode=None,
        pretty_exceptions_enable=False,
        context_settings={"help_option_names": ["-h", "--help"]},
    )

    @app.command()
    def main(
        plugins: Annotated[
            list[str] | None,
            typer.Argument(metavar="[PLUGIN]...", help="Narrow the run to these plugins."),
        ] = None,
        unlink: Annotated[
            bool,
            typer.Option("--unlink", help="Remove the script's own links instead."),
        ] = False,
    ) -> None:
        """Link every rule file carrying `paths:` frontmatter into
        ${CLAUDE_CONFIG_DIR:-$HOME/.claude}/rules, one symbolic link per file
        named <plugin>--<topic>.md.
        """
        try:
            skipped = _run(module_file, plugins or [], unlink=unlink)
        except LinkRulesCannotRun as failure:
            sys.stdout.flush()
            typer.echo(f"{PROG}: {failure}", err=True)
            raise typer.Exit(code=2) from None
        raise typer.Exit(code=1 if skipped else 0)

    return app


def _run(module_file: Path, plugins: list[str], *, unlink: bool) -> bool:
    plugins_dir = f"{clone_root(module_file)}/plugins"
    dest = rules_dir()

    # Every argument is checked before anything is touched.
    for plugin in plugins:
        named = plugin not in ("", ".", "..") and "/" not in plugin
        if not named or not os.path.isdir(f"{plugins_dir}/{plugin}"):
            raise LinkRulesCannotRun(f"no plugin named '{plugin}'")

    if unlink:
        unlink_all(dest, plugins_dir, plugins)
        return False

    try:
        os.makedirs(dest, exist_ok=True)
    except OSError:
        raise LinkRulesCannotRun(f"cannot create the rules directory {dest}") from None
    if not os.path.isdir(dest):
        raise LinkRulesCannotRun(f"the rules directory {dest} is not a directory")
    prune(dest, plugins_dir)
    return link_files(dest, plugins_dir, plugins)
