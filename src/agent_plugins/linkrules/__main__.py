from pathlib import Path

from agent_plugins.linkrules.cli import build_app
from agent_plugins.linkrules.consts import PROG

build_app(Path(__file__))(prog_name=PROG)
