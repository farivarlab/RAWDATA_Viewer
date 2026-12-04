"""macOS Finder "Open With" delivers files as QFileOpenEvent, not argv."""

import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QCoreApplication
from PySide6.QtGui import QFileOpenEvent
from PySide6.QtWidgets import QApplication

from siemens_explorer.__main__ import _install_file_open_handler


class RecordingWindow:
    def __init__(self):
        self.opened = []

    def open_path(self, path):
        self.opened.append(path)


class FileOpenEventTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.handler = _install_file_open_handler(self.app)

    def tearDown(self):
        self.app.removeEventFilter(self.handler)
        self.handler.deleteLater()

    def test_file_sent_during_startup_opens_once_window_exists(self):
        QCoreApplication.sendEvent(self.app, QFileOpenEvent("/data/early.dat"))
        window = RecordingWindow()
        self.handler.attach(window)
        self.app.processEvents()
        self.assertEqual(window.opened, ["/data/early.dat"])

    def test_file_sent_after_startup_opens_immediately(self):
        window = RecordingWindow()
        self.handler.attach(window)
        QCoreApplication.sendEvent(self.app, QFileOpenEvent("/data/later.dat"))
        self.assertEqual(window.opened, ["/data/later.dat"])


if __name__ == "__main__":
    unittest.main()
