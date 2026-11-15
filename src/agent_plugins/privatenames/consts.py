PROG = "check-private-names"

VARIABLE = "AGENT_PLUGINS_PRIVATE_NAMES"
# The path as a committer reads it; it is displayed, never expanded.
FALLBACK_DISPLAY = "~/.config/agent-plugins/private-names"
SCISSORS = "# ------------------------ >8 ------------------------"
ENCODING = "utf-8"
ERRORS = "surrogateescape"

MODE_LINK = "120000"
MODE_GITLINK = "160000"
MODE_TREE = "40000"
