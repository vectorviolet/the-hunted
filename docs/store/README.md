# Store page (itch.io)

The itch.io page at <https://umutcanekinci.itch.io/the-hunted> is edited by hand: itch.io has no
API for editing a page. Its settings are data now:

- [`store.yaml`](store.yaml): the one source for every edit-page field. Edit this.
- [`description.html`](description.html) and [`CHECKLIST.md`](CHECKLIST.md): generated from it by
  `uv run python -m pygamine.devtools.store gen` (never edit them by hand; `tests/test_store.py` fails when
  they're stale). Paste the description in HTML mode and set the fields the checklist lists.
- `cover.png` (630x500) and `candidates/`: the three cover candidates; the live page uses
  `a-menu-scene.png` (the title card: both characters on the menu backdrop).

`scripts/check_store_drift.py` compares the public page with `store.yaml` every week
(`.github/workflows/store-drift.yml`) and keeps one `store` issue open while they differ. The
release workflow uploads the builds with Butler to the `windows`, `linux`, `osx` and `html5`
channels; it never touches the page text. The reasoning behind the decisions is in the
[devlog](../devlog/2026-11-28-store-settings-as-yaml.md).

## Why these values

Following itch.io's [quality guidelines](https://itch.io/docs/creators/quality-guidelines):

- **Tagline:** does not repeat the title.
- **Kind of project:** HTML, itch.io's name for a game that runs in the browser; the page also
  offers downloads (the zips, with the Windows installer on the GitHub release).
- **Genre:** Platformer (Action is the alternative).
- **Tags:** max 10, not the genre or the platforms. Local Co-Op and Local multiplayer are both
  itch.io tags and both fit the two-player mode; "AI Assisted" sits next to the AI disclosure.
- **Inputs:** Keyboard and Mouse: two players share one keyboard in PVP; the mouse drives the menus.
- **Browser version:** 960 x 540 is the game's own canvas. It needs one click on the frame (the
  browser needs it to unlock audio), so the description says so. Mobile friendly stays off.
- **AI disclosure:** Graphics (the art, cleaned up by script to one palette, see
  `docs/design/art-style.md`), Text (store text and README, drafted with Claude and reviewed by the
  owner) and Code; not Sounds, both the music and the interface sounds are CC0 packs.
- **Images:** `description.html` links the GIF from GitHub so it works when pasted as is. Better:
  upload `docs/preview.gif` through itch.io's editor and swap the image for the uploaded one, so it
  loads fast and doesn't break if the file moves in the repo.
- **Screenshots:** itch.io shows them apart from the description, so the description only embeds
  the preview GIF.
- **Theme:** colors from the art palette (`src/settings.py`, `docs/design/art-style.md`); the live
  page also uses crimson `#9f1b29` for buttons. Contrast was checked by eye on the dark background.
- **GitHub social preview:** `docs/design/social-preview.png` (1280x640, GitHub's 2:1), made by
  `make_media.py social`. Upload it by hand in the repository's Settings > Social preview.

## Retaking the media

All of it runs headless from the repo root (the `art` group has Pillow):

```bash
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy uv run --group art python scripts/art_gen/shoot.py
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy uv run --group art python scripts/art_gen/make_media.py
```

`shoot.py` writes the 960x540 frames to `scripts/art_gen/work/` (not committed);
`make_media.py` turns them into the README screenshots (1920x1080), `docs/preview.gif`, the cover
candidates, `cover.png` and the social preview. Pass step names to run only some of them
(`screenshots`, `gif`, `covers`, `social`). README and store media stay at full size; only
devlog images are capped at 1280 px wide.

When the game changes in a way players see (controls, levels, modes), update `store.yaml` in the
same PR, run `python -m pygamine.devtools.store gen`, and the owner pastes the result.
