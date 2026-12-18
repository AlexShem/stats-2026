# Сборка материалов. Переменная N: номер семинара, например make handout N=01

VENV := uv run
SEM  := $(wildcard seminars/$(N)-*/seminar-$(N).qmd)

.PHONY: help book preview handout handouts mock lab labs all publish clean lint test new

help:  ## показать список целей
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | sed 's/:.*##/\t/' | expand -t 12

book:  ## книга для студентов (HTML): _output/book/
	$(VENV) quarto render

preview:  ## книга с автообновлением в браузере
	$(VENV) quarto preview

handout:  ## PDF-раздатка одного семинара: make handout N=01
	@test -n "$(SEM)" || { echo "Нет семинара с N=$(N)"; exit 1; }
	$(VENV) quarto render $(SEM) --profile handout --to pdf

mock:  ## PDF пробных контрольных: _output/handouts/exams/
	$(VENV) quarto render exams/mock-midterm.qmd --profile handout --to pdf
	$(VENV) quarto render exams/mock-midterm-stats.qmd --profile handout --to pdf

handouts:  ## PDF-раздатки всех семинаров: _output/handouts/
	$(VENV) quarto render --profile handout --to pdf

lab:  ## блокноты лабораторной (заготовки и решения): make lab N=13 → _output/notebooks/
	@test -f labs/lab-$(N).py || { echo "Нет labs/lab-$(N).py"; exit 1; }
	$(VENV) python -m mephi_stats.notebooks labs/lab-$(N).py

labs:  ## блокноты всех лабораторных
	@for f in labs/lab-*.py; do $(VENV) python -m mephi_stats.notebooks $$f || exit 1; done

all: book handouts  ## книга и все раздатки

publish: all labs  ## собрать всё и выложить на GitHub Pages (ветка gh-pages)
	rm -rf _output/book/handouts _output/book/notebooks
	cp -r _output/handouts _output/book/handouts
	# На сайт идут только заготовки блокнотов; версии с решениями остаются локально
	mkdir -p _output/book/notebooks
	find _output/notebooks -maxdepth 1 -name 'lab-*.ipynb' ! -name '*-solutions.ipynb' \
	  -exec cp {} _output/book/notebooks/ \;
	# Готовые блокноты семинаров (без заготовок и решений) идут на сайт как есть
	cp notebooks/*.ipynb _output/book/notebooks/
	$(VENV) quarto publish gh-pages --no-render --no-prompt

new:  ## новый семинар из шаблона и ветки: make new N=03 SLUG=random-variables
	@test -n "$(N)" && test -n "$(SLUG)" || { echo "Нужны N и SLUG"; exit 1; }
	@[ "$$(git symbolic-ref --short HEAD)" = main ] || \
	  { echo "Сначала переключитесь на main: git checkout main"; exit 1; }
	git checkout -b seminar-$(N)
	mkdir -p seminars/$(N)-$(SLUG)
	sed -e "s/Семинар NN/Семинар $$(expr $(N) + 0)/" \
	    -e "s/sNN-/s$(N)-/g" \
	    -e "s/NN-SLUG/$(N)-$(SLUG)/g" \
	    -e "s/\bNN\b/$(N)/g" \
	    _templates/seminar.qmd > seminars/$(N)-$(SLUG)/seminar-$(N).qmd
	@echo "Создан seminars/$(N)-$(SLUG)/seminar-$(N).qmd на ветке seminar-$(N)"
	@echo "Впишите тему и дату и добавьте главу в book.chapters в _quarto.yml"

lint:  ## проверить python-код
	$(VENV) ruff check .
	$(VENV) ruff format --check .

test:  ## прогнать тесты
	$(VENV) pytest

clean:  ## удалить сборку и кеш freeze
	rm -rf _output .quarto _freeze
