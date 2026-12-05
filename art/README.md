# art/

The game's own source art: what is worth re-exporting from. Nothing here is shipped; the PyInstaller
spec (`hunted.spec`, `datas`) and the browser build (`scripts/build_web.py`, `WebBuildConfig.copied_dirs`)
name the folders they ship, and `art/` is not one of them. The files are the game's own, MIT like the code.

## icon/

`cand_a.png`, `cand_b.png` and `cand_c.png` are the three 1024 px vampire app icon candidates made with
OpenAI Codex image generation (see `docs/devlog/2026-11-20-browser-build-and-installer.md`).
**`cand_a.png` is the chosen one** (`DEFAULT` in `scripts/make_icon.py`).

`scripts/make_icon.py` turns a candidate into the icon files, which are checked in:

- `packaging/icon.ico` (Windows installer and exe)
- `web/icon.png` (the browser build's favicon)
- `assets/images/icon/icon_64.png` (the window icon)

```bash
uv run python scripts/make_icon.py        # the chosen candidate (a)
uv run python scripts/make_icon.py b      # another candidate
uv run python scripts/make_icon.py --preview  # docs/devlog/img/icon-candidates.png
```

## Generated art

The prompts for the AI-generated art live in `scripts/art_gen/prompts.py`, next to the scripts that run them.
