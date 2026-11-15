"""The guard's command line: staged paths, `--message FILE` or `--history`.

Exit codes: 0 clean, 1 findings, 2 the guard cannot run. Findings print the
matched text, so the guard runs only on a committer's machine, never in hosted
CI.
"""

import sys
from typing import Annotated

import typer

from agent_plugins.privatenames.consts import PROG
from agent_plugins.privatenames.errors import GuardCannotRun
from agent_plugins.privatenames.history import History
from agent_plugins.privatenames.load_list import load_list
from agent_plugins.privatenames.message import message as check_message
from agent_plugins.privatenames.report import Report
from agent_plugins.privatenames.staged import staged

app = typer.Typer(
    add_completion=False,
    # Plain usage errors on stderr, as git hooks print them, not a rich panel.
    rich_markup_mode=None,
    # A traceback rendered with its locals would print the combined list.
    pretty_exceptions_enable=False,
    help="Fail a commit that would publish a name the private-names list holds.",
)


@app.command()
def main(
    paths: Annotated[
        list[str] | None,
        typer.Argument(help="Staged paths, matched with their content as staged."),
    ] = None,
    message: Annotated[
        str | None,
        typer.Option("--message", metavar="FILE", help="A commit message, as git will keep it."),
    ] = None,
    history: Annotated[
        bool,
        typer.Option("--history", help="Every reachable commit, ref and tag."),
    ] = False,
) -> None:
    """Match the list held outside the repository against a commit, or the history."""
    modes = sum((bool(paths), message is not None, history))
    if modes > 1:
        raise typer.BadParameter("give staged paths, --message FILE or --history, not several")
    try:
        report = Report(load_list())
        if message is not None:
            check_message(report, message)
        elif history:
            History(report).run()
        else:
            staged(report, paths or [])
    except GuardCannotRun as failure:
        _fail(str(failure))
    sys.stdout.flush()
    if report.found:
        typer.echo(f"{PROG}: the list matched; nothing above may be committed", err=True)
        raise typer.Exit(code=1)


def _fail(reason: str) -> None:
    sys.stdout.flush()
    typer.echo(f"{PROG}: {reason}", err=True)
    raise typer.Exit(code=2)
