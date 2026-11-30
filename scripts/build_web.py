"""Build the browser version of the game with pygbag (issue #9, ADR 0001).

    uv run python scripts/build_web.py                 # stage, build, write build/web/
    uv run python scripts/build_web.py --stage-only    # offline after uv sync; skips pygbag
    uv run python scripts/build_web.py --check-limits  # check build/web against itch.io

The build itself (staging, the loading page, the pinned pygbag, the itch.io limits check)
is pygamine's `pygamine.devtools.web_build`; this file holds only what is The Hunted's:
the title look of the loading page and the folders and files the stage copies.
"""

from pathlib import Path

from pygamine.devtools.web_build import LoaderLook, TitleText, WebBuildConfig, main

ROOT = Path(__file__).resolve().parent.parent

# Colors from the art style palette (docs/design/art-style.md): page #000000 (the game's
# letterbox), plate #140e14 (ink), text #ffffff, the title #fff4d6 (the characters'
# outline color) on a #9f1b29 (crimson) shadow, the prompt gold #f3be51 and the bar grass
# #a8b46c.
LOOK = LoaderLook(
    page="#000000",
    plate="#140e14",
    text="#ffffff",
    prompt="#f3be51",
    prompt_outline="#140e14",
    bar="#a8b46c",
)
TITLE = TitleText(
    "THE HUNTED",
    font='bold min(12vw, 96px) Impact, "Arial Narrow Bold", "Arial Black", sans-serif',
    color="#fff4d6",
    letter_spacing="6px",
    text_shadow="0 4px 0 #9f1b29",
)

CONFIG = WebBuildConfig(
    name="hunted",
    display_name="The Hunted",
    logo=TITLE,
    icon=Path("web") / "icon.png",
    screen=(960, 540),
    look=LOOK,
    # Attribution and the game's own license, as in the desktop bundles.
    copied_dirs=("assets", "licenses"),
    copied_files=("CREDITS.md", "LICENSE"),
    # The software licenses (pygame-ce, PyYAML, ...) join the asset packs' texts.
    root_licenses=True,
)

if __name__ == "__main__":
    raise SystemExit(main(CONFIG, ROOT))
