import os


def is_own(link: str, plugins_dir: str) -> bool:
    """Whether a symbolic link is the script's own: its literal target, read
    without resolving, lies under the clone's plugins/ directory. Not
    resolving keeps a dangling link's ownership knowable.
    """
    try:
        target = os.readlink(link)
    except OSError:
        return False
    return target.startswith(plugins_dir + "/")
