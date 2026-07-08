.PHONY: install test run package docker-build docker-run

install:
	pip install -e ".[dev]"

test:
	pytest

run:
	python -m md_editor.app

package:
	pyinstaller --name md-editor --windowed src/md_editor/app.py

docker-build:
	docker build -t md-editor .

docker-run:
	docker run --rm -p 6080:6080 -v "$(PWD):/workspace/notes" md-editor
