# tests/test_republican_calendar.py
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import date
from decadi import (
    republican_date,
    is_republican_leap_year,
    decade_day,
    DECADE_DAYS,
)


class TestIsRepublicanLeapYear:
    def test_year_4_is_leap(self):
        assert is_republican_leap_year(4) is True

    def test_year_100_is_not_leap(self):
        assert is_republican_leap_year(100) is False

    def test_year_400_is_leap(self):
        assert is_republican_leap_year(400) is True

    def test_year_1_is_not_leap(self):
        assert is_republican_leap_year(1) is False

    def test_year_8_is_leap(self):
        assert is_republican_leap_year(8) is True


class TestRepublicanDate:
    def test_epoch_day(self):
        result = republican_date(date(1792, 9, 22))
        assert result == "Primidi 1 Vendémiaire I"

    def test_known_date_2026(self):
        # June 15, 2026: Year CCXXXIV starts Sept 22, 2025
        # Days from Sept 22 to June 15 = 266 days (0-indexed)
        # 266 // 30 = month 8 (Prairial), 266 % 30 + 1 = day 27
        # 85367 days since epoch -> 85367 % 10 = 7 -> Octidi
        result = republican_date(date(2026, 6, 15))
        assert result == "Octidi 27 Prairial CCXXXIV"

    def test_pre_epoch(self):
        result = republican_date(date(1789, 7, 14))
        assert result == "(pre-epoch)"

    def test_new_year(self):
        # 85101 days since epoch -> 85101 % 10 = 1 -> Duodi
        result = republican_date(date(2025, 9, 22))
        assert result == "Duodi 1 Vendémiaire CCXXXIV"

    def test_last_day_of_year(self):
        # Day 364 (0-indexed) of non-leap Year CCXXXIV = 5th sansculottide
        result = republican_date(date(2026, 9, 21))
        assert result == "Jour des Récompenses CCXXXIV"

    def test_sansculottide_first(self):
        # Day 360 (0-indexed) = 1st complementary day
        result = republican_date(date(2026, 9, 17))
        assert result == "Jour de la Vertu CCXXXIV"

    def test_leap_year_6th_sansculottide(self):
        # Republican Year IV is a leap year (4 % 4 == 0)
        # Sept 21, 1796 = day 365 of Year IV → 6th sansculottide
        result = republican_date(date(1796, 9, 21))
        assert result == "Jour de la Révolution IV"

    def test_month_names_order(self):
        # 85131 days since epoch -> 85131 % 10 = 1 -> Duodi
        result = republican_date(date(2025, 10, 22))
        assert result == "Duodi 1 Brumaire CCXXXIV"


class TestDecadeDay:
    """Décade (10-day week) day names, indexed by days since the epoch."""

    def test_decade_days_list(self):
        assert DECADE_DAYS == [
            "Primidi", "Duodi", "Tridi", "Quartidi", "Quintidi",
            "Sextidi", "Septidi", "Octidi", "Nonidi", "Décadi",
        ]

    def test_epoch_day_is_primidi(self):
        # Day 0 of the Republican calendar is a Primidi.
        assert decade_day(0) == "Primidi"

    def test_offset_days(self):
        assert decade_day(1) == "Duodi"
        assert decade_day(3) == "Quartidi"
        assert decade_day(9) == "Décadi"

    def test_wraparound_at_ten(self):
        # The décade cycle repeats every 10 days.
        assert decade_day(10) == "Primidi"
        assert decade_day(11) == "Duodi"
        assert decade_day(20) == "Primidi"

    def test_large_offset(self):
        assert decade_day(85367) == "Octidi"  # 85367 % 10 == 7

    def test_republican_date_includes_decade_name(self):
        # A date 10 days after the epoch is again a Primidi (11 Vendémiaire).
        result = republican_date(date(1792, 10, 2))
        assert result == "Primidi 11 Vendémiaire I"

    def test_sansculottides_have_no_decade_name(self):
        # Complementary days keep their celebration name, no décade prefix.
        result = republican_date(date(2026, 9, 17))
        assert not result.startswith(("Primidi", "Duodi", "Décadi"))
        assert result == "Jour de la Vertu CCXXXIV"
