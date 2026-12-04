"""Per-user appearance and window layout preferences, separate from raw data."""

from PySide6.QtCore import QSettings

from . import APP_NAME
from .qt_theme import THEME_NAMES


LAYOUT_VERSION = 1
ORGANIZATION = "Local Imaging Tools"
# Earlier application names, newest first. Their settings are copied once into
# an empty store under the current name, so a rename keeps users' preferences.
LEGACY_APP_NAMES = ("Raw MRI Data Explorer", "Siemens Raw Data Explorer")


def _user_settings(application):
    return QSettings(QSettings.Format.NativeFormat, QSettings.Scope.UserScope, ORGANIZATION, application)


def open_settings():
    """Use a stable application identity, including before the splash appears."""
    settings = _user_settings(APP_NAME)
    migrate_settings(settings, (_user_settings(name) for name in LEGACY_APP_NAMES))
    return settings


def migrate_settings(settings, legacy_stores):
    """Copy every key of the newest non-empty legacy store into an empty store.

    Legacy stores are only read, so an older version installed side by side
    keeps its own preferences. Returns True when something was copied.
    """
    if settings.allKeys():
        return False
    for legacy in legacy_stores:
        keys = legacy.allKeys()
        if not keys:
            continue
        for key in keys:
            settings.setValue(key, legacy.value(key))
        settings.sync()
        return True
    return False


def saved_theme(settings):
    name = settings.value("appearance/theme") if settings is not None else None
    return name if name in THEME_NAMES else "cockpit"
