"""Holds this repository's packages to python-rules' `__init__.py` rules, in
`file-organization.md` and `testing.md`, and to the configuration they rely
on: without it, the wheel or the type check silently loses a package.
"""

import ast
import tomllib
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
PYPROJECT = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text())
SOURCE_INITS = sorted(
    str(path.relative_to(REPO_ROOT)) for path in (REPO_ROOT / "src").rglob("__init__.py")
)


def _holds_code(path: Path) -> bool:
    body = ast.parse(path.read_text()).body
    if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant):
        body = body[1:]
    return bool(body)


class TestSourcePackages:
    @pytest.mark.parametrize("init", SOURCE_INITS, ids=str)
    def test_each_init_holds_code(self, init: str) -> None:
        assert _holds_code(REPO_ROOT / init), f"{init}: holds no code; delete it"

    def test_the_wheel_names_its_packages(self) -> None:
        assert PYPROJECT["tool"]["hatch"]["build"]["targets"]["wheel"]["packages"]

    def test_mypy_is_told_the_source_roots(self) -> None:
        assert PYPROJECT["tool"]["mypy"]["explicit_package_bases"] is True


class TestTheTestTree:
    def test_holds_no_init(self) -> None:
        assert not sorted((REPO_ROOT / "tests").rglob("__init__.py"))

    def test_pytest_imports_in_importlib_mode(self) -> None:
        assert "--import-mode=importlib" in PYPROJECT["tool"]["pytest"]["ini_options"]["addopts"]
