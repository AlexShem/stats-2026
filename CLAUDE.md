# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repository is

Materials for the **seminar (exercise-session) half** of a probability and
statistics course at MEPhI, autumn semester 2026. Someone else lectures; Alex
runs the seminars. Everything rendered from this repo is **for students**: a
Quarto book (course guide with solutions and Python examples) and a printable
PDF handout per seminar.

**All student-facing and document content is in Russian.** Prose, task
statements, figure labels, axis titles, and captions are Russian. Code
identifiers, file names, and directory slugs stay in Latin script. Comments in
code are Russian, matching the surrounding style.

Schedule: Tuesdays, 2026-09-08 through 2026-12-18, 16 planned slots. The
series started a week after the calendar start of the semester, so seminar 3
falls on 2026-09-22. Seminar 6 moved to Fri 2026-10-09. The 2026-10-20 slot was
moved to Fri 2026-11-06, did not take place there, and was made up on
Fri 2026-11-20; the 2026-12-22 slot moved to Fri 2026-12-18 (`RESCHEDULED`;
`POSTPONED` is empty). Two midterms: probability on Tue 2026-11-03, statistics
on Tue 2026-12-15 (students who missed the first write a combined
probability + statistics variant that day). A midterm is a class but not a
seminar: no seminar chapter, no seminar number (`MIDTERMS`). So there are 16
classes (`CLASS_DATES`) and 14 seminars (`SEMINAR_DATES`), numbered in date
order: seminar 7 is 2026-10-27, seminar 8 is 2026-11-10, seminar 9 is
2026-11-17, seminar 10 is Fri 2026-11-20, seminars 11–13 are the Tuesdays
2026-11-24 through 2026-12-08 (13 is a live-coding lab), seminar 14 is
Fri 2026-12-18 (extra topics: Markov chains, reinforcement learning). The practice midterm («пробная
контрольная») is a book chapter in `exams/`; the real variants and their key
live only in the gitignored `midterm/` (the repo is public). The dates are generated, not hand-maintained: see
`src/mephi_stats/schedule.py`; the chapters' own `date:` fields must agree
with what it produces.

## Semester plan and decisions: `PLANNING.md`

**Read `PLANNING.md` before planning or writing a seminar.** It holds the
schedule as actually held, the log of decisions (which topics go into which
seminar and why, the midterm date, what moved to the statistics half), open
questions for Alex, and which Гмурман pages the next seminar still needs.
When a decision is made in conversation, append it to the log there with the
date and update its table; when the dates change, change `schedule.py` too.

The repo is public, so `PLANNING.md` holds schedule and topics only. Which
problems are kept back for a контрольная goes in the local, gitignored
`gmurman-contents.md` («Не разобраны … Свободны для контрольной»), never in
a tracked file.

## Git-ветки для новых семинаров

Работа над новым семинаром всегда начинается в отдельной ветке, никогда не
прямо в `main`: `make new N=04 SLUG=random-variables` сам создаёт и
переключает на ветку `seminar-04` (и откажется работать, если текущая ветка
не `main`). `main` получает семинар только через слияние, когда глава готова:

```bash
git checkout main
git merge --no-ff seminar-04
git branch -d seminar-04
git push
make publish   # когда пора обновить сайт
```

Слияние делается вручную: автоматической цели для него нет. Причина в
безопасности: если репозиторий когда-нибудь станет публичным или его увидят
студенты, `main` (то, что видно по умолчанию) не должен показывать
недописанный семинар.

## Local-only files (gitignored)

`gmurman.pdf`, `gmurman-contents.md`, `problems/` and `lectures/` are **not in
git** (copyright / the lecturer's material) and were purged from the history
before the repo was published. They exist only on Alex's machine. On a fresh
clone they are absent: do not treat that as a bug and do not recreate them;
ask Alex instead. Never `git add -f` them.

## `gmurman.pdf`: NEVER open this file

`gmurman.pdf` in the repo root is Гмурман, "Руководство к решению задач по теории
вероятностей и математической статистике" (Высшая школа, 1979), the book seminar
problems are drawn from.

**Do not read it, ever, with any tool.** Not `Read`, not `pdftotext`, not page
extraction, not a subagent. It is a 16 MB scan: the pages are images with no text
layer, so every attempt returns nothing usable and burns a large amount of
context. It is gitignored and stays local.

Two machine-readable substitutes exist, and both should be checked before asking
Alex for anything:

- **`gmurman-contents.md`**: the full table of contents with page numbers, plus
  a seminar-to-paragraph mapping table. Use it to work out *which pages to ask
  for*.
- **`problems/`**, the problem bank: pages Alex has already transcribed, with
  statements, solutions and answers in plain Markdown. If a problem is in there,
  it is already available; do not ask for it again. See `problems/README.md`.

**When a seminar needs problems the bank does not yet cover, stop and ask Alex.**
Name the
chapter, paragraph and page range from `gmurman-contents.md`, and ask him to open
the PDF there and paste the statements (and the answers from «Ответы», p. 373).
Never invent a problem and attribute it to Гмурман, and never guess a problem
number. Problems Alex pastes are transcribed verbatim, keeping the book's
numbering; problems written from scratch are marked as such. See the source
convention below.

Keep the mapping table at the bottom of `gmurman-contents.md` up to date as
seminars are planned.

## The one architectural idea: one source, book + handout

Each seminar is a single file `seminars/NN-slug/seminar-NN.qmd` that is both a
**chapter of the book** and the source of **that seminar's handout**. Both
outputs are read by students.

- **Book**: HTML, the default render. `_quarto.yml` has `project: type: book`
  and lists every chapter under `book.chapters`. Output: `_output/book/`.
- **Handout**, PDF, one per seminar: summary, problem statements, homework;
  no solutions, no code. Produced by the profile `handout`
  (`_quarto-handout.yml`), which switches the project type to `default` so each
  chapter renders as its own PDF. Output: `_output/handouts/`.

Book-only content is wrapped like this:

```markdown
::: {.content-hidden when-profile="handout"}
::: {.callout-tip collapse="true" title="Решение"}
Выкладка, ответ, проверка на Python.

::: {.callout-warning title="Типичная ошибка"}
…
:::
:::
:::
```

- Every solution is a **collapsed** `callout-tip` titled «Решение», so
  students try the problem first. Homework answers use the same callout titled
  «Ответы».
- `callout-warning` «Типичная ошибка» goes *inside* the solution (it usually
  gives the answer away), only where the mistake is common and short to state.
  `callout-note` «Для самопроверки» offers a twin problem with its answer.
- The «Код для этой главы» section with the setup cell is also wrapped, so the
  handout does not show an empty heading.

The wrapper, not the callout, is what hides content from the handout. After
adding a solution, render the handout and confirm the answer is absent.

Formats merge across profiles, so the handout render must pass `--to pdf`
explicitly. The Makefile targets already do.

## Commands

```bash
uv sync                                       # environment (Python 3.14)

make book                                     # book HTML → _output/book/
make preview                                  # book with live reload
make handout N=01                             # one student PDF
make handouts                                 # all student PDFs
make all                                      # book + all handouts
make publish                                  # make all + push the site to GitHub Pages (gh-pages)
make new N=03 SLUG=random-variables           # branch seminar-03 + scaffold from _templates/seminar.qmd
make lab N=13                                 # lab notebooks: labs/lab-13.py → _output/notebooks/ (student + solutions)
make test                                     # pytest (incl. chapter rules)
make lint                                     # ruff check + format --check
make clean                                    # drop _output, .quarto, _freeze
uv run pytest tests/test_schedule.py::test_format_ru   # a single test
```

`make new` creates and checks out `seminar-NN`, refusing to run unless the
current branch is `main` (see «Git-ветки для новых семинаров» above). It
does not touch `_quarto.yml`: add the new chapter to `book.chapters` by hand
(`tests/test_chapters.py` fails until you do).

Quarto must run inside the project venv so the `jupyter` engine finds the
dependencies: always `uv run quarto render …`, never bare `quarto render`.
PDF goes through LuaLaTeX from Quarto's TinyTeX.

## Writing for students

**Voice.** The reader is a student opening the book on their own. Write
straight to the point: what the scheme is, the derivation, the answer, the
check. No classroom directions («к доске», «даю условие и жду»), no timing
plans, no notes addressed to the seminar leader, no repo paths
(`problems/…`). Preparation notes for Alex do not live in this repo's
rendered files.

**Explicit Python.** Everything a chapter's code uses must be visible at the
top of that chapter:

- The first `{python}` cell (under «Код для этой главы», `echo: true`) holds
  **all** imports, the matplotlib `rcParams` setup, `rng`, and **every**
  `def`. Each function gets a short Russian docstring.
- Later cells contain no `import`, `def` or `lambda`; move them up.
- Chapters do not import from `mephi_stats`. Shared plotting code is copied
  into each chapter on purpose, so every chapter reads on its own.
- Before a check cell, one sentence says what the code verifies
  («Проверка: полный перебор 216 исходов.»).

`tests/test_chapters.py` enforces the cell rule, the absence of
`teacher-note`/`when-profile="prep"`/`mephi_stats`/`include: false` in
chapters, label uniqueness, and that every chapter is listed in the book.

## Conventions that are easy to get wrong

**No em dashes.** Nowhere in this repo, prose or code comments, student-facing
or this file: skip the em dash (—). Next to a number or a variable it reads
like a minus sign («5—10», «$x$—среднее»), and in text that is a habit worth
breaking anyway. Reach for a colon to introduce an explanation, a semicolon to
join two related clauses, a comma for an aside, parentheses for a true
parenthetical, or just start a new sentence. The en dash in numeric ranges
(«46–88») is a different character and stays.

**Notation: standard, not the lecturer's or the book's.** Everything shown
to students uses the standard notation of the field: $\E(X)$, $\Var(X)$,
$\Cov(X, Y)$, $\rho(X, Y)$, marginals $f_X$, $F_Y$, conditionals with a bar,
$f_{Y|X}(y \mid x)$, $\E(Y \mid X = x)$, $\Prob(A \mid B)$; parameters
$\mu$, $\sigma$, $N(\mu, \sigma^2)$, $\Sigma$; functions of a random variable
$g(X)$; $\Phi$ is the standard normal CDF ($\Phi(0) = 0{,}5$), not Гмурман's
Laplace function. The lecturer (`f_1(x)`, `f(y/x)`, `K_{xy}`, `r_{xy}`,
`M[X]`, `D[X]`, `m_x`) and Гмурман (`φ(x|y)`, `ψ(y|x)`, `μ_{xy}`, `a`, Laplace
`Φ` from 0) write things differently. **Their notation appears in exactly one
place: the «Обозначения» table at the beginning of the chapter** (a
`callout-note` at the top of «Краткая сводка»). Nowhere else: not in the
summary text, not in task statements (restate Гмурман's problems in standard
notation), not in solutions, captions or code output, and no asides like
«(у лектора: …)». Order of results still follows the lecture. Transcriptions
in `problems/` keep the book's notation verbatim. Seminars 3 and 5 predate
this rule (seminar 3 still uses the Laplace `Φ`); see the open questions in
`PLANNING.md`.

**Heading levels.** Chapter title comes from YAML `title`. In the body:
`##` for «Код для этой главы», «Краткая сводка», blocks and homework; `###` for
tasks. A body `#` would be numbered as a separate chapter. The handout profile
sets `shift-heading-level-by: -1`.

**Labels are unique across the whole book.** Prefix every label with the
seminar: `sec-s02-t5`, `fig-s02-t5`, `eq-s02-poisson`, `s02-t5-check`. Follow
Quarto cross-reference prefixes (`fig-`, `tbl-`, `sec-`, `eq-`); a plot cell
without a `fig-` label and `fig-cap` will not be referenceable. Refer to other
tasks in prose («задача 4») when the text also appears in the handout.

**Math macros are defined twice.** `\E`, `\Var`, `\Prob`, `\Cov`, `\indep`
live in the MathJax `include-in-header` of `_quarto.yml` *and* in the LaTeX
`include-in-header` of `_quarto-handout.yml`. Adding one means editing both
files, or it silently renders as literal text in one of the two outputs.

**Plots.** The setup cell sets a Cyrillic-capable font (matplotlib's default
has no Cyrillic; labels become boxes) and a palette that survives greyscale
printing. Copy that block from `_templates/seminar.qmd`.

**Randomness must be reproducible.** Seed with
`rng = np.random.default_rng(2026)` and never call the global `np.random`
functions. Where a simulation checks an analytic answer, print both side by
side so a drifting result is visible.

**Problem provenance.** Every task carries its source in the heading, so it is
always clear what may be re-derived and what was transcribed:
`### Задача 3 (Гмурман, гл. 2 § 1, № 24)` for a book problem,
`### Задача 3` alone for one written for this course. Never attach a Гмурман
number to a problem Alex did not paste from the book.

**`freeze: auto`** is on. Cell output is cached in `_freeze/` and reused until
the `.qmd` changes; after editing only `src/mephi_stats/`, run `make clean` or
touch the `.qmd`.

## `problems/`

The transcribed problem bank: `problems/gmurman/ch<NN>-<S>.md`, one file per
book paragraph, currently гл. 2 §§ 1–2 (problems 46–88). Each entry has the
statement verbatim, a type/difficulty line, a solution, and the answer.

Solutions are labelled by origin and the distinction matters:

- **Решение книжное**: printed in the book, transcribed as-is. Do not rewrite it
  into a slicker form; it is the reference for what students may have seen.
- **Решение наше**: the book leaves the problem for self-study, so the solution
  was written here.

**A book answer is not evidence on its own.** The book is assumed to contain
typos, so every answer (the book's included) gets recomputed independently
before it is trusted. That verdict lives in each problem's **Статус** field:
✅ сверено (book answer on p. 373, matched our computation), ✅ проверено (no
p. 373 entry, our recomputation confirmed the printed derivation),
⚠️ расхождение, or ❔ не проверено. Never use an answer marked ❔, and never
raise a status without actually running the check. `problems/README.md` lists
what each check consisted of.

Chapter `.qmd` files do **not** include these files; they restate the problems
they use. The duplication is deliberate: a seminar may trim or reorder a
statement, while the bank keeps the book's original.

Adding a paragraph Alex has pasted: create the file, keep the book's numbering
and `{#gNN}` anchors, recompute every answer with a scratch Python calculation
and record the verdict in **Статус** before committing, then update the table in
`problems/README.md` and the mapping table in `gmurman-contents.md`.
`problems/gmurman/answers-p373.md` already holds the answers for problems 90–109
(§§ 3–4), so those need no new request.

## `lectures/`

Lecture notes from the course lecturer land here as they arrive, named
`NN-topic.*` to line up with seminar numbers. When preparing a seminar, check
the matching lecture first: notation and the order of results in the exercises
should follow the lecture, not a textbook's own conventions.

## `labs/`: notebooks for live-coding labs

A lab seminar also gets a Jupyter notebook, opened in class. Its single
source is `labs/lab-NN.py` in percent format: `# %%` code shared by both
versions, `# %% skeleton` cells with `...` gaps (student version only),
`# %% solution` cells (solutions version only; also `# %% [markdown]
solution`). `make lab N=NN` builds `_output/notebooks/lab-NN.ipynb` and an
executed `lab-NN-solutions.ipynb`; `make publish` ships only the student
version. The first code cell holds all imports, data and `def`s, and its
data generation must match the chapter's setup cell (same seed, same order
of `rng` calls), so the chapter's answers equal the notebook's output.

## `src/mephi_stats/`

Build-side Python, installed as an editable package by `uv sync`:
`schedule.py` (semester dates, used by the schedule table in `index.qmd`)
and `notebooks.py` (builds the lab notebooks, see `labs/`).
It is **not** for chapter code; chapters define their helpers inline (see
«Explicit Python»).
