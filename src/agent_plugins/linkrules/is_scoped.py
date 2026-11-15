from pathlib import Path

from ruamel.yaml.error import YAMLError

from agent_plugins.linkrules.declares_paths import declares_paths


def is_scoped(path: str) -> bool:
    """Whether the rule file at PATH declares `paths:`. A file that cannot be
    read, decoded or parsed counts as unscoped: the contract test fails it
    before it can be committed, and the linker links nothing it cannot read.
    """
    try:
        return declares_paths(Path(path).read_text())
    except (OSError, UnicodeDecodeError, YAMLError):
        return False
