"""Holds each router skill's index to the topic files beside it.

A router names its domain's topic files as `references/<topic>.md`. A topic
file the index does not name is reached only by path attachment, never by an
agent that loads the router; a name with no file sends the agent nowhere.
A cross-domain row names another domain as `<plugin>:<skill>` and then that
domain's files, which must exist there. Nothing else reads the router beside
the files it names, so this test notices the drift.
"""

import re
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
ROUTERS = sorted(REPO_ROOT.glob("plugins/*/skills/*/SKILL.md"))
PLUGINS = REPO_ROOT / "plugins"
_NAMED = re.compile(r"`references/([^`/]+\.md)`")
_OTHER_DOMAIN = re.compile(r"`([\w-]+):([\w-]+)`")


def _rows(router: Path) -> list[tuple[Path, str]]:
    """Each named topic file, with the skill directory it belongs to."""
    rows = []
    for line in router.read_text().splitlines():
        other = _OTHER_DOMAIN.search(line)
        home = PLUGINS / other[1] / "skills" / other[2] if other else router.parent
        rows.extend((home, name) for name in _NAMED.findall(line))
    return rows


def indexed(router: Path) -> set[str]:
    """The domain's own topic files the router's index names."""
    return {name for home, name in _rows(router) if home == router.parent}


def cross_domain(router: Path) -> list[Path]:
    """The other domains' topic files the router's index points at."""
    return [home / "references" / name for home, name in _rows(router) if home != router.parent]


def shipped(router: Path) -> set[str]:
    """The topic files beside the router."""
    return {path.name for path in (router.parent / "references").glob("*.md")}


def _router_id(router: Path) -> str:
    return f"{router.parts[-4]}/{router.parts[-2]}"


class TestEveryRouter:
    def test_some_router_exists(self) -> None:
        """Keeps the parametrized tests below from passing vacuously."""
        assert ROUTERS

    @pytest.mark.parametrize("router", ROUTERS, ids=_router_id)
    def test_indexes_every_topic_file(self, router: Path) -> None:
        assert shipped(router) - indexed(router) == set(), "add a row to the router's index"

    @pytest.mark.parametrize("router", ROUTERS, ids=_router_id)
    def test_names_no_missing_topic_file(self, router: Path) -> None:
        assert indexed(router) - shipped(router) == set(), "fix or drop the row"

    @pytest.mark.parametrize("router", ROUTERS, ids=_router_id)
    def test_points_only_at_existing_files_elsewhere(self, router: Path) -> None:
        missing = [
            str(path.relative_to(REPO_ROOT)) for path in cross_domain(router) if not path.is_file()
        ]
        assert missing == [], "fix or drop the cross-domain row"

    def test_some_router_points_elsewhere(self) -> None:
        """Keeps the cross-domain test from passing vacuously."""
        assert any(cross_domain(router) for router in ROUTERS)
