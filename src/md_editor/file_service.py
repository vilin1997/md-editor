from __future__ import annotations

from dataclasses import dataclass
from html import escape
from pathlib import Path
from typing import Iterable, List

LARGE_FILE_BYTES = 10 * 1024 * 1024
PREVIEW_LINE_LIMIT = 100


@dataclass(frozen=True)
class DirectoryEntry:
    path: Path
    name: str
    is_dir: bool
    size_bytes: int | None = None
    readable: bool = True


@dataclass(frozen=True)
class PreviewResult:
    text: str
    truncated: bool
    original_size_bytes: int
    displayed_lines: int | None = None


def list_markdown_entries(folder: Path) -> List[DirectoryEntry]:
    """Return only immediate child directories and Markdown files."""
    folder = Path(folder)
    if not folder.is_dir():
        raise NotADirectoryError(f"{folder} is not a directory")

    entries: list[DirectoryEntry] = []
    for child in _safe_iterdir(folder):
        try:
            is_dir = child.is_dir()
        except OSError:
            continue

        if is_dir:
            entries.append(
                DirectoryEntry(path=child, name=child.name, is_dir=True, size_bytes=None)
            )
        elif child.suffix.lower() == ".md":
            size = _safe_size(child)
            entries.append(
                DirectoryEntry(
                    path=child,
                    name=child.name,
                    is_dir=False,
                    size_bytes=size,
                    readable=size is not None,
                )
            )

    return sorted(entries, key=lambda entry: (not entry.is_dir, entry.name.casefold()))


def read_markdown(path: Path) -> str:
    path = _validate_markdown_file(path)
    return path.read_text(encoding="utf-8", errors="replace")


def read_markdown_preview(
    path: Path,
    max_bytes: int = LARGE_FILE_BYTES,
    line_limit: int = PREVIEW_LINE_LIMIT,
) -> PreviewResult:
    path = _validate_markdown_file(path)
    size = path.stat().st_size

    if size <= max_bytes:
        return PreviewResult(
            text=path.read_text(encoding="utf-8", errors="replace"),
            truncated=False,
            original_size_bytes=size,
            displayed_lines=None,
        )

    lines: list[str] = []
    with path.open("r", encoding="utf-8", errors="replace") as handle:
        for _ in range(line_limit):
            line = handle.readline()
            if line == "":
                break
            lines.append(line)

    return PreviewResult(
        text="".join(lines),
        truncated=True,
        original_size_bytes=size,
        displayed_lines=len(lines),
    )


def save_markdown(path: Path, content: str) -> None:
    path = _validate_markdown_path(path)
    path.write_text(content, encoding="utf-8")


def render_markdown(markdown_text: str) -> str:
    try:
        import markdown
    except ModuleNotFoundError:
        return f"<pre>{escape(markdown_text)}</pre>"

    return markdown.markdown(
        markdown_text,
        extensions=["extra", "sane_lists"],
        output_format="html5",
    )


def _safe_iterdir(folder: Path) -> Iterable[Path]:
    try:
        return folder.iterdir()
    except PermissionError:
        return []


def _safe_size(path: Path) -> int | None:
    try:
        if not path.is_file():
            return None
        return path.stat().st_size
    except OSError:
        return None


def _validate_markdown_file(path: Path) -> Path:
    path = _validate_markdown_path(path)
    if not path.is_file():
        raise FileNotFoundError(f"{path} is not a file")
    return path


def _validate_markdown_path(path: Path) -> Path:
    path = Path(path)
    if path.suffix.lower() != ".md":
        raise ValueError(f"{path} is not a Markdown file")
    return path
