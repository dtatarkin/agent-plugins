import glob


def md_links(dest: str) -> list[str]:
    """Sorted, so a run removes and reports links in a stable order."""
    return sorted(glob.glob(f"{glob.escape(dest)}/*.md"))
