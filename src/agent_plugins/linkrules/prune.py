import os

from agent_plugins.linkrules.is_own import is_own
from agent_plugins.linkrules.is_scoped import is_scoped
from agent_plugins.linkrules.md_links import md_links
from agent_plugins.linkrules.remove import remove


def prune(dest: str, plugins_dir: str) -> None:
    """Remove every own link whose target is gone or no longer scoped,
    whatever the arguments: only stale links go, so a narrowed run keeps live
    ones.
    """
    for link in md_links(dest):
        if not os.path.islink(link) or not is_own(link, plugins_dir):
            continue
        target = os.readlink(link)
        if os.path.isfile(target) and is_scoped(target):
            continue
        remove(link)
