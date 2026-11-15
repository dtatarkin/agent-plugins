import os

import typer

from agent_plugins.linkrules.errors import LinkRulesCannotRun


def remove(link: str) -> None:
    """Remove a link the caller has established as the script's own, and report
    it. Raises `LinkRulesCannotRun` when it cannot be removed."""
    try:
        os.unlink(link)
    except OSError:
        raise LinkRulesCannotRun(f"cannot remove {link}") from None
    typer.echo(f"unlinked {os.path.basename(link)}")
