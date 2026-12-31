# tests/test_republican_calendar.py
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import date
from decadi import (
    DÉCADE_NAMES,
    décade_menu_line,
    décade_name,
    is_republican_leap_year,
    republican_date,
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
        result = republican_date(date(2026, 6, 15))
        assert result == "27 Prairial CCXXXIV"

    def test_pre_epoch(self):
        result = republican_date(date(1789, 7, 14))
        assert result == "(pre-epoch)"

    def test_new_year(self):
        result = republican_date(date(2025, 9, 22))
        assert result == "Primidi 1 Vendémiaire CCXXXIV"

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
        result = republican_date(date(2025, 10, 22))
        assert result == "Primidi 1 Brumaire CCXXXIV"


class TestDecadeName:
    def test_ten_names_in_order(self):
        assert DÉCADE_NAMES == [
            "Primidi", "Duodi", "Tridi", "Quartidi", "Quintidi",
            "Sextidi", "Septidi", "Octidi", "Nonidi", "Décadi",
        ]

    def test_name_for_days_1_to_10(self):
        assert décade_name(1) == "Primidi"
        assert décade_name(2) == "Duodi"
        assert décade_name(3) == "Tridi"
        assert décade_name(4) == "Quartidi"
        assert décade_name(5) == "Quintidi"
        assert décade_name(6) == "Sextidi"
        assert décade_name(7) == "Septidi"
        assert décade_name(8) == "Octidi"
        assert décade_name(9) == "Nonidi"
        assert décade_name(10) == "Décadi"

    def test_no_name_for_days_11_to_30(self):
        for day in range(11, 31):
            assert décade_name(day) == ""

    def test_no_name_out_of_range(self):
        assert décade_name(0) == ""
        assert décade_name(31) == ""
        assert décade_name(-1) == ""


class TestRepublicanDateWithDecade:
    # Prairial year CCXXXIV starts 2026-05-20 (day 1 of the 9th month).
    def test_day_1_is_primidi(self):
        result = republican_date(date(2026, 5, 20))
        assert result == "Primidi 1 Prairial CCXXXIV"

    def test_day_5_is_quintidi(self):
        result = republican_date(date(2026, 5, 24))
        assert result == "Quintidi 5 Prairial CCXXXIV"

    def test_day_10_is_decadi(self):
        result = republican_date(date(2026, 5, 29))
        assert result == "Décadi 10 Prairial CCXXXIV"

    def test_day_11_has_no_decade_name(self):
        result = republican_date(date(2026, 5, 30))
        assert result == "11 Prairial CCXXXIV"

    def test_day_27_has_no_decade_name(self):
        result = republican_date(date(2026, 6, 15))
        assert result == "27 Prairial CCXXXIV"

    def test_sansculottides_have_no_decade_name(self):
        result = republican_date(date(2026, 9, 17))
        assert result == "Jour de la Vertu CCXXXIV"


class TestDecadeMenuLine:
    def test_name_and_position(self):
        # Quintidi 5 Prairial CCXXXIV
        assert décade_menu_line(date(2026, 5, 24)) == "Quintidi, day 5"

    def test_day_7_is_septidi(self):
        assert décade_menu_line(date(2026, 5, 26)) == "Septidi, day 7"

    def test_decadi_noted_as_rest_day(self):
        assert décade_menu_line(date(2026, 5, 29)) == "Décadi, day 10 — rest day"

    def test_no_line_for_days_11_to_30(self):
        assert décade_menu_line(date(2026, 5, 30)) == ""  # 11 Prairial
        assert décade_menu_line(date(2026, 6, 15)) == ""  # 27 Prairial

    def test_no_line_for_sansculottides(self):
        # Outside the ten-day week
        assert décade_menu_line(date(2026, 9, 17)) == ""
        assert décade_menu_line(date(2026, 9, 21)) == ""

    def test_no_line_pre_epoch(self):
        assert décade_menu_line(date(1789, 7, 14)) == ""
