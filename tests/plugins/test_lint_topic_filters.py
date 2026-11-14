"""Holds the file filters of two `lint-rules` entries against what their tools read.

The checker treats a hook's filter as the project's and never compares it, so
a filter that misses a file its tool reads would ship unnoticed: the hook
simply never fires on that file. These filters are the standard's, and this
is the test that notices.
"""

import re
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from ruamel.yaml import YAML

REPO_ROOT = Path(__file__).resolve().parents[2]
TOPICS = REPO_ROOT / "plugins" / "lint-rules" / "skills" / "lint" / "references"
FENCE = re.compile(r"^```yaml\n(.*?)^```", re.MULTILINE | re.DOTALL)


def _hooks(node: Any) -> Iterator[dict[str, Any]]:
    if isinstance(node, dict):
        if "id" in node:
            yield node
        for value in node.values():
            yield from _hooks(value)
    elif isinstance(node, list):
        for item in node:
            yield from _hooks(item)


def topic_filter(topic: str, hook_id: str) -> str:
    """The `files:` of the first entry for `hook_id` in a topic's YAML blocks."""
    yaml = YAML(typ="safe")
    for block in FENCE.findall((TOPICS / f"{topic}.md").read_text()):
        for hook in _hooks(yaml.load(block)):
            if hook["id"] == hook_id and "files" in hook:
                return str(hook["files"])
    raise AssertionError(f"{topic}.md carries no `files:` for {hook_id}")


def own_filter(hook_id: str) -> str:
    config = YAML(typ="safe").load((REPO_ROOT / ".pre-commit-config.yaml").read_text())
    return next(str(hook["files"]) for hook in _hooks(config) if hook["id"] == hook_id)


def matches(pattern: str, path: str) -> bool:
    # The hook runners match `files:` with `re.search`.
    return re.search(pattern, path) is not None


class TestJustfileFormatterFilter:
    @pytest.mark.parametrize(
        "path", ["justfile", "Justfile", "JUSTFILE", ".justfile", "sub/Justfile", "mod.just"]
    )
    def test_it_takes_every_name_just_reads(self, path: str) -> None:
        assert matches(topic_filter("baseline", "format-justfile"), path)

    @pytest.mark.parametrize("path", ["justfile.bak", "notjustfile", "docs/justfile.md"])
    def test_it_takes_nothing_else(self, path: str) -> None:
        assert not matches(topic_filter("baseline", "format-justfile"), path)

    def test_this_repository_runs_the_topics_filter(self) -> None:
        assert own_filter("format-justfile") == topic_filter("baseline", "format-justfile")


class TestPluginValidatorFilter:
    @pytest.mark.parametrize(
        "path",
        [
            ".claude-plugin/marketplace.json",
            "plugins/a/.claude-plugin/plugin.json",
            "plugins/a/hooks/hooks.json",
            "plugins/a/skills/x/SKILL.md",
            "plugins/a/agents/reviewer.md",
            "plugins/a/commands/run.md",
        ],
    )
    def test_it_takes_every_file_the_validator_reads(self, path: str) -> None:
        assert matches(topic_filter("agent-plugins", "claude-plugin-validate"), path)

    @pytest.mark.parametrize(
        "path", ["plugins/a/skills/x/references/topic.md", "plugins/a/plugin.json", "README.md"]
    )
    def test_it_takes_nothing_else(self, path: str) -> None:
        assert not matches(topic_filter("agent-plugins", "claude-plugin-validate"), path)

    def test_this_repository_runs_the_topics_filter(self) -> None:
        assert own_filter("claude-plugin-validate") == topic_filter(
            "agent-plugins", "claude-plugin-validate"
        )
