# tests/test_republican_calendar.py
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import date, timedelta

import pytest

from decadi import (
    REPUBLICAN_EPOCH,
    RepublicanDate,
    gregorian_from_republican,
    is_republican_leap_year,
    republican_components,
    republican_date,
    to_roman,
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
        assert result == "1 Vendémiaire I"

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
        assert result == "1 Vendémiaire CCXXXIV"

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
        assert result == "1 Brumaire CCXXXIV"


class TestRepublicanComponents:
    def test_epoch_components(self):
        assert republican_components(date(1792, 9, 22)) == RepublicanDate(
            year=1, month=1, day=1, day_in_year=1, complementary_day=None
        )

    def test_month_transition_components(self):
        # Day after 30 Vendémiaire is 1 Brumaire
        assert republican_components(date(1792, 10, 22)) == RepublicanDate(
            year=1, month=2, day=1, day_in_year=31, complementary_day=None
        )

    def test_last_regular_day_components(self):
        # 30th day of the 12th month = day 360 of the year
        assert republican_components(date(1793, 9, 16)) == RepublicanDate(
            year=1, month=12, day=30, day_in_year=360, complementary_day=None
        )

    def test_first_complementary_day_components(self):
        assert republican_components(date(1793, 9, 17)) == RepublicanDate(
            year=1, month=None, day=None, day_in_year=361, complementary_day=1
        )

    def test_sixth_complementary_day_of_leap_year(self):
        # Year IV is a sextile year: 366 days, ending 21 September 1796
        assert republican_components(date(1796, 9, 21)) == RepublicanDate(
            year=4, month=None, day=None, day_in_year=366, complementary_day=6
        )

    def test_pre_epoch_is_none(self):
        assert republican_components(date(1789, 7, 14)) is None

    def test_round_trip(self):
        for today in (date(1792, 9, 22), date(1837, 4, 1), date(2042, 9, 21)):
            components = republican_components(today)
            assert gregorian_from_republican(components) == today
            assert republican_components(gregorian_from_republican(components)) == components

    @staticmethod
    def _days_to_year_start(year):
        days = 0
        for candidate in range(1, year):
            days += 366 if is_republican_leap_year(candidate) else 365
        return days

    def test_matches_linear_count_across_the_400_year_cycle(self):
        # The fast cycle-based path must agree with a plain year-by-year count,
        # including across the 400-year Romme cycle boundary.
        for year in (399, 400, 401, 402, 800, 801):
            length = 366 if is_republican_leap_year(year) else 365
            start = REPUBLICAN_EPOCH + timedelta(days=self._days_to_year_start(year))
            assert republican_components(start) == RepublicanDate(
                year=year, month=1, day=1, day_in_year=1, complementary_day=None
            )
            last = start + timedelta(days=length - 1)
            components = republican_components(last)
            assert components.year == year, year
            assert components.day_in_year == length, year
            assert gregorian_from_republican(components) == last, year


class TestHistoricalCheckpoints:
    """Fixed dates recorded independently of the sweep."""

    def test_epoch(self):
        assert republican_date(date(1792, 9, 22)) == "1 Vendémiaire I"

    def test_year_2_start(self):
        # The Republic was proclaimed on 22 September 1792, so Year II starts
        # one Romme year (365 days) later.
        assert republican_date(date(1793, 9, 16)) == "30 Fructidor I"
        assert republican_date(date(1793, 9, 21)) == "Jour des Récompenses I"
        assert republican_date(date(1793, 9, 22)) == "1 Vendémiaire II"

    def test_sextile_year_iv_last_day(self):
        assert republican_date(date(1796, 9, 21)) == "Jour de la Révolution IV"

    @pytest.mark.xfail(
        reason=(
            "The historical Republican calendar put the complementary days in "
            "years III/VII/XI (Romme's original plan), so 18 Brumaire VIII was "
            "9 November 1799; decadi uses year % 4 == 0 instead and lands one "
            "day early. Pre-existing convention difference, out of scope here."
        )
    )
    def test_coup_of_18_brumaire(self):
        # 18 Brumaire an VIII = 9 November 1799 (the Coup of 18 Brumaire).
        assert republican_date(date(1799, 11, 9)) == "18 Brumaire VIII"


class TestConsecutiveDaySweep:
    """Sweep every day from the epoch through the end of Republican year 250."""

    SWEEP_END = date(2042, 9, 21)  # last day of year 250

    def test_day_in_year_advances_by_one_or_resets(self):
        previous = None
        current = republican_components(REPUBLICAN_EPOCH)
        today = REPUBLICAN_EPOCH

        while today <= self.SWEEP_END:
            if previous is None:
                assert current == RepublicanDate(
                    year=1, month=1, day=1, day_in_year=1, complementary_day=None
                )
            elif current.day_in_year == 1:
                # Year boundary: the previous year ended on 365 or 366 days.
                assert current.year == previous.year + 1, today
                expected_length = (
                    366 if is_republican_leap_year(previous.year) else 365
                )
                assert previous.day_in_year == expected_length, today
            else:
                assert current.year == previous.year, today
                assert current.day_in_year == previous.day_in_year + 1, today
                if previous.month is not None:
                    # Regular month: the day advances, or the month rolls over.
                    if previous.day < 30:
                        assert current.month == previous.month, today
                        assert current.day == previous.day + 1, today
                    elif previous.month < 12:
                        assert current.month == previous.month + 1, today
                        assert current.day == 1, today
                    else:
                        # 30 Fructidor is followed by the first complementary day.
                        assert current.month is None, today
                        assert current.complementary_day == 1, today
                else:
                    assert current.month is None, today
                    assert current.complementary_day == previous.complementary_day + 1, today

            previous = current
            today += timedelta(days=1)
            current = republican_components(today)

    def test_year_lengths_and_output_format(self):
        lengths = {}
        today = REPUBLICAN_EPOCH
        while today <= self.SWEEP_END:
            components = republican_components(today)
            assert components is not None
            # Every date must convert and format without raising, and the
            # formatted string must carry the same year as the components.
            text = republican_date(today)
            assert text.endswith(to_roman(components.year)), (today, text)
            lengths[components.year] = lengths.get(components.year, 0) + 1
            today += timedelta(days=1)

        # A year is 365 or 366 days long, matching the Romme rule.
        for year, count in lengths.items():
            expected = 366 if is_republican_leap_year(year) else 365
            assert count == expected, year

        # Both year kinds are covered by the swept range.
        assert any(length == 366 for length in lengths.values())
        assert any(length == 365 for length in lengths.values())

    def test_round_trip_for_every_swept_date(self):
        today = REPUBLICAN_EPOCH
        while today <= self.SWEEP_END:
            components = republican_components(today)
            gregorian = gregorian_from_republican(components)
            assert gregorian == today, today
            assert republican_components(gregorian) == components, today
            today += timedelta(days=1)
