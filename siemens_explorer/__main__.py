"""Launch the native Qt desktop application."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Erebix: native Qt viewer for Siemens MRI Twix .dat raw data files.")
    parser.add_argument("file", nargs="?", type=Path, help="Optional .dat file to open")
    parser.add_argument("--theme", choices=("cockpit", "modern-light", "light", "dark"), help="Override the saved theme: modern dark/light or classic light/dark")
    parser.add_argument("--windowed", action="store_true", help="Start in a resizable window instead of maximized")
    args = parser.parse_args(argv)
    if args.file is not None and not args.file.expanduser().is_file():
        if sys.stderr is None:
            from .startup import report_startup_error
            report_startup_error(FileNotFoundError(f"File does not exist: {args.file}"))
            return 1
        parser.error(f"File does not exist: {args.file}")
    from .startup import create_splash, report_startup_error
    splash = None
    try:
        from PySide6.QtCore import QTimer
        from PySide6.QtWidgets import QApplication
        from .qt_theme import apply_theme
        from .qt_branding import application_icon, update_windows_icon, windows_icon_refresh_enabled
        from .preferences import ORGANIZATION, open_settings, saved_theme
        from . import APP_NAME

        app = QApplication.instance() or QApplication(sys.argv[:1])
        file_opener = _install_file_open_handler(app)
        app.setApplicationName(APP_NAME)
        app.setOrganizationName(ORGANIZATION)
        icon = application_icon()
        app.setWindowIcon(icon)
        if windows_icon_refresh_enabled():
            update_windows_icon(icon)
        app.setStyle("Fusion")
        settings = open_settings()
        theme = args.theme or saved_theme(settings)
        apply_theme(app, theme)
        splash = create_splash(app, theme)
        splash.show()
        app.processEvents()
        # Load the imaging libraries only after the startup screen has painted.
        from .qt_app import MainWindow
        window = MainWindow(theme=theme, settings=settings)
        window.show_startup(windowed=args.windowed)
        splash.finish(window)
        file_opener.attach(window)
        if args.file:
            QTimer.singleShot(0, lambda: window.open_path(args.file))
        return app.exec()
    except Exception as error:
        if splash is not None:
            splash.close()
        report_startup_error(error)
        return 1


def _install_file_open_handler(app):
    """Route macOS Finder "Open With" requests (QFileOpenEvent) to the window.

    Finder delivers the file as an application event rather than argv, and it
    can arrive while the splash is showing, so the path is held until the
    main window exists.
    """
    from PySide6.QtCore import QEvent, QObject, QTimer

    class FileOpenHandler(QObject):
        def __init__(self):
            super().__init__(app)
            self.window = None
            self.pending = None

        def attach(self, window):
            self.window = window
            if self.pending:
                path, self.pending = self.pending, None
                QTimer.singleShot(0, lambda: window.open_path(path))

        def eventFilter(self, watched, event):
            if event.type() == QEvent.Type.FileOpen and event.file():
                if self.window is None:
                    self.pending = event.file()
                else:
                    self.window.open_path(event.file())
                return True
            return False

    handler = FileOpenHandler()
    app.installEventFilter(handler)
    return handler


if __name__ == "__main__":
    raise SystemExit(main())
