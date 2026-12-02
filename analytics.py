from datetime import date, timedelta


def get_all_habits(habits):
    """
    Return all currently tracked habits.

    This function keeps the analytics interface explicit even
    though the input already contains the habit collection.

    Args:
        habits: Iterable containing Habit objects.

    Returns:
        A list containing all provided Habit objects.
    """
    return list(habits)


def get_habits_by_periodicity(
    habits,
    periodicity,
):
    """
    Return habits matching a selected periodicity.

    Functional programming is used through filter() and lambda
    so the original habit collection is not modified.

    Args:
        habits: Iterable containing Habit objects.
        periodicity: Period to filter by, such as 'daily',
            'weekly', or 'monthly'.

    Returns:
        A list containing only habits with the requested
        periodicity.
    """
    return list(
        filter(
            lambda habit:
            habit.periodicity == periodicity,
            habits,
        )
    )


def _get_period_key(
    completed_at,
    periodicity,
):
    """
    Convert a completion timestamp into its tracking period.

    Streak calculations compare periods rather than individual
    timestamps. This means multiple completions inside the same
    period count as one completed period.

    Args:
        completed_at: Datetime of a completion event.
        periodicity: Habit frequency.

    Returns:
        For daily habits:
            a date object.

        For weekly habits:
            a tuple containing ISO year and ISO week.

        For monthly habits:
            a tuple containing year and month.

    Raises:
        ValueError: If the periodicity is unsupported.
    """
    if periodicity == "daily":
        return completed_at.date()

    if periodicity == "weekly":
        iso_year, iso_week, _ = (
            completed_at.isocalendar()
        )

        return (
            iso_year,
            iso_week,
        )

    if periodicity == "monthly":
        return (
            completed_at.year,
            completed_at.month,
        )

    raise ValueError(
        "Unsupported periodicity."
    )


def _are_consecutive(
    previous,
    current,
    periodicity,
):
    """
    Determine whether two tracking periods are consecutive.

    The comparison depends on the habit periodicity:
    daily periods differ by one day, weekly periods by one
    ISO week, and monthly periods by one calendar month.

    Args:
        previous: Earlier normalized tracking period.
        current: Later normalized tracking period.
        periodicity: Habit frequency.

    Returns:
        True if the two periods are consecutive.
        False otherwise.
    """
    if periodicity == "daily":
        return (
            current - previous
            == timedelta(days=1)
        )

    if periodicity == "weekly":
        previous_year, previous_week = (
            previous
        )

        current_year, current_week = (
            current
        )

        # Convert ISO week identifiers into Monday dates.
        # This allows week transitions across years to be
        # compared safely.
        previous_date = date.fromisocalendar(
            previous_year,
            previous_week,
            1,
        )

        current_date = date.fromisocalendar(
            current_year,
            current_week,
            1,
        )

        return (
            current_date - previous_date
            == timedelta(weeks=1)
        )

    if periodicity == "monthly":
        previous_year, previous_month = (
            previous
        )

        current_year, current_month = (
            current
        )

        # Convert year/month pairs into sequential month indexes
        # so transitions such as December -> January are handled.
        previous_index = (
            previous_year * 12
            + previous_month
        )

        current_index = (
            current_year * 12
            + current_month
        )

        return (
            current_index
            - previous_index
            == 1
        )

    return False


def get_longest_streak_for_habit(
    habit,
    completions,
):
    """
    Calculate the longest completion streak for one habit.

    The function first filters completion records belonging to
    the selected habit. Completion timestamps are then converted
    into normalized tracking periods.

    A set is used so that multiple completions within the same
    daily, weekly, or monthly period count only once.

    Args:
        habit: Habit object whose streak should be calculated.
        completions: Iterable containing completion dictionaries.

    Returns:
        Integer representing the longest consecutive streak.
        Returns 0 when no completion records exist.
    """
    habit_completions = list(
        filter(
            lambda completion:
            completion["habit_id"]
            == habit.id,
            completions,
        )
    )

    if not habit_completions:
        return 0

    periods = sorted(
        {
            _get_period_key(
                completion[
                    "completed_at"
                ],
                habit.periodicity,
            )
            for completion
            in habit_completions
        }
    )

    if len(periods) == 1:
        return 1

    longest_streak = 1
    current_streak = 1

    for previous, current in zip(
        periods,
        periods[1:],
    ):
        if _are_consecutive(
            previous,
            current,
            habit.periodicity,
        ):
            current_streak += 1
        else:
            current_streak = 1

        longest_streak = max(
            longest_streak,
            current_streak,
        )

    return longest_streak


def get_longest_streak(
    habits,
    completions,
):
    """
    Find the habit with the longest streak overall.

    Functional programming is demonstrated with map() and lambda.
    Each habit is transformed into a tuple containing the Habit
    object and its calculated streak.

    Args:
        habits: Iterable containing Habit objects.
        completions: Iterable containing completion records.

    Returns:
        A tuple containing:
            - the Habit with the longest streak
            - the streak length

        Returns (None, 0) when no habits are available.
    """
    if not habits:
        return None, 0

    results = list(
        map(
            lambda habit: (
                habit,
                get_longest_streak_for_habit(
                    habit,
                    completions,
                ),
            ),
            habits,
        )
    )

    return max(
        results,
        key=lambda item: item[1],
    )
