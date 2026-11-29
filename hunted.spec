# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller build recipe for Hunted.

    pyinstaller hunted.spec --noconfirm

Produces a onedir bundle in ``dist/hunted/`` whose launcher is ``hunted``
(``hunted.exe`` on Windows). onedir is preferred over onefile for a game:
startup is instant (no per-launch temp extraction) and the assets stay
browsable next to the executable.

The ``assets/`` tree is bundled as data and unpacked next to the executable
(``sys._MEIPASS``); the game resolves it cwd-relative, and the launcher
directory doubles as the cwd when double-clicked from Explorer/Finder, so the
same relative paths resolve as they do from source.
"""

import sys
from pathlib import Path

ROOT = Path(SPECPATH)  # noqa: F821 — injected by PyInstaller

# Runtime data tree the game loads by relative path.
datas = [
    (str(ROOT / "assets"), "assets"),
    # pygamine's shared splash (standard_splash_media), resolved next to the
    # pygamine package rather than the game's assets/
    (str(ROOT / "src" / "pygamine" / "pygamine" / "branding"), "pygamine/branding"),
    # License texts of pygame-ce and the native libraries it bundles: inside
    # the bundle (on macOS, inside the .app) and, below, next to the executable.
    (str(ROOT / "src" / "pygamine" / "pygamine" / "licenses"), "licenses"),
    # The asset packs' own license texts (licenses/assets/<pack>.txt, see
    # assets/SOURCES.yaml), into the same licenses/ folder.
    (str(ROOT / "licenses"), "licenses"),
    # Attribution and the game's own license, inside the bundle (on macOS,
    # inside the .app); the copies below also sit next to the executable.
    (str(ROOT / "CREDITS.md"), "."),
    (str(ROOT / "LICENSE"), "."),
    # The one source of the version the menus' label shows (pygamine's game_version()).
    (str(ROOT / "pyproject.toml"), "."),
]

a = Analysis(
    ["__main__.py"],
    pathex=[str(ROOT / "src"), str(ROOT / "src" / "pygamine")],
    binaries=[],
    datas=datas,
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="hunted",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,  # windowed app — no console window
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    # The Windows exe icon (other platforms ignore a .ico); made by scripts/make_icon.py.
    icon=str(ROOT / "packaging" / "icon.ico") if sys.platform == "win32" else None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="hunted",
)

# Third-party license texts (pygame-ce and the libraries it bundles; see
# src/pygamine/pygamine/licenses/README.md) next to the executable, where
# players look -- the datas copy above sits inside _internal/.
import shutil  # noqa: E402
_top = Path(DISTPATH) / "hunted"  # noqa: F821 -- injected by PyInstaller
for doc in ("CREDITS.md", "LICENSE"):
    shutil.copy2(ROOT / doc, _top / doc)
shutil.copytree(ROOT / "src" / "pygamine" / "pygamine" / "licenses", _top / "licenses", dirs_exist_ok=True)
shutil.copytree(ROOT / "licenses", _top / "licenses", dirs_exist_ok=True)

# On macOS, also wrap the onedir bundle as a .app for a native double-click.
if sys.platform == "darwin":
    app = BUNDLE(
        coll,
        name="Hunted.app",
        icon=None,
        bundle_identifier="com.umutcanekinci.hunted",
    )
