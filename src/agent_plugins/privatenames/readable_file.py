import os
from pathlib import Path


def readable_file(path: Path) -> bool:
    return path.is_file() and os.access(path, os.R_OK)
