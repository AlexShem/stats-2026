# %% [markdown]
# # Лабораторная 13. Статистика на Python
#
# Оценки, доверительные интервалы и критерии из семинаров 9–12 на данных,
# плюс новый вопрос: **взяты ли две выборки из одного распределения?**
#
# Как работать с блокнотом:
#
# 1. Выполните первую ячейку: в ней импорты, оформление графиков и данные.
# 2. В ячейках с `...` допишите код. Каждую величину сначала считаем
#    по формуле, потом сверяем с готовой функцией `scipy.stats`.
# 3. Уровень значимости везде $\alpha = 0{,}05$.

# %%
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

# Оформление графиков: шрифт с кириллицей и палитра, различимая при печати
PALETTE = ["#0b5394", "#b45309", "#2e7d32", "#7b1fa2", "#c62828", "#00838f"]
plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans", "Liberation Sans", "Noto Sans", "sans-serif"],
        "axes.unicode_minus": False,
        "axes.prop_cycle": plt.cycler(color=PALETTE),
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.3,
        "figure.dpi": 110,
        "figure.constrained_layout.use": True,
    }
)

# Генератор случайных чисел с фиксированным зерном: у всех одни и те же данные
rng = np.random.default_rng(2026)
ALPHA = 0.05

# Время ответа сервера, мс: 40 запросов к старой версии и 40 к новой
old = rng.normal(52, 6, size=40).round(1)
new = rng.normal(49, 10, size=40).round(1)

# Показания двух приборов, по 200 измерений одной и той же величины
x = rng.normal(10, 2, size=200).round(2)
y = (8 + rng.exponential(2, size=200)).round(2)


def ecdf(sample, t):
    """Эмпирическая функция распределения выборки в точках t: доля значений <= t."""
    return np.searchsorted(np.sort(sample), t, side="right") / len(sample)


print("old:", old[:8], "...")
print("new:", new[:8], "...")
print("x:  ", x[:8], "...")
print("y:  ", y[:8], "...")

# %% [markdown]
# ## Часть 1. Одна выборка: время ответа старой версии
#
# ### Задача 1. Выборочные характеристики
#
# Найдите объём $n$, выборочное среднее $\bar{x} = \frac{1}{n} \sum_{i=1}^{n} x_i$
# и исправленную дисперсию $s^2 = \frac{1}{n-1} \sum_{i=1}^{n} (x_i - \bar{x})^2$
# выборки `old` по определению (через суммы). Сверьте с `old.mean()`
# и `old.var(ddof=1)`. Что считает `old.var()` без `ddof`?

# %% skeleton
n = ...
xbar = ...
s2 = ...  # делитель n - 1
print(f"n = {n}, среднее = {xbar:.3f}, s^2 = {s2:.3f}")
print("numpy:", old.mean(), old.var(ddof=1), old.var())

# %% solution
n = len(old)
xbar = old.sum() / n
s2 = ((old - xbar) ** 2).sum() / (n - 1)
print(f"n = {n}, среднее = {xbar:.3f}, s^2 = {s2:.3f}")
print("numpy:", old.mean(), old.var(ddof=1), old.var())
# old.var() без ddof делит на n: это смещённая оценка, она меньше в (n - 1) / n раз
print("отношение var() / var(ddof=1) =", old.var() / old.var(ddof=1), "= (n-1)/n =", (n - 1) / n)

# %% [markdown]
# ### Задача 2. Доверительный интервал для среднего
#
# Постройте 95-процентный доверительный интервал для $\mu$ при неизвестной
# $\sigma$: $\bar{x} \pm t_{1-\alpha/2}(n-1)\, s/\sqrt{n}$. Квантиль закона
# Стьюдента: `stats.t.ppf(p, df)`. Сверьте с
# `stats.t.interval(0.95, df, loc, scale)`.

# %% skeleton
t_q = ...
half = ...
print(f"интервал: ({xbar - half:.3f}; {xbar + half:.3f})")
print("scipy:", stats.t.interval(1 - ALPHA, ..., loc=..., scale=...))

# %% solution
t_q = stats.t.ppf(1 - ALPHA / 2, n - 1)
half = t_q * np.sqrt(s2 / n)
print(f"t = {t_q:.4f}, интервал: ({xbar - half:.3f}; {xbar + half:.3f})")
print("scipy:", stats.t.interval(1 - ALPHA, n - 1, loc=xbar, scale=np.sqrt(s2 / n)))

# %% [markdown]
# ### Задача 3. Критерий для среднего
#
# Документация обещает среднее время ответа 50 мс. Проверьте
# $H_0\colon \mu = 50$ против $H_1\colon \mu \neq 50$:
# $T = \dfrac{\bar{x} - 50}{s/\sqrt{n}}$, $p = 2\,\mathbb{P}\left(T_{n-1} > |T|\right)$
# (`stats.t.sf`). Сверьте с `stats.ttest_1samp`. Согласуется ли вывод
# с интервалом из задачи 2?

# %% skeleton
T = ...
p = ...
print(f"T = {T:.3f}, p = {p:.4f}")
print("scipy:", stats.ttest_1samp(old, ...))

# %% solution
T = (xbar - 50) / np.sqrt(s2 / n)
p = 2 * stats.t.sf(abs(T), n - 1)
print(f"T = {T:.3f}, p = {p:.4f}")
print("scipy:", stats.ttest_1samp(old, 50))
print("H0 отвергаем" if p < ALPHA else "нет оснований отвергнуть H0")
# 50 не лежит в интервале из задачи 2, поэтому двусторонний критерий
# того же уровня отвергает H0: это одно и то же утверждение.

# %% [markdown]
# ## Часть 2. Две выборки: старая и новая версия
#
# ### Задача 4. Средние и дисперсии
#
# 1. Нарисуйте гистограммы `old` и `new` на одном графике
#    (`alpha=0.5`, общие границы столбцов).
# 2. Проверьте равенство дисперсий критерием Фишера (двусторонним):
#    $F = s^2_{\text{больш}} / s^2_{\text{меньш}}$,
#    $p = 2\,\mathbb{P}\left(F_{k_1, k_2} > F\right)$. В `scipy` готовой функции нет.
# 3. Сравните средние: `stats.ttest_ind(old, new)` (объединённая дисперсия)
#    и `stats.ttest_ind(old, new, equal_var=False)` (критерий Уэлча).
#    Каким из них здесь можно пользоваться?

# %% skeleton
bins = np.histogram_bin_edges(np.concatenate([old, new]), bins=12)
fig, ax = plt.subplots(figsize=(7, 3.5))
...
ax.set_xlabel("время ответа, мс")
ax.legend()
plt.show()

s2_old, s2_new = ..., ...
F = ...
p_F = ...
print(f"s^2: old = {s2_old:.2f}, new = {s2_new:.2f}; F = {F:.3f}, p = {p_F:.2e}")
print(stats.ttest_ind(old, new))
print(stats.ttest_ind(old, new, equal_var=False))

# %% solution
bins = np.histogram_bin_edges(np.concatenate([old, new]), bins=12)
fig, ax = plt.subplots(figsize=(7, 3.5))
ax.hist(old, bins=bins, alpha=0.5, label="старая версия")
ax.hist(new, bins=bins, alpha=0.5, label="новая версия")
ax.set_xlabel("время ответа, мс")
ax.set_ylabel("число запросов")
ax.legend()
plt.show()

s2_old, s2_new = old.var(ddof=1), new.var(ddof=1)
F = s2_new / s2_old  # в числителе большая дисперсия
p_F = 2 * stats.f.sf(F, len(new) - 1, len(old) - 1)
print(f"s^2: old = {s2_old:.2f}, new = {s2_new:.2f}; F = {F:.3f}, p = {p_F:.2e}")
print("граница f_0.975 =", stats.f.ppf(1 - ALPHA / 2, len(new) - 1, len(old) - 1))
print(stats.ttest_ind(old, new))
print(stats.ttest_ind(old, new, equal_var=False))

# %% [markdown] solution
# Дисперсии различаются очень сильно ($F \approx 5{,}6$, $p \sim 10^{-7}$),
# поэтому объединённый $t$ не годится, смотрим на Уэлча: $p \approx 0{,}46$,
# средние не различаются. Новая версия в среднем не быстрее и не медленнее,
# но гораздо менее стабильна. Одного сравнения средних мало.

# %% [markdown]
# ### Задача 5. Эмпирические функции распределения и критерий Колмогорова–Смирнова
#
# Критерий Колмогорова–Смирнова для двух выборок сравнивает распределения
# целиком: $D = \max_t |F_n(t) - G_m(t)|$, где $F_n$, $G_m$ есть
# эмпирические функции распределения. При $H_0$ (одно распределение)
# $D$ мало; при больших $n, m$ граница уровня 0,05 примерно
# $1{,}36\sqrt{(n+m)/(nm)}$.
#
# 1. Нарисуйте $F_n$ и $G_m$ (функция `ecdf` из первой ячейки,
#    `ax.step(..., where="post")`).
# 2. Найдите $D$: максимум достигается в точках выборок, поэтому достаточно
#    перебрать все значения объединённой выборки.
# 3. Сверьте со `stats.ks_2samp(old, new)`.

# %% skeleton
t = np.sort(np.concatenate([old, new]))
fig, ax = plt.subplots(figsize=(7, 3.5))
...
plt.show()

D = ...
D_crit = ...
print(f"D = {D:.3f}, граница = {D_crit:.3f}")
print(stats.ks_2samp(old, new))

# %% solution
t = np.sort(np.concatenate([old, new]))
fig, ax = plt.subplots(figsize=(7, 3.5))
ax.step(t, ecdf(old, t), where="post", label="$F_n$: старая")
ax.step(t, ecdf(new, t), where="post", label="$G_m$: новая")
gap = np.abs(ecdf(old, t) - ecdf(new, t))
i = gap.argmax()
ax.vlines(t[i], ecdf(old, t[i]), ecdf(new, t[i]), color="k", lw=2, label="$D$")
ax.set_xlabel("время ответа, мс")
ax.legend()
plt.show()

D = gap.max()
n_, m_ = len(old), len(new)
D_crit = 1.36 * np.sqrt((n_ + m_) / (n_ * m_))
print(f"D = {D:.3f} в точке {t[i]}, граница = {D_crit:.3f}")
print(stats.ks_2samp(old, new))

# %% [markdown]
# ## Часть 3. Критерий согласия Пирсона
#
# Данные разбиты на $k$ групп, $n_i$ есть наблюдённые частоты, $n p_i$ есть
# ожидаемые при $H_0$. Критерий
#
# $$\chi^2 = \sum_{i=1}^{k} \frac{(n_i - n p_i)^2}{n p_i}$$
#
# при $H_0$ имеет примерно закон $\chi^2$ с $k - 1 - r$ степенями свободы,
# где $r$ есть число параметров, оценённых по выборке. Нужно $n p_i \geq 5$.
# Область правосторонняя: $\chi^2 > \chi^2_{1-\alpha}(k - 1 - r)$.
#
# ### Задача 6. Правильная ли кость?
#
# Кость бросили 120 раз; грани 1–6 выпали 16, 25, 18, 22, 14, 25 раз.
# Проверьте гипотезу о том, что кость правильная. Сверьте со
# `stats.chisquare`.

# %% skeleton
counts = np.array([16, 25, 18, 22, 14, 25])
expected = ...
chi2 = ...
k = ...
print(f"chi2 = {chi2:.3f}, граница = {stats.chi2.ppf(1 - ALPHA, k):.3f}")
print(stats.chisquare(counts))

# %% solution
counts = np.array([16, 25, 18, 22, 14, 25])
expected = np.full(6, counts.sum() / 6)  # по 20
chi2 = ((counts - expected) ** 2 / expected).sum()
k = len(counts) - 1  # параметров не оценивали
print(f"chi2 = {chi2:.3f}, k = {k}, граница = {stats.chi2.ppf(1 - ALPHA, k):.3f}")
print(stats.chisquare(counts))
print("H0 отвергаем" if chi2 > stats.chi2.ppf(1 - ALPHA, k) else "нет оснований отвергнуть H0")

# %% [markdown]
# ### Задача 7. Нормально ли время ответа старой версии?
#
# Разбейте ось на 5 интервалов равной вероятности для $N(\bar{x}, s^2)$
# (границы: `stats.norm.ppf(np.linspace(0, 1, 6), xbar, s)`), тогда
# ожидаемая частота каждого интервала $n/5 = 8$. Посчитайте наблюдённые
# частоты (`np.histogram`), $\chi^2$ и $p$. Сколько степеней свободы, если
# $\mu$ и $\sigma$ оценены по той же выборке? Сверьте со
# `stats.chisquare(obs, exp, ddof=...)`.

# %% skeleton
edges = ...
obs = ...
exp = ...
chi2 = ...
k = ...
print(obs, f"chi2 = {chi2:.3f}, k = {k}, p = {stats.chi2.sf(chi2, k):.3f}")

# %% solution
edges = stats.norm.ppf(np.linspace(0, 1, 6), old.mean(), old.std(ddof=1))
obs = np.histogram(old, bins=edges)[0]
exp = np.full(5, len(old) / 5)
chi2 = ((obs - exp) ** 2 / exp).sum()
k = 5 - 1 - 2  # оценены два параметра
print("границы:", edges.round(2))
print(obs, f"chi2 = {chi2:.3f}, k = {k}, p = {stats.chi2.sf(chi2, k):.3f}")
print(stats.chisquare(obs, exp, ddof=2))

# %% [markdown]
# ## Часть 4. Однородность: из одного ли распределения две выборки?
#
# Два прибора измеряют одну и ту же величину, по 200 измерений (`x`, `y`).
#
# ### Задача 8. То, что мы уже умеем
#
# Сравните средние (`stats.ttest_ind`) и дисперсии (критерий Фишера).
# Можно ли по этим результатам сказать, что приборы одинаковы?

# %% skeleton
print(
    f"средние: {x.mean():.3f}, {y.mean():.3f}; дисперсии: {x.var(ddof=1):.3f}, {y.var(ddof=1):.3f}"
)
print(stats.ttest_ind(x, y))
F = ...
p_F = ...
print(f"F = {F:.3f}, p = {p_F:.3f}")

# %% solution
print(
    f"средние: {x.mean():.3f}, {y.mean():.3f}; дисперсии: {x.var(ddof=1):.3f}, {y.var(ddof=1):.3f}"
)
print(stats.ttest_ind(x, y))
F = x.var(ddof=1) / y.var(ddof=1)
p_F = 2 * stats.f.sf(F, len(x) - 1, len(y) - 1)
print(f"F = {F:.3f}, p = {p_F:.3f}")
# Оба критерия не видят различий. Но «средние и дисперсии равны»
# не значит «распределения одинаковы»: смотрим на картинку.

# %% [markdown]
# ### Задача 9. Картинка и критерий Колмогорова–Смирнова
#
# Нарисуйте рядом гистограммы (`density=True`) и эмпирические функции
# распределения `x` и `y`, затем примените `stats.ks_2samp`.

# %% skeleton
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 3.5))
...
plt.show()
print(stats.ks_2samp(x, y))

# %% solution
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 3.5))
bins = np.histogram_bin_edges(np.concatenate([x, y]), bins=20)
ax1.hist(x, bins=bins, density=True, alpha=0.5, label="прибор 1")
ax1.hist(y, bins=bins, density=True, alpha=0.5, label="прибор 2")
ax1.legend()
t = np.sort(np.concatenate([x, y]))
ax2.step(t, ecdf(x, t), where="post", label="прибор 1")
ax2.step(t, ecdf(y, t), where="post", label="прибор 2")
ax2.legend()
plt.show()
print(stats.ks_2samp(x, y))

# %% [markdown] solution
# Второй прибор даёт несимметричное распределение: значения не меньше 8
# и длинный правый хвост. Среднее и дисперсия совпадают, форма разная.
# Критерий Колмогорова–Смирнова это видит: $D \approx 0{,}21$, $p \approx 3 \cdot 10^{-4}$.

# %% [markdown]
# ### Задача 10. Критерий $\chi^2$ однородности
#
# Разбейте объединённую выборку на 6 интервалов по её квантилям
# (`np.quantile(..., np.linspace(0, 1, 7))`, крайние границы замените на
# $-\infty$ и $+\infty$) и составьте таблицу частот $2 \times 6$: строки есть приборы,
# столбцы есть интервалы. При $H_0$ ожидаемая частота клетки
# $E_{ij} = R_i C_j / N$ (сумма строки × сумма столбца / объём), критерий
#
# $$\chi^2 = \sum_{i,j} \frac{(n_{ij} - E_{ij})^2}{E_{ij}}$$
#
# имеет $(2 - 1)(6 - 1) = 5$ степеней свободы. Сверьте со
# `stats.chi2_contingency`.

# %% skeleton
edges = ...
table = np.array([np.histogram(x, edges)[0], np.histogram(y, edges)[0]])
E = ...
chi2 = ...
print(table)
print(f"chi2 = {chi2:.2f}, граница = {stats.chi2.ppf(1 - ALPHA, 5):.3f}")
print(stats.chi2_contingency(table))

# %% solution
edges = np.quantile(np.concatenate([x, y]), np.linspace(0, 1, 7))
edges[0], edges[-1] = -np.inf, np.inf
table = np.array([np.histogram(x, edges)[0], np.histogram(y, edges)[0]])
E = np.outer(table.sum(axis=1), table.sum(axis=0)) / table.sum()
chi2 = ((table - E) ** 2 / E).sum()
print(table)
print(E.round(1))
print(f"chi2 = {chi2:.2f}, граница = {stats.chi2.ppf(1 - ALPHA, 5):.3f}")
print(stats.chi2_contingency(table))

# %% [markdown]
# ## Часть 5. Моделирование: уровень и мощность
#
# ### Задача 11. Ошибается ли критерий в 5 % случаев?
#
# 1000 раз сгенерируйте две выборки по 50 значений из **одного** закона
# $N(10, 4)$ и примените `stats.ks_2samp`. Какая доля $p$-значений меньше 0,05?

# %% skeleton
rejected = 0
for _ in range(1000):
    ...
print("доля отвержений при H0:", rejected / 1000)

# %% solution
rejected = 0
for _ in range(1000):
    a = rng.normal(10, 2, size=50)
    b = rng.normal(10, 2, size=50)
    rejected += stats.ks_2samp(a, b).pvalue < ALPHA
print("доля отвержений при H0:", rejected / 1000)
# Доля немного меньше 0,05: точный критерий для дискретной статистики D
# консервативен, ошибка первого рода не больше alpha.

# %% [markdown]
# ### Задача 12. Мощность: $t$-критерий против Колмогорова–Смирнова
#
# Теперь выборки как у приборов: $N(10, 4)$ и $8 + Y$, где
# $Y \sim \mathrm{Exp}(\lambda)$, $\lambda = 1/2$ (среднее $1/\lambda = 2$).
# Для объёмов $n = 25, 50, 100, 200$ оцените по 500 повторениям долю
# отвержений $H_0$ критерием Стьюдента и критерием Колмогорова–Смирнова.
# Нарисуйте обе мощности как функции $n$.

# %% skeleton
sizes = [25, 50, 100, 200]
power_t, power_ks = [], []
for n_ in sizes:
    ...
fig, ax = plt.subplots(figsize=(6, 3.5))
...
plt.show()

# %% solution
sizes = [25, 50, 100, 200]
power_t, power_ks = [], []
for n_ in sizes:
    hits_t = hits_ks = 0
    for _ in range(500):
        a = rng.normal(10, 2, size=n_)
        b = 8 + rng.exponential(2, size=n_)
        hits_t += stats.ttest_ind(a, b).pvalue < ALPHA
        hits_ks += stats.ks_2samp(a, b).pvalue < ALPHA
    power_t.append(float(hits_t / 500))
    power_ks.append(float(hits_ks / 500))
print("n:   ", sizes)
print("t:   ", power_t)
print("KS:  ", power_ks)
fig, ax = plt.subplots(figsize=(6, 3.5))
ax.plot(sizes, power_t, "o-", label="критерий Стьюдента")
ax.plot(sizes, power_ks, "s-", label="Колмогоров–Смирнов")
ax.axhline(ALPHA, color="grey", ls="--", label=r"$\alpha$")
ax.set_xlabel("объём каждой выборки $n$")
ax.set_ylabel("доля отвержений $H_0$")
ax.legend()
plt.show()

# %% [markdown]
# ## Итоги
#
# | Вопрос | Критерий | `scipy.stats` |
# |:--|:--|:--|
# | $\mu = \mu_0$? | Стьюдента, одна выборка | `ttest_1samp` |
# | $\sigma_X^2 = \sigma_Y^2$? | Фишера | нет, через `f.sf` |
# | $\mu_X = \mu_Y$? | Стьюдента / Уэлча | `ttest_ind(equal_var=...)` |
# | закон задан полностью (кость)? | Пирсона $\chi^2$ | `chisquare` |
# | закон из семейства (нормальный)? | Пирсона, $k - 1 - r$ ст. св. | `chisquare(..., ddof=r)` |
# | две выборки из одного закона? | Колмогорова–Смирнова | `ks_2samp` |
# | то же, по интервалам | $\chi^2$ однородности | `chi2_contingency` |
#
# Критерии для средних и дисперсий отвечают только на свой вопрос.
# Равные средние и дисперсии не означают одинаковых распределений.
