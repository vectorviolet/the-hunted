#!/usr/bin/env python3
import os
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(_ROOT / "src"))
sys.path.insert(0, str(_ROOT / "src" / "pygamine"))

# Anchor all cwd-relative asset paths to the resource root so the game works
# both from source and from a PyInstaller bundle (see paths.py).
from util.paths import resource_root

os.chdir(resource_root())

from pygamine import game_version
from pygamine.app import logs


def main() -> None:
    # Imported here, so a failure while loading the game reaches the session log.
    from game import Game

    Game().run()


if __name__ == "__main__":
    # After the chdir: from source the logs go to logs/ under the current folder, and
    # game_version() reads pyproject.toml there.
    logs.setup("the-hunted", game_version())
    logs.run_guarded(main)
