import io

from ruamel.yaml import YAML

from agent_plugins.linkrules.frontmatter_block import frontmatter_block

_yaml = YAML(typ="safe")


def declares_paths(text: str) -> bool:
    """Whether a rule file is scoped: its frontmatter, read as YAML, holds `paths:`.

    The one reader of that question, shared by the linker and the frontmatter
    contract test, so the two cannot disagree. Raises the YAML parser's error
    on frontmatter that does not parse.
    """
    block = frontmatter_block(text)
    if block is None:
        return False
    loaded = _yaml.load(io.StringIO(block))
    return isinstance(loaded, dict) and "paths" in loaded
