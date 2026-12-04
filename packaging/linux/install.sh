#!/bin/sh
# Install (or remove) Erebix for the current user.
#
#   ./install.sh            install into ~/.local
#   ./install.sh --uninstall
#
# Run from the extracted release folder. Nothing is written outside ~/.local,
# and no root access is needed. Both commands also remove an installation made
# under the earlier name, Raw MRI Data Explorer (raw-mri-data-explorer).
set -eu

HERE=$(cd "$(dirname "$0")" && pwd)
PREFIX="${XDG_DATA_HOME:-$HOME/.local/share}"
BIN="$HOME/.local/bin"
APPS="$PREFIX/applications"
ICONS="$PREFIX/icons/hicolor"
NAME=erebix
OPT="$HOME/.local/opt/$NAME"

remove() {
    rm -rf "$HOME/.local/opt/$1"
    rm -f "$BIN/$1" "$APPS/$1.desktop" \
          "$ICONS/256x256/apps/$1.png" "$ICONS/512x512/apps/$1.png"
}

if [ "${1:-}" = "--uninstall" ]; then
    remove "$NAME"
    remove raw-mri-data-explorer
    command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "$APPS" || true
    echo "Erebix removed."
    exit 0
fi

if [ ! -x "$HERE/app/$NAME" ]; then
    echo "Run this script from the extracted release folder (app/ not found)." >&2
    exit 1
fi

remove raw-mri-data-explorer
rm -rf "$OPT"
mkdir -p "$OPT" "$BIN" "$APPS" "$ICONS/256x256/apps" "$ICONS/512x512/apps"
cp -R "$HERE/app/." "$OPT/"
ln -sf "$OPT/$NAME" "$BIN/$NAME"
cp "$HERE/icons/app-256.png" "$ICONS/256x256/apps/$NAME.png"
cp "$HERE/icons/app-512.png" "$ICONS/512x512/apps/$NAME.png"
# Absolute Exec path so the launcher works even when ~/.local/bin is not on PATH.
sed "s|^Exec=$NAME|Exec=$OPT/$NAME|" "$HERE/$NAME.desktop" > "$APPS/$NAME.desktop"
command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "$APPS" || true
command -v gtk-update-icon-cache >/dev/null 2>&1 && gtk-update-icon-cache -q "$ICONS" || true

echo "Installed. Launch \"Erebix\" from your applications menu,"
echo "or run: erebix [file.dat]"
case ":$PATH:" in
    *":$BIN:"*) ;;
    *) echo "(Add $BIN to your PATH to use the command from a terminal.)" ;;
esac
