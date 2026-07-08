.PHONY: install test run package

install:
	pip install -e ".[dev]"

test:
	pytest

run:
	python -m md_editor.app

package:
	pyinstaller --name md-editor --windowed src/md_editor/app.py

