"""The drift check reads the facts of the public itch.io page (a saved copy in
tests/fixtures) and reports per field where docs/store/store.yaml differs. The shared
checks are pygamine's (`StoreDriftChecks`); the tests below say what this game's saved
page holds."""

from pathlib import Path

import pytest
from pygamine.devtools import store, store_drift
from pygamine.devtools.store_testing import StoreDriftChecks
from store_config import load_config

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "tests" / "fixtures" / "itch_the_hunted.html"
CONFIG = load_config()


class TestStoreDrift(StoreDriftChecks):
    config = CONFIG
    fixture = FIXTURE


@pytest.fixture
def page():
    return store_drift.parse_page(FIXTURE.read_text(encoding="utf-8"))


def test_parses_the_saved_page(page):
    assert page["title"] == "The Hunted"
    assert (
        page["tagline"]
        == "A goofy vampire-versus-peasant chase for one or two players."
    )
    assert page["status"] == ["Released"]
    assert page["platforms"] == ["HTML5", "Windows", "macOS", "Linux"]
    assert page["genre"] == ["Platformer"]
    assert page["tags"] == [
        "2D", "AI Assisted", "Arcade", "Funny", "Local Co-Op", "Local multiplayer", "Open Source", "Pixel Art", "Singleplayer", "Vampire",
    ]  # fmt: skip
    assert page["ai_kinds"] == ["AI Assisted", "Code", "Graphics", "Text"]
    assert page["ai_statement"].startswith("The art is AI-generated")
    assert page["description"].startswith(
        "Catch them, or shoot back. The Hunted is a goofy"
    )
    assert page["description"].endswith("Author Made by Umutcan Ekinci.")
    assert page["links"] == [
        "https://github.com/pygame-community/pygame-ce",
        "https://github.com/vectorviolet/hunted",
        "https://github.com/vectorviolet/hunted/blob/main/CREDITS.md",
        "https://www.kenney.nl/",
        "https://www.linkedin.com/in/umutcanekinci/",
    ]


def test_saved_page_differs_only_where_the_facts_changed(page):
    # The saved page predates the macOS wording fix and the repo rename.
    data = store.load_store(CONFIG)
    want = store_drift.expected(data, store.project_version(CONFIG))
    lines = store_drift.compare(want, page, "docs/store/description.html")
    assert [line.split("**")[1] for line in lines] == [
        "description",
        "description links",
    ]
    assert "System Settings" in lines[0]
