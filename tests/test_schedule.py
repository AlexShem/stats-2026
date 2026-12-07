import datetime as dt

import pytest

from mephi_stats.schedule import (
    CLASS_DATES,
    MIDTERMS,
    POSTPONED,
    RESCHEDULED,
    SEMINAR_DATES,
    TUESDAYS,
    format_ru,
    seminar_date,
)

TUESDAY = 1


def test_sixteen_classes_two_midterms_none_postponed():
    assert len(TUESDAYS) == 16
    assert POSTPONED == []
    assert len(CLASS_DATES) == 16
    assert all(d.weekday() == TUESDAY for d in TUESDAYS)
    assert set(MIDTERMS) <= set(CLASS_DATES)
    assert len(MIDTERMS) == 2
    assert len(SEMINAR_DATES) == len(CLASS_DATES) - len(MIDTERMS) == 14


def test_only_rescheduled_dates_leave_tuesday():
    off = [d for d in CLASS_DATES if d.weekday() != TUESDAY]
    assert off == sorted(RESCHEDULED.values())
    assert SEMINAR_DATES == sorted(SEMINAR_DATES)


def test_seminar_06_moved_to_friday_9_october():
    assert seminar_date(6) == dt.date(2026, 10, 9)


def test_midterm_3_november_and_20_october_made_up_20_november():
    # Контрольная 3 ноября номера семинара не берёт. Занятие 20 октября
    # (переносили на 6 ноября, не состоялось) отработано в пятницу 20 ноября:
    # это семинар 10, вторники после него сдвинулись на единицу.
    assert RESCHEDULED[dt.date(2026, 10, 20)] == dt.date(2026, 11, 20)
    assert dt.date(2026, 10, 20) not in CLASS_DATES
    assert dt.date(2026, 11, 6) not in CLASS_DATES
    assert dt.date(2026, 11, 3) in MIDTERMS
    assert seminar_date(7) == dt.date(2026, 10, 27)
    assert seminar_date(8) == dt.date(2026, 11, 10)
    assert seminar_date(9) == dt.date(2026, 11, 17)
    assert seminar_date(10) == dt.date(2026, 11, 20)
    assert seminar_date(11) == dt.date(2026, 11, 24)
    assert seminar_date(12) == dt.date(2026, 12, 1)


def test_december_lab_midterm_and_friday_final_seminar():
    # 8 декабря лабораторная (семинар 13), 15 декабря контрольная по статистике
    # (номера нет), последнее занятие перенесено с 22 на пятницу 18 декабря.
    assert seminar_date(13) == dt.date(2026, 12, 8)
    assert dt.date(2026, 12, 15) in MIDTERMS
    assert RESCHEDULED[dt.date(2026, 12, 22)] == dt.date(2026, 12, 18)
    assert dt.date(2026, 12, 22) not in CLASS_DATES
    assert seminar_date(14) == dt.date(2026, 12, 18)


def test_semester_boundaries():
    assert SEMINAR_DATES[0] == dt.date(2026, 9, 8)
    assert SEMINAR_DATES[-1] == dt.date(2026, 12, 18)


def test_seminar_03_falls_on_22_september():
    # Дата на раздатке семинара 03: опорная точка всей серии.
    assert seminar_date(3) == dt.date(2026, 9, 22)


def test_seminar_date_is_one_indexed():
    assert seminar_date(1) == SEMINAR_DATES[0]
    with pytest.raises(ValueError):
        seminar_date(0)
    with pytest.raises(ValueError):
        seminar_date(len(SEMINAR_DATES) + 1)


def test_format_ru():
    assert format_ru(dt.date(2026, 9, 8)) == "8 сентября 2026"
