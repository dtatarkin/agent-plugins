import os
from pathlib import Path

from agent_plugins.linkrules.errors import NotAClone


def clone_root(module_file: Path) -> str:
    """The physical path of the clone a module of this package lies in.

    MODULE_FILE is a file directly inside the package; the clone is three
    levels up (`linkrules/`, `agent_plugins/`, `src/`). Physical, so a clone
    reached through a symbolic link still yields one stable prefix: ownership
    is a literal comparison against it. The `..` steps are taken lexically
    before resolving, as `cd dir/.. && pwd -P` does. Raises `NotAClone` when
    no `plugins/` directory lies there, as in a non-editable install.
    """
    root = os.path.realpath(os.path.abspath(os.path.join(module_file.parent, "..", "..", "..")))
    if not os.path.isdir(f"{root}/plugins"):
        raise NotAClone(
            f"no plugins/ tree beside {module_file.parent}; run it from a clone of the repository"
        )
    return root
