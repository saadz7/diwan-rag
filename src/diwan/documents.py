from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Passage:
    id: str
    title: str
    text: str


def split_sentences(text: str) -> list[str]:
    """Split after . ! ? or ؟ when followed by a space, so 1.5 and 9:00 stay whole."""
    parts = re.split(r"(?<=[.!?؟])\s+", text.strip())
    return [p for p in parts if p]


def parse_markdown(name: str, text: str) -> list[Passage]:
    """One passage per heading. Text before the first heading is kept under the file name."""
    passages: list[Passage] = []
    title, body = name, []

    def flush() -> None:
        content = " ".join(" ".join(body).split())
        if content:
            passages.append(Passage(f"{name}#{len(passages) + 1}", title, content))

    for line in text.splitlines():
        heading = re.match(r"#{1,6}\s+(.+)", line)
        if heading:
            flush()
            title, body = heading.group(1).strip(), []
        else:
            body.append(line)
    flush()
    return passages


def load_folder(folder: str | Path) -> list[Passage]:
    paths = sorted(p for p in Path(folder).rglob("*") if p.suffix in {".md", ".txt"})
    if not paths:
        raise FileNotFoundError(f"no .md or .txt files in {folder}")
    return [p for path in paths for p in parse_markdown(path.name, path.read_text(encoding="utf-8"))]
