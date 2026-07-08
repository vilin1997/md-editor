from pathlib import Path

import pytest

from md_editor.file_service import (
    list_markdown_entries,
    read_markdown,
    read_markdown_preview,
    save_markdown,
)


def test_list_markdown_entries_returns_directories_and_markdown_files_only(tmp_path: Path):
    (tmp_path / "notes").mkdir()
    (tmp_path / "draft.md").write_text("# Draft", encoding="utf-8")
    (tmp_path / "README.MD").write_text("# Readme", encoding="utf-8")
    (tmp_path / "image.png").write_text("not markdown", encoding="utf-8")

    entries = list_markdown_entries(tmp_path)

    assert [entry.name for entry in entries] == ["notes", "draft.md", "README.MD"]
    assert [entry.is_dir for entry in entries] == [True, False, False]


def test_read_and_save_markdown_round_trip(tmp_path: Path):
    path = tmp_path / "note.md"
    path.write_text("before", encoding="utf-8")

    assert read_markdown(path) == "before"

    save_markdown(path, "# After\n\nUpdated.")

    assert path.read_text(encoding="utf-8") == "# After\n\nUpdated."


def test_read_markdown_rejects_non_markdown_files(tmp_path: Path):
    path = tmp_path / "note.txt"
    path.write_text("plain", encoding="utf-8")

    with pytest.raises(ValueError):
        read_markdown(path)


def test_small_preview_reads_full_file(tmp_path: Path):
    path = tmp_path / "note.md"
    path.write_text("line 1\nline 2\n", encoding="utf-8")

    preview = read_markdown_preview(path, max_bytes=1024, line_limit=1)

    assert preview.text == "line 1\nline 2\n"
    assert preview.truncated is False
    assert preview.displayed_lines is None


def test_large_preview_reads_only_first_limited_lines(tmp_path: Path):
    path = tmp_path / "large.md"
    path.write_text("1\n2\n3\n4\n", encoding="utf-8")

    preview = read_markdown_preview(path, max_bytes=1, line_limit=2)

    assert preview.text == "1\n2\n"
    assert preview.truncated is True
    assert preview.displayed_lines == 2
    assert preview.original_size_bytes == path.stat().st_size
