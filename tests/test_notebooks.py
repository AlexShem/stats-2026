"""Блокноты лабораторных: заготовки и решения собираются из одного исходника."""

from pathlib import Path

import pytest

from mephi_stats.notebooks import build, parse

ROOT = Path(__file__).resolve().parent.parent
LABS = sorted(ROOT.glob("labs/lab-*.py"))


def test_parse_tags_and_markdown():
    cells = parse(
        "# %% [markdown]\n# # Заголовок\n# %%\nx = 1\n# %% skeleton\ny = ...\n"
        "# %% solution\ny = 2\n# %% [markdown] solution\n# Вывод.\n"
    )
    assert [(c.kind, c.tags) for c in cells] == [
        ("markdown", set()),
        ("code", set()),
        ("code", {"skeleton"}),
        ("code", {"solution"}),
        ("markdown", {"solution"}),
    ]
    assert cells[0].source() == "# Заголовок"


def test_unknown_tag_rejected():
    with pytest.raises(ValueError):
        parse("# %% soltuion\nx = 1\n")


@pytest.mark.parametrize("path", LABS, ids=lambda p: p.name)
def test_versions_differ_only_by_tagged_cells(path):
    cells = parse(path.read_text(encoding="utf-8"))
    student = build(cells, drop="solution").cells
    solutions = build(cells, drop="skeleton").cells
    assert sum("skeleton" in c.tags for c in cells) == sum(
        c.kind == "code" and "solution" in c.tags for c in cells
    ), "у каждой заготовки должно быть решение"
    assert len(student) == len(cells) - sum("solution" in c.tags for c in cells)
    assert len(solutions) == len(cells) - sum("skeleton" in c.tags for c in cells)
    # Первая ячейка кода (импорты и данные) одна и та же в обеих версиях
    first = next(c for c in student if c.cell_type == "code")
    assert first.source == next(c for c in solutions if c.cell_type == "code").source
