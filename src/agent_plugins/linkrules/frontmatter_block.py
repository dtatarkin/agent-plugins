def frontmatter_block(text: str) -> str | None:
    """The text between the opening and closing `---` lines, or None when the
    file does not open with one or never closes it."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for index, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            return "\n".join(lines[1:index])
    return None
