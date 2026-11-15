import os

import typer

from agent_plugins.linkrules.errors import LinkRulesCannotRun


def remove(link: str) -> None:
    """Remove an own link and report it as `unlinked <name>`."""
    try:
        os.unlink(link)
    except OSError:
        raise LinkRulesCannotRun(f"cannot remove {link}") from None
    typer.echo(f"unlinked {os.path.basename(link)}")
