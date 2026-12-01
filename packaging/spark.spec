# PyInstaller one-folder build for Windows. Run from the repository root.
from pathlib import Path

from PyInstaller.utils.hooks import collect_submodules

root = Path(SPECPATH).resolve().parent
web_dist = root / "src" / "spark" / "ui" / "web_client" / "dist"

a = Analysis(
    [str(root / "src" / "spark" / "__main__.py")],
    pathex=[str(root / "src")],
    binaries=[],
    datas=[(str(web_dist), "spark/ui/web_client/dist")],
    hiddenimports=[
        "PySide6.QtWebChannel",
        "PySide6.QtWebEngineCore",
        "PySide6.QtWebEngineWidgets",
        "keyring.backends.Windows",
        "win32timezone",
    ]
    + collect_submodules("keyring.backends"),
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["pytest", "pytestqt", "ruff"],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="SPARK",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="SPARK",
)
