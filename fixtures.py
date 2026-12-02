from datetime import datetime, timedelta


# Five predefined habits required for the IU portfolio.
# Daily and weekly periodicities satisfy the mandatory
# assignment requirements.
PREDEFINED_HABITS = [
    {
        "name": "Drink Water",
        "periodicity": "daily",
    },
    {
        "name": "Exercise",
        "periodicity": "daily",
    },
    {
        "name": "Read 20 Minutes",
        "periodicity": "daily",
    },
    {
        "name": "Call Family",
        "periodicity": "weekly",
    },
    {
        "name": "Clean Apartment",
        "periodicity": "weekly",
    },
]


# The predefined habits are created before their first
# sample completion. Using a fixed timestamp keeps the
# fixture deterministic and logically consistent.
FIXTURE_CREATION_DATE = datetime(
    2026,
    9,
    30,
    18,
    0,
)

# Completion tracking starts one day after the habits
# are created and covers exactly 28 days.
FIXTURE_START_DATE = datetime(
    2026,
    10,
    1,
    18,
    0,
)


def create_sample_data(manager):
    """
    Create the predefined habits and four weeks of tracking data.

    The function is designed to be idempotent. Running it multiple
    times does not create duplicate predefined habits or duplicate
    completion records.

    Args:
        manager: HabitManager instance used to create habits and
            completion records.
    """
    habits = _get_or_create_habits(
        manager
    )

    completion_data = (
        _build_completion_data(
            habits
        )
    )

    _insert_missing_completions(
        manager,
        completion_data,
    )


def _get_or_create_habits(manager):
    """
    Load or create the five predefined habits.

    Existing predefined habits are reused by name. Missing habits
    are created with the deterministic fixture creation timestamp.

    Args:
        manager: HabitManager instance used to retrieve and create
            habits.

    Returns:
        A dictionary mapping each predefined habit name to its
        corresponding Habit object.
    """
    existing_habits = (
        manager.get_habits()
    )

    habits_by_name = {
        habit.name.lower(): habit
        for habit in existing_habits
    }

    predefined_habits = {}

    for habit_data in PREDEFINED_HABITS:
        name = habit_data["name"]
        periodicity = (
            habit_data["periodicity"]
        )

        existing_habit = (
            habits_by_name.get(
                name.lower()
            )
        )

        if existing_habit is not None:
            habit = existing_habit

        else:
            habit = manager.create_habit(
                name,
                periodicity,
                created_at=(
                    FIXTURE_CREATION_DATE
                ),
            )

        predefined_habits[name] = habit

    return predefined_habits


def _build_completion_data(habits):
    """
    Build deterministic four-week completion data.

    Completion timestamps cover the period from 1 October 2026
    through 28 October 2026. Missed periods are deliberately
    included so that analytics can demonstrate both successful
    and broken streaks.

    Args:
        habits: Dictionary containing the predefined Habit objects.

    Returns:
        A list of tuples containing habit IDs and completion
        datetimes.
    """
    completion_data = []

    # Drink Water:
    # Completions are distributed across all four weeks.
    # Several missed days create multiple streaks.
    drink_water_days = [
        0, 1, 2, 3,
        5, 6, 7,
        9, 10, 11, 12,
        14, 15,
        17, 18, 19, 20, 21,
        23, 24,
        26, 27,
    ]

    for day in drink_water_days:
        completion_data.append(
            (
                habits[
                    "Drink Water"
                ].id,
                FIXTURE_START_DATE
                + timedelta(days=day),
            )
        )

    # Exercise:
    # Several consecutive blocks and missed days provide
    # useful daily streak test data.
    exercise_days = [
        0, 1, 2,
        4, 5, 6, 7,
        10, 11,
        14, 15, 16,
        20, 21, 22, 23,
        26, 27,
    ]

    for day in exercise_days:
        completion_data.append(
            (
                habits[
                    "Exercise"
                ].id,
                FIXTURE_START_DATE
                + timedelta(days=day),
            )
        )

    # Read 20 Minutes:
    # Includes the longest daily streak in the predefined
    # sample data.
    read_days = [
        0, 1,
        3, 4, 5, 6,
        8, 9, 10, 11, 12, 13,
        15, 16, 17, 18, 19, 20, 21,
        23, 24, 25,
        27,
    ]

    for day in read_days:
        completion_data.append(
            (
                habits[
                    "Read 20 Minutes"
                ].id,
                FIXTURE_START_DATE
                + timedelta(days=day),
            )
        )

    # Call Family:
    # One completion every seven days creates four
    # consecutive weekly periods.
    call_family_days = [
        0,
        7,
        14,
        21,
    ]

    for day in call_family_days:
        completion_data.append(
            (
                habits[
                    "Call Family"
                ].id,
                FIXTURE_START_DATE
                + timedelta(days=day),
            )
        )

    # Clean Apartment:
    # One deliberately missed week demonstrates a broken
    # weekly streak.
    clean_apartment_days = [
        2,
        16,
        23,
    ]

    for day in clean_apartment_days:
        completion_data.append(
            (
                habits[
                    "Clean Apartment"
                ].id,
                FIXTURE_START_DATE
                + timedelta(days=day),
            )
        )

    return completion_data


def _insert_missing_completions(
    manager,
    completion_data,
):
    """
    Insert completion records that do not already exist.

    Existing records are represented by a combination of habit ID
    and completion timestamp. This prevents fixture loading from
    producing duplicate completion events.

    Args:
        manager: HabitManager instance used to access persistence.
        completion_data: Iterable containing habit IDs and completion
            datetimes.
    """
    existing_completions = (
        manager.get_completions()
    )

    existing_records = {
        (
            completion["habit_id"],
            completion["completed_at"],
        )
        for completion
        in existing_completions
    }

    for habit_id, completed_at in (
        completion_data
    ):
        record = (
            habit_id,
            completed_at,
        )

        if record not in existing_records:
            manager.complete_habit(
                habit_id,
                completed_at,
            )

            existing_records.add(
                record
            )
