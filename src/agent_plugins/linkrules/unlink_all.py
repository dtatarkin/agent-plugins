import os

from agent_plugins.linkrules.is_own import is_own
from agent_plugins.linkrules.md_links import md_links
from agent_plugins.linkrules.remove import remove


def unlink_all(dest: str, plugins_dir: str, plugins: list[str]) -> None:
    """Remove every own link, or only those of the named plugins."""
    if not os.path.isdir(dest):
        return
    for link in md_links(dest):
        if not os.path.islink(link) or not is_own(link, plugins_dir):
            continue
        if _in_plugins(os.readlink(link), plugins_dir, plugins):
            remove(link)


def _in_plugins(target: str, plugins_dir: str, plugins: list[str]) -> bool:
    """Whether an own link's target lies under one of the named plugins; with
    no name, every own link matches.
    """
    if not plugins:
        return True
    return any(target.startswith(f"{plugins_dir}/{plugin}/") for plugin in plugins)
