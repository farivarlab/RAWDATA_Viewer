# PyInstaller spec for the standalone Windows, macOS and Linux builds.
#
# Build from the repository root with the project's virtual environment:
#   python -m pip install pyinstaller
#   python -m PyInstaller packaging/pyinstaller/raw-mri-data-explorer.spec --noconfirm
#
# Output (one-folder builds start faster than one-file ones, which unpack to a
# temporary directory on every launch):
#   Windows: dist/Raw MRI Data Explorer/Raw MRI Data Explorer.exe
#   macOS:   dist/Raw MRI Data Explorer.app  (icon: build/icons/app.icns, from
#            tools/make_icons.py + iconutil; the build continues without it)
#   Linux:   dist/raw-mri-data-explorer/raw-mri-data-explorer

import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

ROOT = Path(SPECPATH).resolve().parents[1]
NAME = "Raw MRI Data Explorer"
IS_MAC = sys.platform == "darwin"
IS_WINDOWS = sys.platform == "win32"
# Linux executables conventionally have no spaces in their names.
EXE_NAME = NAME if (IS_WINDOWS or IS_MAC) else "raw-mri-data-explorer"


def version():
    text = (ROOT / "siemens_explorer" / "__init__.py").read_text(encoding="utf-8")
    return text.split('__version__ = "', 1)[1].split('"', 1)[0]


datas = collect_data_files("siemens_explorer", includes=["resources/**/*"])
# ismrmrd validates its XML header against a bundled schema at runtime.
datas += collect_data_files("ismrmrd")
hiddenimports = collect_submodules("siemens_explorer") + collect_submodules("ismrmrd")

a = Analysis(
    [str(ROOT / "app.py")],
    pathex=[str(ROOT)],
    datas=datas,
    hiddenimports=hiddenimports,
    # Qt modules the viewer never loads; excluding them trims the bundle.
    excludes=["tkinter", "PySide6.QtWebEngineCore", "PySide6.QtQuick", "PySide6.QtQml", "matplotlib", "IPython"],
    noarchive=False,
)
pyz = PYZ(a.pure)

if IS_WINDOWS:
    icon = ROOT / "siemens_explorer" / "resources" / "app.ico"
elif IS_MAC:
    icon = ROOT / "build" / "icons" / "app.icns"
else:
    icon = None  # Linux uses the .desktop entry's PNG icon instead.

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name=EXE_NAME,
    console=False,
    icon=str(icon) if icon is not None and icon.is_file() else None,
    upx=False,
)
# The bundle folder: "Raw MRI Data Explorer" on Windows/macOS, the
# space-free executable name on Linux.
coll = COLLECT(exe, a.binaries, a.datas, name=EXE_NAME, upx=False)

if IS_MAC:
    app = BUNDLE(
        coll,
        name=f"{NAME}.app",
        icon=str(icon) if icon.is_file() else None,
        bundle_identifier="org.farivarlab.rawmridataexplorer",
        version=version(),
        info_plist={
            "CFBundleName": NAME,
            "CFBundleDisplayName": NAME,
            "CFBundleShortVersionString": version(),
            "NSHighResolutionCapable": True,
            "LSMinimumSystemVersion": "12.0",
            # Lets Finder offer the app under "Open With" for Twix .dat files.
            "CFBundleDocumentTypes": [{
                "CFBundleTypeName": "Siemens Twix raw data",
                "CFBundleTypeExtensions": ["dat"],
                "CFBundleTypeRole": "Viewer",
                "LSHandlerRank": "Alternate",
            }],
        },
    )
