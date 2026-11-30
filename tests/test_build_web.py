"""scripts/build_web.py (#9, #42): this game's web build config.

The build itself (staging, the loading page, pygbag, the itch.io limits) is pygamine's
`pygamine.devtools.web_build`, tested in pygamine. These tests check what is ours: the
files the config names exist, the loading page's colors are readable, and the stage has
what the game needs in the browser. pygbag is never run here (it needs internet).
"""

import importlib.util
from pathlib import Path

import pytest
from pygamine.devtools.web_build import render_template, stage

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "build_web.py"


@pytest.fixture(scope="module")
def build_web():
    spec = importlib.util.spec_from_file_location("build_web", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def staged(build_web, tmp_path_factory):
    """Staged once for the module; the tests only read it."""
    return stage(build_web.CONFIG, ROOT, tmp_path_factory.mktemp("web") / "hunted")


def _luminance(color: str) -> float:
    channels = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = [
        c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels
    ]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contrast(a: str, b: str) -> float:
    high, low = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def test_config_names_the_game_and_its_screen(build_web):
    config = build_web.CONFIG
    assert config.name == "hunted"  # pygbag's app name: hunted.apk
    assert config.display_name == "The Hunted"
    assert config.screen == (960, 540)


def test_config_files_exist(build_web):
    config = build_web.CONFIG
    assert (ROOT / "web" / "main.py").is_file()
    assert (ROOT / config.icon).is_file()
    for name in (*config.copied_dirs, *config.copied_files):
        assert (ROOT / name).exists(), name


@pytest.mark.parametrize(
    ("text", "background"),
    [
        ("text", "page"),  # loading status on the page
        ("text", "plate"),
        ("prompt", "plate"),  # CLICK TO PLAY on its plate
        ("bar", "plate"),  # progress bar on its track
        ("bar", "page"),
    ],
)
def test_loader_color_pairs_have_7_to_1_contrast(build_web, text, background):
    look = build_web.CONFIG.look
    assert _contrast(getattr(look, text), getattr(look, background)) >= 7


def test_title_has_7_to_1_contrast_on_the_page(build_web):
    assert _contrast(build_web.TITLE.color, build_web.CONFIG.look.page) >= 7


def test_stage_has_the_entry_point_as_main_py(staged):
    assert (staged / "main.py").read_bytes() == (ROOT / "web" / "main.py").read_bytes()


def test_stage_has_the_game_engine_and_assets(staged):
    assert (staged / "src" / "game.py").is_file()
    assert (staged / "src" / "util" / "paths.py").is_file()
    assert (staged / "src" / "pygamine" / "pygamine" / "__init__.py").is_file()
    assert (staged / "assets" / "sounds" / "menu_theme.ogg").is_file()
    assert (staged / "assets" / "SOURCES.yaml").is_file()


def test_stage_has_every_module_and_package_of_src(staged):
    for item in (ROOT / "src").iterdir():
        if item.name in ("pygamine", "__pycache__") or item.suffix == ".pyc":
            continue
        assert (staged / "src" / item.name).exists(), f"src/{item.name} not staged"


def test_stage_ships_attribution_and_license_texts(staged):
    assert (staged / "CREDITS.md").read_bytes() == (ROOT / "CREDITS.md").read_bytes()
    assert (staged / "LICENSE").read_bytes() == (ROOT / "LICENSE").read_bytes()
    # The asset packs' texts, the software's (from pygamine) and PyYAML's in one folder.
    assert (staged / "licenses" / "assets").is_dir()
    assert (staged / "licenses" / "README.md").is_file()
    assert (staged / "licenses" / "pyyaml.txt").is_file()


def test_stage_ships_pyproject_for_the_version_label(staged):
    # pygamine's game_version() reads it from the working directory, next to main.py.
    assert (staged / "pyproject.toml").read_bytes() == (
        ROOT / "pyproject.toml"
    ).read_bytes()


def test_stage_leaves_out_everything_the_browser_never_uses(staged):
    files = {p.relative_to(staged).as_posix() for p in staged.rglob("*") if p.is_file()}
    assert {f.split("/")[0] for f in files} == {
        "main.py",
        "src",
        "assets",
        "licenses",
        "CREDITS.md",
        "LICENSE",
        "pyproject.toml",
    }  # no tests, .git, docs
    assert not any("__pycache__" in f or f.endswith(".pyc") for f in files)
    assert not any("branding/vectorviolet/splash" in f for f in files)


def test_loading_page_has_the_crimson_title(build_web):
    page = render_template(build_web.CONFIG, ROOT).read_text(encoding="utf-8")
    assert '<h1 id="logo">THE HUNTED</h1>' in page
    assert "color: #fff4d6;" in page
    assert "text-shadow: 0 4px 0 #9f1b29;" in page
    assert "<title>The Hunted</title>" in page
