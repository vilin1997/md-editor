from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QSplitter,
    QStackedWidget,
    QTextBrowser,
    QToolBar,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from md_editor.file_service import (
    DirectoryEntry,
    list_markdown_entries,
    read_markdown,
    read_markdown_preview,
    render_markdown,
    save_markdown,
)

PATH_ROLE = Qt.UserRole
KIND_ROLE = Qt.UserRole + 1
LOADED_ROLE = Qt.UserRole + 2


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Markdown Folder Editor")
        self.resize(1100, 720)

        self.root_folder: Path | None = None
        self.current_file: Path | None = None

        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.itemSelectionChanged.connect(self._preview_selected_file)
        self.tree.itemExpanded.connect(self._load_expanded_directory)
        self.tree.itemDoubleClicked.connect(self._open_editor_for_item)

        self.preview = QTextBrowser()
        self.preview.setOpenExternalLinks(True)

        self.editor = QPlainTextEdit()
        self.empty_state = self._build_empty_state()

        self.stack = QStackedWidget()
        self.stack.addWidget(self.empty_state)
        self.stack.addWidget(self.preview)
        self.stack.addWidget(self.editor)

        splitter = QSplitter()
        splitter.addWidget(self.tree)
        splitter.addWidget(self.stack)
        splitter.setSizes([320, 780])
        self.setCentralWidget(splitter)

        self._create_actions()
        self.stack.setCurrentWidget(self.empty_state)

    def _build_empty_state(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setAlignment(Qt.AlignCenter)

        title = QLabel("Open a Markdown folder to begin")
        title.setAlignment(Qt.AlignCenter)

        button = QPushButton("Open Folder")
        button.clicked.connect(self.open_folder)

        layout.addWidget(title)
        layout.addWidget(button, alignment=Qt.AlignCenter)
        return panel

    def _create_actions(self) -> None:
        open_action = QAction("Open Folder", self)
        open_action.triggered.connect(self.open_folder)

        save_action = QAction("Save", self)
        save_action.setShortcut("Ctrl+S")
        save_action.triggered.connect(self.save_current_file)

        ask_action = QAction("Ask Questions...", self)
        ask_action.setEnabled(False)

        profile_action = QAction("Profile Documents...", self)
        profile_action.setEnabled(False)

        file_menu = self.menuBar().addMenu("File")
        file_menu.addAction(open_action)
        file_menu.addAction(save_action)

        intelligence_menu = self.menuBar().addMenu("Intelligence")
        intelligence_menu.addAction(ask_action)
        intelligence_menu.addAction(profile_action)

        toolbar = QToolBar("Main")
        toolbar.addAction(open_action)
        toolbar.addAction(save_action)
        self.addToolBar(toolbar)

    def open_folder(self) -> None:
        selected = QFileDialog.getExistingDirectory(self, "Open Markdown Folder")
        if not selected:
            return

        self.root_folder = Path(selected)
        self.current_file = None
        self._load_root()

    def save_current_file(self) -> None:
        if self.current_file is None or self.stack.currentWidget() is not self.editor:
            return

        try:
            save_markdown(self.current_file, self.editor.toPlainText())
        except Exception as exc:
            self._show_error("Could not save file", exc)
            return

        self.statusBar().showMessage(f"Saved {self.current_file.name}", 3000)
        self._show_preview(self.current_file)

    def _load_root(self) -> None:
        if self.root_folder is None:
            return

        self.tree.clear()
        root_item = QTreeWidgetItem([self.root_folder.name])
        root_item.setData(0, PATH_ROLE, str(self.root_folder))
        root_item.setData(0, KIND_ROLE, "dir")
        root_item.setData(0, LOADED_ROLE, False)
        self.tree.addTopLevelItem(root_item)
        self._populate_directory_item(root_item)
        root_item.setExpanded(True)
        self.stack.setCurrentWidget(self.empty_state)

    def _populate_directory_item(self, parent_item: QTreeWidgetItem) -> None:
        folder = Path(parent_item.data(0, PATH_ROLE))
        parent_item.takeChildren()

        try:
            entries = list_markdown_entries(folder)
        except Exception as exc:
            self._show_error("Could not load folder", exc)
            return

        for entry in entries:
            item = self._make_item(entry)
            parent_item.addChild(item)

        parent_item.setData(0, LOADED_ROLE, True)

    def _make_item(self, entry: DirectoryEntry) -> QTreeWidgetItem:
        label = entry.name if entry.readable else f"{entry.name} (no access)"
        item = QTreeWidgetItem([label])
        item.setData(0, PATH_ROLE, str(entry.path))
        item.setData(0, KIND_ROLE, "dir" if entry.is_dir else "file")
        item.setData(0, LOADED_ROLE, False)
        if not entry.readable:
            item.setToolTip(
                0,
                "The app cannot read this file with the current macOS permissions.",
            )
        if entry.is_dir:
            item.addChild(QTreeWidgetItem(["Loading..."]))
        return item

    def _load_expanded_directory(self, item: QTreeWidgetItem) -> None:
        if item.data(0, KIND_ROLE) != "dir" or item.data(0, LOADED_ROLE):
            return

        self._populate_directory_item(item)

    def _preview_selected_file(self) -> None:
        items = self.tree.selectedItems()
        if not items:
            return

        item = items[0]
        if item.data(0, KIND_ROLE) == "file":
            self._show_preview(Path(item.data(0, PATH_ROLE)))

    def _open_editor_for_item(self, item: QTreeWidgetItem) -> None:
        if item.data(0, KIND_ROLE) != "file":
            return

        file_path = Path(item.data(0, PATH_ROLE))
        try:
            self.editor.setPlainText(read_markdown(file_path))
        except Exception as exc:
            self._show_error("Could not open file", exc)
            return

        self.current_file = file_path
        self.stack.setCurrentWidget(self.editor)
        self.statusBar().showMessage(f"Editing {file_path.name}")

    def _show_preview(self, file_path: Path) -> None:
        try:
            preview = read_markdown_preview(file_path)
            html = render_markdown(preview.text)
        except Exception as exc:
            self._show_error("Could not preview file", exc)
            return

        if preview.truncated:
            html = (
                "<p><strong>Large file preview truncated.</strong> "
                f"Showing the first {preview.displayed_lines} lines of "
                f"{preview.original_size_bytes:,} bytes.</p><hr>"
                f"{html}"
            )

        self.preview.setHtml(html)
        self.stack.setCurrentWidget(self.preview)
        self.statusBar().showMessage(f"Previewing {file_path.name}")

    def _show_error(self, title: str, exc: Exception) -> None:
        QMessageBox.critical(self, title, self._format_error(exc))

    def _format_error(self, exc: Exception) -> str:
        if isinstance(exc, PermissionError):
            return (
                f"Permission denied:\n{exc.filename or exc}\n\n"
                "If this file is under Desktop, Documents, Downloads, or another "
                "protected macOS location, grant your terminal/Python app file access "
                "or choose a folder inside this project workspace."
            )
        return str(exc)


def run(argv: list[str]) -> int:
    app = QApplication(argv)
    window = MainWindow()
    window.show()
    return app.exec()
