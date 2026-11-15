import subprocess

from agent_plugins.privatenames.errors import GuardCannotRun


def git(*args: str, what: str) -> bytes:
    """Git's standard output; raises `GuardCannotRun`, naming WHAT, when git fails."""
    try:
        done = subprocess.run(["git", *args], stdout=subprocess.PIPE, check=False)
    except OSError:
        raise GuardCannotRun(f"{what} failed (git cannot be run)") from None
    if done.returncode != 0:
        raise GuardCannotRun(f"{what} failed (exit {done.returncode})")
    return done.stdout
