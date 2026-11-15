import enum


class Outcome(enum.Enum):
    LINKED = enum.auto()
    UNCHANGED = enum.auto()
    # The name is held by a file or link the script did not make.
    SKIPPED = enum.auto()
