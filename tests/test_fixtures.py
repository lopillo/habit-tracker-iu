from datetime import datetime, timedelta

from analytics import (
    get_longest_streak,
    get_longest_streak_for_habit,
)
from database import DatabaseManager
from fixtures import (
    FIXTURE_CREATION_DATE,
    PREDEFINED_HABITS,
    create_sample_data,
)
from habit_manager import HabitManager


def test_create_sample_data_is_idempotent(
    tmp_path,
):
    """
    Verify that repeated fixture loading does not create
    duplicate habits or completion records.
    """
    database_file = (
        tmp_path
        / "test_habit_tracker.db"
    )

    database = DatabaseManager(
        database_file
    )

    manager = HabitManager(
        database
    )

    create_sample_data(
        manager
    )

    habits_first_run = (
        manager.get_habits()
    )

    completions_first_run = (
        manager.get_completions()
    )

    create_sample_data(
        manager
    )

    habits_second_run = (
        manager.get_habits()
    )

    completions_second_run = (
        manager.get_completions()
    )

    assert (
        len(habits_first_run)
        == 5
    )

    assert (
        len(habits_second_run)
        == 5
    )

    assert (
        len(completions_first_run)
        == len(
            completions_second_run
        )
    )


def test_predefined_habits_include_daily_and_weekly():
    """
    Verify that exactly five predefined habits exist and
    that the mandatory daily and weekly periods are present.
    """
    periodicities = {
        habit["periodicity"]
        for habit
        in PREDEFINED_HABITS
    }

    assert (
        len(PREDEFINED_HABITS)
        == 5
    )

    assert (
        "daily"
        in periodicities
    )

    assert (
        "weekly"
        in periodicities
    )


def test_each_predefined_habit_has_completion_data(
    tmp_path,
):
    """
    Verify that every predefined habit contains sample
    completion data.
    """
    database_file = (
        tmp_path
        / "test_habit_tracker.db"
    )

    database = DatabaseManager(
        database_file
    )

    manager = HabitManager(
        database
    )

    create_sample_data(
        manager
    )

    habits = (
        manager.get_habits()
    )

    for habit in habits:
        completions = (
            manager.get_completions(
                habit.id
            )
        )

        assert (
            len(completions)
            > 0
        )


def test_fixture_data_covers_four_week_period(
    tmp_path,
):
    """
    Verify that predefined completion records belong to
    the four-week period from 1 through 28 October 2026.
    """
    database_file = (
        tmp_path
        / "test_habit_tracker.db"
    )

    database = DatabaseManager(
        database_file
    )

    manager = HabitManager(
        database
    )

    create_sample_data(
        manager
    )

    habits = (
        manager.get_habits()
    )

    period_start = datetime(
        2026,
        10,
        1,
        18,
        0,
    )

    period_end = (
        period_start
        + timedelta(days=27)
    )

    for habit in habits:
        completions = (
            manager.get_completions(
                habit.id
            )
        )

        completion_dates = [
            completion[
                "completed_at"
            ]
            for completion
            in completions
        ]

        assert completion_dates

        assert (
            min(completion_dates)
            >= period_start
        )

        assert (
            max(completion_dates)
            <= period_end
        )


def test_predefined_habits_exist_before_completions(
    tmp_path,
):
    """
    Verify chronological consistency of the fixture data.

    Every predefined habit must be created before any
    completion associated with that habit.
    """
    database_file = (
        tmp_path
        / "test_habit_tracker.db"
    )

    database = DatabaseManager(
        database_file
    )

    manager = HabitManager(
        database
    )

    create_sample_data(
        manager
    )

    habits = (
        manager.get_habits()
    )

    for habit in habits:
        completions = (
            manager.get_completions(
                habit.id
            )
        )

        assert (
            habit.created_at
            == FIXTURE_CREATION_DATE
        )

        for completion in completions:
            assert (
                habit.created_at
                <= completion[
                    "completed_at"
                ]
            )


def test_fixture_data_supports_analytics(
    tmp_path,
):
    """
    Verify that fixture data can be processed directly
    by the functional analytics module.
    """
    database_file = (
        tmp_path
        / "test_habit_tracker.db"
    )

    database = DatabaseManager(
        database_file
    )

    manager = HabitManager(
        database
    )

    create_sample_data(
        manager
    )

    habits = (
        manager.get_habits()
    )

    completions = (
        manager.get_completions()
    )

    call_family = next(
        habit
        for habit in habits
        if habit.name
        == "Call Family"
    )

    streak = (
        get_longest_streak_for_habit(
            call_family,
            completions,
        )
    )

    assert streak == 4

    habit, longest_streak = (
        get_longest_streak(
            habits,
            completions,
        )
    )

    assert habit is not None
    assert longest_streak > 0
