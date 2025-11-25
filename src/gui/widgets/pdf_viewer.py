from __future__ import annotations

from pathlib import Path
from typing import Optional

from PySide6 import QtCore, QtGui, QtWidgets

try:
    import fitz  # type: ignore
except Exception:  # noqa: BLE001
    fitz = None


class PDFViewer(QtWidgets.QWidget):
    def __init__(self, parent: Optional[QtWidgets.QWidget] = None) -> None:
        super().__init__(parent)
        self._doc = None
        self._page_index = 0

        self.label = QtWidgets.QLabel("No PDF loaded", alignment=QtCore.Qt.AlignCenter)
        self.label.setMinimumSize(200, 200)

        self.prev_btn = QtWidgets.QPushButton("Prev")
        self.next_btn = QtWidgets.QPushButton("Next")
        self.page_label = QtWidgets.QLabel("0/0")

        self.prev_btn.clicked.connect(self.prev_page)
        self.next_btn.clicked.connect(self.next_page)

        nav = QtWidgets.QHBoxLayout()
        nav.addWidget(self.prev_btn)
        nav.addWidget(self.page_label)
        nav.addWidget(self.next_btn)
        nav.addStretch()

        layout = QtWidgets.QVBoxLayout()
        layout.addWidget(self.label, stretch=1)
        layout.addLayout(nav)
        self.setLayout(layout)
        self._update_buttons()

    def set_document(self, path: Path) -> None:
        if fitz is None:
            self.label.setText("PyMuPDF not installed. PDF viewer unavailable.")
            return
        try:
            self._doc = fitz.open(path)
            self._page_index = 0
            self._render_page()
        except Exception as exc:  # noqa: BLE001
            self.label.setText(f"Failed to load PDF: {exc}")
            self._doc = None
        self._update_buttons()

    def _render_page(self) -> None:
        if not self._doc:
            return
        page = self._doc.load_page(self._page_index)
        pix = page.get_pixmap(dpi=120)
        image = QtGui.QImage(pix.samples, pix.width, pix.height, pix.stride, QtGui.QImage.Format_RGBA8888)
        self.label.setPixmap(QtGui.QPixmap.fromImage(image))
        self.page_label.setText(f"{self._page_index + 1}/{len(self._doc)}")

    def next_page(self) -> None:
        if self._doc and self._page_index < len(self._doc) - 1:
            self._page_index += 1
            self._render_page()
        self._update_buttons()

    def prev_page(self) -> None:
        if self._doc and self._page_index > 0:
            self._page_index -= 1
            self._render_page()
        self._update_buttons()

    def _update_buttons(self) -> None:
        total = len(self._doc) if self._doc else 0
        self.prev_btn.setEnabled(self._page_index > 0)
        self.next_btn.setEnabled(self._doc is not None and self._page_index < total - 1)
        self.page_label.setText(f"{self._page_index + 1}/{total}")
