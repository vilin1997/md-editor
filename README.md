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

## Release Builds

GitHub Actions builds macOS and Windows release artifacts when a version tag is pushed:

```bash
git tag v0.1.0
git push origin v0.1.0
```

The workflow runs tests, builds with PyInstaller on each native runner, and uploads `md-editor-macos.zip` and `md-editor-windows.zip` to the matching GitHub Release.

## Docker

The Dockerfile builds the app, runs the test suite during image build, and starts the native GUI inside a virtual Linux desktop. The UI is exposed through noVNC so reviewers can verify the app with Docker and a browser, without installing Python or PySide6 locally.

Build the image:

```bash
docker build -t md-editor .
```

Run the app:

```bash
docker run --rm -p 6080:6080 -v "$PWD:/workspace/notes" md-editor
```

This command has two important Docker options:

- `-p 6080:6080` maps the container's noVNC web UI port to `localhost:6080` on your machine.
- `-v "$PWD:/workspace/notes"` mounts the current local directory into the container at `/workspace/notes`.

Then open:

```text
http://localhost:6080/vnc.html
```

Inside the app, choose `/workspace/notes` from the file picker. The container can only see folders that you explicitly mount with `-v`; it cannot browse your whole host filesystem by default.

To browse a different local folder, replace the left side of the volume mount. For example, to browse a folder on your Desktop:

```bash
docker run --rm -p 6080:6080 -v "$HOME/Desktop/my-notes:/workspace/notes" md-editor
```

On Windows PowerShell, use:

```powershell
docker run --rm -p 6080:6080 -v "${PWD}:/workspace/notes" md-editor
```

If port `6080` is already in use on your machine, map a different host port while keeping the container port as `6080`:

```bash
docker run --rm -p 6081:6080 -v "$PWD:/workspace/notes" md-editor
```

Then open `http://localhost:6081/vnc.html`.

The Docker image runs the GUI in Linux. Native macOS and Windows packaging would still be handled separately with PyInstaller and a CI matrix.
