from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from PySide6 import QtCore, QtWidgets

from .backend_api import BackendAPI, Component, ExtractionRecord, InProcessBackend
from .widgets.pdf_viewer import PDFViewer


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self, backend: Optional[BackendAPI] = None) -> None:
        super().__init__()
        self.setWindowTitle("MinerU → KiCAD")
        self.backend = backend or InProcessBackend()
        self.current_record: Optional[ExtractionRecord] = None
        self.current_path: Optional[Path] = None

        self.components_list = QtWidgets.QListWidget()
        self.packages_list = QtWidgets.QListWidget()
        self.pins_table = QtWidgets.QTableWidget(0, 3)
        self.pins_table.setHorizontalHeaderLabels(["Number", "Name", "Type"])
        self.pdf_viewer = PDFViewer()

        left_panel = QtWidgets.QWidget()
        left_layout = QtWidgets.QVBoxLayout(left_panel)
        left_layout.addWidget(QtWidgets.QLabel("Components"))
        left_layout.addWidget(self.components_list, stretch=1)
        left_layout.addWidget(QtWidgets.QLabel("Packages"))
        left_layout.addWidget(self.packages_list, stretch=1)

        right_panel = QtWidgets.QTabWidget()
        pins_tab = QtWidgets.QWidget()
        pins_layout = QtWidgets.QVBoxLayout(pins_tab)
        pins_layout.addWidget(self.pins_table)
        right_panel.addTab(pins_tab, "Pins")

        splitter = QtWidgets.QSplitter()
        splitter.addWidget(left_panel)
        splitter.addWidget(self.pdf_viewer)
        splitter.addWidget(right_panel)
        splitter.setStretchFactor(1, 2)

        container = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(container)
        layout.addWidget(splitter)
        container.setLayout(layout)
        self.setCentralWidget(container)

        self.status_bar = QtWidgets.QStatusBar()
        self.setStatusBar(self.status_bar)

        self._create_actions()
        self._connect_signals()

    def _create_actions(self) -> None:
        open_action = QtWidgets.QAction("Open MinerU Folder", self)
        open_action.triggered.connect(self._open_mineru_folder)
        extract_action = QtWidgets.QAction("Extract (offline)", self)
        extract_action.triggered.connect(lambda: self._run_extraction(offline=True))
        generate_action = QtWidgets.QAction("Generate outputs", self)
        generate_action.triggered.connect(self._generate_outputs)

        toolbar = self.addToolBar("Main")
        toolbar.addAction(open_action)
        toolbar.addAction(extract_action)
        toolbar.addAction(generate_action)

    def _connect_signals(self) -> None:
        self.components_list.currentRowChanged.connect(self._on_component_selected)
        self.packages_list.currentRowChanged.connect(self._on_package_selected)
        self.pins_table.itemChanged.connect(self._on_pin_edited)

    def _open_mineru_folder(self) -> None:
        folder = QtWidgets.QFileDialog.getExistingDirectory(self, "Select MinerU folder")
        if not folder:
            return
        self.current_path = Path(folder)
        try:
            doc = self.backend.load_mineru(self.current_path)
            pdf = doc.metadata.source_pdf if hasattr(doc, "metadata") and doc.metadata else None
            if pdf and Path(pdf).exists():
                self.pdf_viewer.set_document(Path(pdf))
            self.status_bar.showMessage(f"Loaded {folder}", 3000)
        except Exception as exc:  # noqa: BLE001
            QtWidgets.QMessageBox.critical(self, "Error", str(exc))

    def _run_extraction(self, offline: bool) -> None:
        if not self.current_path:
            QtWidgets.QMessageBox.information(self, "Info", "Open a MinerU folder first.")
            return
        try:
            record = self.backend.run_extraction(self.current_path, offline=offline)
            self.current_record = record
            self._populate_components(record.components)
            self.status_bar.showMessage("Extraction complete", 3000)
        except Exception as exc:  # noqa: BLE001
            QtWidgets.QMessageBox.critical(self, "Extraction failed", str(exc))

    def _populate_components(self, components: list[Component]) -> None:
        self.components_list.clear()
        for comp in components:
            item = QtWidgets.QListWidgetItem(comp.part_number)
            item.setData(QtCore.Qt.UserRole, comp)
            self.components_list.addItem(item)
        if components:
            self.components_list.setCurrentRow(0)

    def _on_component_selected(self, index: int) -> None:
        item = self.components_list.item(index)
        self.packages_list.clear()
        if not item:
            return
        comp: Component = item.data(QtCore.Qt.UserRole)
        for pkg in comp.packages:
            pkg_item = QtWidgets.QListWidgetItem(pkg.name)
            pkg_item.setData(QtCore.Qt.UserRole, pkg)
            self.packages_list.addItem(pkg_item)
        if comp.packages:
            self.packages_list.setCurrentRow(0)

    def _on_package_selected(self, index: int) -> None:
        item = self.packages_list.item(index)
        if not item:
            self.pins_table.setRowCount(0)
            return
        pkg = item.data(QtCore.Qt.UserRole)
        pins = getattr(pkg, "pins", [])
        self.pins_table.blockSignals(True)
        self.pins_table.setRowCount(len(pins))
        for row, pin in enumerate(pins):
            self.pins_table.setItem(row, 0, QtWidgets.QTableWidgetItem(str(getattr(pin, "number", ""))))
            self.pins_table.setItem(row, 1, QtWidgets.QTableWidgetItem(str(getattr(pin, "name", ""))))
            self.pins_table.setItem(row, 2, QtWidgets.QTableWidgetItem(str(getattr(pin, "electrical_type", ""))))
        self.pins_table.blockSignals(False)

    def _on_pin_edited(self, item: QtWidgets.QTableWidgetItem) -> None:
        comp_item = self.components_list.currentItem()
        pkg_item = self.packages_list.currentItem()
        if not comp_item or not pkg_item:
            return
        pkg = pkg_item.data(QtCore.Qt.UserRole)
        row = item.row()
        field = item.column()
        if row >= len(pkg.pins):
            return
        pin = pkg.pins[row]
        if field == 0:
            pin.number = item.text()
        elif field == 1:
            pin.name = item.text()
        elif field == 2:
            pin.electrical_type = item.text()
        pkg.pins[row] = pin
        self.status_bar.showMessage("Pin updated", 2000)

    def _generate_outputs(self) -> None:
        if not self.current_record:
            QtWidgets.QMessageBox.information(self, "Info", "Run extraction first.")
            return
        target = Path("output")
        target.mkdir(exist_ok=True)
        paths = self.backend.generate_outputs(self.current_record, target)
        QtWidgets.QMessageBox.information(
            self, "Generate", f"Generation stub.\nPaths created: {json.dumps([str(p) for p in paths], indent=2)}"
        )
