from datetime import datetime

from habit import Habit


class HabitManager:
    """
    Coordinate habit-related operations between the application
    and the database layer.

    This class represents the application coordination layer
    defined in the project architecture. It keeps user-interface
    logic separate from the Habit domain model and persistence.
    """

    def __init__(self, database):
        """
        Initialize the HabitManager.

        Args:
            database: DatabaseManager instance used to store and
                retrieve habits and completion records.
        """
        self.database = database

    def create_habit(
        self,
        name,
        periodicity,
        created_at=None,
    ):
        """
        Create a new habit and save it to the database.

        The Habit class performs validation before the object is
        persisted. When no creation timestamp is provided, the
        current date and time are used automatically.

        The optional created_at argument is mainly useful for
        deterministic fixture data and automated tests.

        Args:
            name: Name or task description of the habit.
            periodicity: Tracking frequency. Supported values are
                'daily', 'weekly', and 'monthly'.
            created_at: Optional datetime representing when the
                habit was created.

        Returns:
            The newly created and persisted Habit object.

        Raises:
            ValueError: If the habit name or periodicity is invalid.
        """
        habit = Habit(
            name,
            periodicity,
            created_at=created_at,
        )

        self.database.save_habit(habit)

        return habit

    def get_habits(self):
        """
        Return all currently stored habits.

        Returns:
            A list of Habit objects loaded from the database.
        """
        return self.database.load_habits()

    def complete_habit(
        self,
        habit_id,
        completed_at=None,
    ):
        """
        Record a completion event for a habit.

        If no completion timestamp is provided, the current date
        and time are used automatically.

        Args:
            habit_id: Database identifier of the completed habit.
            completed_at: Optional datetime representing when the
                habit was completed.

        Returns:
            The database identifier of the stored completion record.
        """
        completed_at = completed_at or datetime.now()

        return self.database.save_completion(
            habit_id,
            completed_at,
        )

    def delete_habit(self, habit_id):
        """
        Delete a habit and its related completion records.

        Args:
            habit_id: Database identifier of the habit to delete.
        """
        self.database.delete_habit(habit_id)

    def get_completions(self, habit_id=None):
        """
        Return stored completion records.

        Args:
            habit_id: Optional habit identifier. If provided,
                only completion records for that habit are returned.

        Returns:
            A list of dictionaries containing completion data.
        """
        return self.database.load_completions(
            habit_id
        )
