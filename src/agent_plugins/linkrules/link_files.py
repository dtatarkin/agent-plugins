import glob
import os
import sys

import typer

from agent_plugins.linkrules.consts import PROG
from agent_plugins.linkrules.errors import LinkRulesCannotRun
from agent_plugins.linkrules.is_own import is_own
from agent_plugins.linkrules.is_scoped import is_scoped
from agent_plugins.linkrules.types import Outcome


def link_files(dest: str, plugins_dir: str, plugins: list[str]) -> bool:
    """Link every scoped rule file, of every plugin or of the named ones.

    Returns whether any name was skipped because something the script did not
    make holds it.
    """
    escaped = glob.escape(plugins_dir)
    if plugins:
        patterns = [
            f"{escaped}/{glob.escape(plugin)}/skills/*/references/*.md" for plugin in plugins
        ]
    else:
        patterns = [f"{escaped}/*/skills/*/references/*.md"]
    skipped = False
    for pattern in patterns:
        for file in sorted(glob.glob(pattern)):
            if (
                os.path.isfile(file)
                and is_scoped(file)
                and _link_one(dest, plugins_dir, file) is Outcome.SKIPPED
            ):
                skipped = True
    return skipped


def _link_one(dest: str, plugins_dir: str, file: str) -> Outcome:
    """Link one rule file under its name, leaving alone whatever the script
    does not own.
    """
    rel = file[len(plugins_dir) + 1 :]
    plugin = rel.split("/", 1)[0]
    topic = os.path.basename(file).removesuffix(".md")
    name = f"{plugin}--{topic}.md"
    link = f"{dest}/{name}"

    if os.path.islink(link):
        if is_own(link, plugins_dir):
            if _same_file(link, file):
                return Outcome.UNCHANGED
        elif _same_file(link, file):
            return Outcome.UNCHANGED
        else:
            target = os.readlink(link)
            _warn(f"{name}: held by a link to {target} this script did not make; skipped")
            return Outcome.SKIPPED
    elif os.path.lexists(link):
        _warn(f"{name}: held by a file this script did not make; skipped")
        return Outcome.SKIPPED

    try:
        if os.path.islink(link):
            os.unlink(link)
        os.symlink(file, link)
    except OSError:
        raise LinkRulesCannotRun(f"cannot link {name}") from None
    typer.echo(f"linked {name}")
    return Outcome.LINKED


def _same_file(first: str, second: str) -> bool:
    try:
        return os.path.samefile(first, second)
    except OSError:
        return False


def _warn(message: str) -> None:
    sys.stdout.flush()
    typer.echo(f"{PROG}: {message}", err=True)
