from datetime import datetime


class Habit:
    """
    Represent a habit tracked by the application.

    A Habit object stores the core information required for habit
    tracking: its database identifier, name, periodicity and creation
    timestamp. The class also validates the habit definition before it
    is stored or used by the rest of the application.

    Daily and weekly periodicities are required by the IU assignment.
    Monthly periodicity is implemented as an additional feature.
    """

    # Supported tracking periods.
    # Daily and weekly are required by the IU assignment.
    # Monthly is an additional implemented feature.
    VALID_PERIODICITIES = (
        "daily",
        "weekly",
        "monthly",
    )

    def __init__(
        self,
        name,
        periodicity,
        created_at=None,
        habit_id=None,
    ):
        """
        Initialize a Habit instance.

        If no creation timestamp is supplied, the current date and
        time are used automatically.

        Args:
            name: Name or task description of the habit.
            periodicity: Frequency with which the habit should be
                completed. Supported values are 'daily', 'weekly',
                and 'monthly'.
            created_at: Optional datetime representing when the habit
                was created.
            habit_id: Optional database identifier assigned to the
                habit.

        Raises:
            ValueError: If the habit name is empty or the periodicity
                is unsupported.
        """
        self.id = habit_id
        self.name = name
        self.periodicity = periodicity.lower()
        self.created_at = created_at or datetime.now()

        self.validate()

    def validate(self):
        """
        Validate the habit name and periodicity.

        The method ensures that every Habit object contains a
        non-empty name and uses one of the supported tracking periods.

        Raises:
            ValueError: If the habit name is empty.
            ValueError: If the periodicity is unsupported.
        """
        if not self.name.strip():
            raise ValueError(
                "Habit name cannot be empty."
            )

        if self.periodicity not in self.VALID_PERIODICITIES:
            raise ValueError(
                "Periodicity must be 'daily', "
                "'weekly', or 'monthly'."
            )

    def __str__(self):
        """
        Return a human-readable representation of the habit.

        Returns:
            A string containing the habit name and its periodicity.
        """
        return (
            f"{self.name} "
            f"({self.periodicity})"
        )
