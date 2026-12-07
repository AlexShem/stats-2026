"""Сборка блокнотов лабораторной из одного исходника в формате percent.

Исходник: обычный .py, ячейки разделены строками ``# %%``.

- ``# %% [markdown]``: текст; у строк снимается префикс ``# ``.
- ``# %%``: код, одинаковый в обеих версиях.
- ``# %% skeleton``: заготовка с пропусками ``...``, только в версии для студентов.
- ``# %% solution``: решение, только в версии с решениями.

Метка ``solution`` работает и для текста: ``# %% [markdown] solution``.

Запуск: ``uv run python -m mephi_stats.notebooks labs/lab-13.py`` пишет
``_output/notebooks/lab-13.ipynb`` (студенты) и ``lab-13-solutions.ipynb``
(решения, выполненный, с выводом).
"""

from __future__ import annotations

import argparse
import re
from dataclasses import dataclass, field
from pathlib import Path

import nbformat
from nbclient import NotebookClient

HEADER = re.compile(r"^# %%(?P<rest>.*)$")
TAGS = {"skeleton", "solution"}


@dataclass
class Cell:
    """Ячейка исходника: тип, метки и строки текста."""

    kind: str
    tags: set[str] = field(default_factory=set)
    lines: list[str] = field(default_factory=list)

    def source(self) -> str:
        """Текст ячейки без пустых строк по краям; у markdown снят префикс комментария."""
        lines = self.lines
        if self.kind == "markdown":
            lines = [re.sub(r"^# ?", "", line) for line in lines]
        return "\n".join(lines).strip("\n")


def parse(text: str) -> list[Cell]:
    """Разбивает исходник на ячейки по строкам ``# %%``."""
    cells: list[Cell] = []
    for line in text.splitlines():
        match = HEADER.match(line)
        if match:
            rest = match["rest"]
            kind = "markdown" if "[markdown]" in rest else "code"
            words = set(rest.replace("[markdown]", " ").split())
            unknown = words - TAGS
            if unknown:
                raise ValueError(f"неизвестные метки ячейки: {sorted(unknown)} в строке {line!r}")
            cells.append(Cell(kind, words))
        elif cells:
            cells[-1].lines.append(line)
    return [c for c in cells if c.source()]


def build(cells: list[Cell], drop: str) -> nbformat.NotebookNode:
    """Блокнот из ячеек без ячеек с меткой ``drop``."""
    nb = nbformat.v4.new_notebook()
    nb.metadata["kernelspec"] = {
        "name": "python3",
        "display_name": "Python 3",
        "language": "python",
    }
    nb.metadata["language_info"] = {"name": "python"}
    for cell in cells:
        if drop in cell.tags:
            continue
        make = (
            nbformat.v4.new_markdown_cell if cell.kind == "markdown" else nbformat.v4.new_code_cell
        )
        nb.cells.append(make(cell.source()))
    return nb


def main() -> None:
    """Пишет версию для студентов и выполненную версию с решениями."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("source", type=Path)
    parser.add_argument("--out", type=Path, default=Path("_output/notebooks"))
    args = parser.parse_args()

    cells = parse(args.source.read_text(encoding="utf-8"))
    args.out.mkdir(parents=True, exist_ok=True)
    stem = args.source.stem

    student = build(cells, drop="solution")
    nbformat.write(student, args.out / f"{stem}.ipynb")

    solutions = build(cells, drop="skeleton")
    NotebookClient(
        solutions, timeout=600, resources={"metadata": {"path": str(args.out)}}
    ).execute()
    nbformat.write(solutions, args.out / f"{stem}-solutions.ipynb")

    for name in (f"{stem}.ipynb", f"{stem}-solutions.ipynb"):
        print(args.out / name)


if __name__ == "__main__":
    main()
