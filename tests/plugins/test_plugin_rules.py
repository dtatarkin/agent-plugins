"""Holds plugin-rules to the two specs it delivers.

plugin-rules states each requirement of `agent-rules-authoring` and
`rule-file-frontmatter` in one rule file of its own. A requirement added to a
spec without its rule file, or a rule file that drifts from the contract every
rule file meets, is invisible to every other check: the plugin still loads,
and its readers simply never see the rule. The capability that asks for this
test is `agent-rules-authoring`.
"""

import io
import re
from collections import Counter
from pathlib import Path

import pytest
from ruamel.yaml import YAML

REPO_ROOT = Path(__file__).resolve().parents[2]
PLUGIN = REPO_ROOT / "plugins" / "plugin-rules"
ROUTER = PLUGIN / "skills" / "plugin" / "SKILL.md"
REFERENCES = ROUTER.parent / "references"
RULE_FILES = sorted(REFERENCES.glob("*.md"))
SPECS = ("agent-rules-authoring", "rule-file-frontmatter")
SCOPE_FILE = "scope.md"

# A rule file names no spec, so the pairing can live only here. A requirement
# added to either spec fails `TestEveryRequirement` until it is paired.
RULE_FILE_OF = {
    "Each rule has exactly one canonical copy": "canonical-copy.md",
    "Rule files are tool-neutral, consumer-free prose": "prose.md",
    "One thin router skill per domain": "router.md",
    "Rules stay brief and split by topic": "brevity.md",
    "A portable plugin also carries an Agent Plugins manifest": "portable-manifest.md",
    "A plugin may ship hooks": "hooks.md",
    "Manifests are validated before commit": "manifest-validation.md",
    "A rule file declares the paths it governs": "paths.md",
    "A scoped rule file cannot widen into an always-on rule": "always-on.md",
    "Scoped rules state their scope": "scope.md",
    "A rule file's frontmatter has one written shape": "frontmatter-shape.md",
}
ABOUT_THE_PLUGIN = frozenset(
    {
        "The authoring requirements are delivered as the conventions plugin plugin-rules",
        "The authoring rules attach on the plugin files they govern",
    }
)

_yaml = YAML(typ="safe")


def _requirements() -> set[str]:
    titles: set[str] = set()
    for spec in SPECS:
        text = (REPO_ROOT / "openspec" / "specs" / spec / "spec.md").read_text()
        titles.update(re.findall(r"^### Requirement: (.+?)\s*$", text, flags=re.MULTILINE))
    return titles


def _split(path: Path) -> tuple[dict, list[str]]:
    """The file's frontmatter, and its body as lines."""
    lines = path.read_text().splitlines()
    if not lines or lines[0] != "---":
        return {}, lines
    close = lines.index("---", 1)
    loaded = _yaml.load(io.StringIO("\n".join(lines[1:close])))
    return loaded or {}, lines[close + 1 :]


def _globs(path: Path) -> set[str]:
    return set(_split(path)[0].get("paths", []))


def _binding_line(path: Path) -> str:
    """The first line of prose after the file's heading."""
    body = [line for line in _split(path)[1] if line.strip()]
    if body and body[0].startswith("# "):
        body = body[1:]
    return body[0] if body else ""


def _ids(path: Path) -> str:
    return path.name


class TestEveryRequirement:
    def test_has_a_rule_file(self) -> None:
        unpaired = sorted(_requirements() - RULE_FILE_OF.keys() - ABOUT_THE_PLUGIN)
        assert not unpaired, f"requirements with no rule file in plugin-rules: {unpaired}"

    def test_paired_here_is_still_in_a_spec(self) -> None:
        retired = sorted((RULE_FILE_OF.keys() | ABOUT_THE_PLUGIN) - _requirements())
        assert not retired, f"paired requirements no spec holds any more: {retired}"


class TestEveryRuleFile:
    def test_states_exactly_one_requirement(self) -> None:
        shared = sorted(name for name, count in Counter(RULE_FILE_OF.values()).items() if count > 1)
        assert not shared, f"rule files stating more than one requirement: {shared}"
        on_disk = {path.name for path in RULE_FILES}
        assert sorted(on_disk - set(RULE_FILE_OF.values())) == [], (
            "rule files stating no requirement"
        )
        assert sorted(set(RULE_FILE_OF.values()) - on_disk) == [], "paired rule files missing"

    @pytest.mark.parametrize("path", RULE_FILES, ids=_ids)
    def test_opens_by_saying_what_it_binds(self, path: Path) -> None:
        assert _binding_line(path).startswith("Binds"), f"{path.name} does not say what it binds"

    @pytest.mark.parametrize("path", RULE_FILES, ids=_ids)
    def test_has_a_row_in_the_router(self, path: Path) -> None:
        assert f"`references/{path.name}`" in ROUTER.read_text()


class TestTheRouter:
    def test_names_only_rule_files_that_exist(self) -> None:
        named = set(re.findall(r"`references/([^`]+)`", ROUTER.read_text()))
        assert sorted(name for name in named if not (REFERENCES / name).is_file()) == []


class TestTheScopeFile:
    def test_covers_every_file_the_other_rules_govern(self) -> None:
        """A scope statement that misses a kind of file leaves rules attaching there without it."""
        others = set().union(*(_globs(path) for path in RULE_FILES if path.name != SCOPE_FILE))
        assert sorted(others - _globs(REFERENCES / SCOPE_FILE)) == []


class TestThePlugin:
    def test_ships_only_its_manifests_router_and_rule_files(self) -> None:
        allowed = {
            PLUGIN / "plugin.json",
            PLUGIN / ".claude-plugin" / "plugin.json",
            ROUTER,
            *RULE_FILES,
        }
        shipped = {path for path in PLUGIN.rglob("*") if path.is_file()}
        assert sorted(str(path.relative_to(PLUGIN)) for path in shipped - allowed) == []
