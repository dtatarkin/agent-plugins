import glob


def md_links(dest: str) -> list[str]:
    """Every `*.md` entry of the rules directory, sorted."""
    return sorted(glob.glob(f"{glob.escape(dest)}/*.md"))
