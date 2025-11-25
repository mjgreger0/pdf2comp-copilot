from __future__ import annotations

import sys

from PySide6 import QtWidgets

from .main_window import MainWindow


def run() -> int:
    app = QtWidgets.QApplication(sys.argv)
    window = MainWindow()
    window.resize(1200, 800)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(run())
