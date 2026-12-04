#!/bin/sh
# Install (or remove) Raw MRI Data Explorer for the current user.
#
#   ./install.sh            install into ~/.local
#   ./install.sh --uninstall
#
# Run from the extracted release folder. Nothing is written outside ~/.local,
# and no root access is needed.
set -eu

HERE=$(cd "$(dirname "$0")" && pwd)
PREFIX="${XDG_DATA_HOME:-$HOME/.local/share}"
OPT="$HOME/.local/opt/raw-mri-data-explorer"
BIN="$HOME/.local/bin"
APPS="$PREFIX/applications"
ICONS="$PREFIX/icons/hicolor"

if [ "${1:-}" = "--uninstall" ]; then
    rm -rf "$OPT"
    rm -f "$BIN/raw-mri-data-explorer" "$APPS/raw-mri-data-explorer.desktop" \
          "$ICONS/256x256/apps/raw-mri-data-explorer.png" "$ICONS/512x512/apps/raw-mri-data-explorer.png"
    command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "$APPS" || true
    echo "Raw MRI Data Explorer removed."
    exit 0
fi

if [ ! -x "$HERE/app/raw-mri-data-explorer" ]; then
    echo "Run this script from the extracted release folder (app/ not found)." >&2
    exit 1
fi

rm -rf "$OPT"
mkdir -p "$OPT" "$BIN" "$APPS" "$ICONS/256x256/apps" "$ICONS/512x512/apps"
cp -R "$HERE/app/." "$OPT/"
ln -sf "$OPT/raw-mri-data-explorer" "$BIN/raw-mri-data-explorer"
cp "$HERE/icons/app-256.png" "$ICONS/256x256/apps/raw-mri-data-explorer.png"
cp "$HERE/icons/app-512.png" "$ICONS/512x512/apps/raw-mri-data-explorer.png"
# Absolute Exec path so the launcher works even when ~/.local/bin is not on PATH.
sed "s|^Exec=raw-mri-data-explorer|Exec=$OPT/raw-mri-data-explorer|" \
    "$HERE/raw-mri-data-explorer.desktop" > "$APPS/raw-mri-data-explorer.desktop"
command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "$APPS" || true
command -v gtk-update-icon-cache >/dev/null 2>&1 && gtk-update-icon-cache -q "$ICONS" || true

echo "Installed. Launch \"Raw MRI Data Explorer\" from your applications menu,"
echo "or run: raw-mri-data-explorer [file.dat]"
case ":$PATH:" in
    *":$BIN:"*) ;;
    *) echo "(Add $BIN to your PATH to use the command from a terminal.)" ;;
esac
