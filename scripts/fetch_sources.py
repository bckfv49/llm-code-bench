"""Fetch only the pinned revisions into a new directory."""

from pathlib import Path
import subprocess
import sys
from scripts.build_corpus import SOURCES


def fetch(base):
    for repo, revision, *_ in SOURCES:
        dest = base / repo.split("/")[-1]
        if dest.exists():
            print("Already exists, leaving untouched:", dest)
            continue
        dest.mkdir(parents=True)
        git = ["git", "-C", str(dest)]
        subprocess.run(git + ["init"], check=True)
        subprocess.run(
            git + ["fetch", "--depth=1", f"https://github.com/{repo}.git", revision],
            check=True,
        )
        subprocess.run(
            git + ["-c", "core.autocrlf=false", "checkout", "--detach", revision],
            check=True,
        )


if __name__ == "__main__":
    fetch(Path(sys.argv[1]))
