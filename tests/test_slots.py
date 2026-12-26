import sys, os
from datetime import date, datetime
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from slots import free_slots

HOURS = {"mon": ["10:00", "13:00"]}
MON = date(2026, 12, 28)


def test_slots_fit_inside_working_hours():
    s = free_slots(MON, HOURS, 60, 30, [], datetime(2026, 12, 1))
    assert [t.strftime("%H:%M") for t in s] == ["10:00", "10:30", "11:00", "11:30", "12:00"]


def test_busy_interval_and_past_times_are_skipped():
    busy = [(datetime(2026, 12, 28, 11, 0), datetime(2026, 12, 28, 12, 0))]
    s = free_slots(MON, HOURS, 60, 30, busy, datetime(2026, 12, 28, 10, 15))
    assert [t.strftime("%H:%M") for t in s] == ["12:00"]


def test_closed_day_has_no_slots():
    assert free_slots(date(2026, 12, 27), HOURS, 30, 30, [], datetime(2026, 12, 1)) == []
