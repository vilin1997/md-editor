# Markdown Folder Editor

A minimal local-first native GUI app for browsing, previewing, editing, and saving Markdown files in a user-selected folder.

## Technical Choices

- Python for fast iteration and readable file-system logic.
- PySide6 for a cross-platform native GUI on macOS and Windows.
- `pathlib` for path handling.
- `markdown` for Markdown-to-HTML rendering.
- pytest for service-layer tests.
- PyInstaller as the intended packaging path.

## Features

- Open a folder from the GUI.
- Browse only immediate child folders and `.md` files, with lazy loading when folders are expanded.
- Select a Markdown file to see a rendered preview.
- Double-click a Markdown file to edit it.
- Save edits back to disk, overwriting the original file.
- Preview files larger than 10 MB by rendering only the first 100 lines.
- Disabled stubs for future document Q&A and profiling features under the `Intelligence` menu.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

If your local pip is old and editable install fails, upgrade the packaging tools first:

```bash
python -m pip install --upgrade pip setuptools wheel
```

On Windows:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
```

## Run

```bash
md-editor
```

or:

```bash
python -m md_editor.app
```

## Test

```bash
pytest
```

## Package

```bash
pyinstaller --name md-editor --windowed src/md_editor/app.py
```

I would validate the PyInstaller build on both macOS and Windows before shipping. If I could not verify Windows locally, I would add a Windows CI job or use a Windows VM to confirm startup, folder selection, preview, edit, and save.

