import sqlite3
from datetime import datetime
from pathlib import Path

from habit import Habit


class DatabaseManager:
    """
    Manage persistent application data using SQLite.

    This class encapsulates all database-specific operations.
    The rest of the application does not need to interact with
    SQL directly.

    The database contains two main tables:

    - habits: stores habit definitions.
    - completions: stores individual completion events.

    Each completion belongs to one habit through a foreign-key
    relationship.
    """

    def __init__(
        self,
        database_path="data/habit_tracker.db",
    ):
        """
        Initialize the database manager.

        The parent directory is created automatically if it does
        not exist. The required database tables are then created
        when necessary.

        Args:
            database_path: Path to the SQLite database file.
        """
        self.database_path = database_path

        Path(database_path).parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.create_tables()

    def connect(self):
        """
        Open a connection to the SQLite database.

        Foreign-key enforcement is enabled for every connection
        so that completion records cannot reference habits that
        do not exist.

        Returns:
            An active sqlite3.Connection object.
        """
        connection = sqlite3.connect(
            self.database_path
        )

        connection.execute(
            "PRAGMA foreign_keys = ON"
        )

        return connection

    def create_tables(self):
        """
        Create the required database tables if necessary.

        The habits table stores the habit definition and creation
        timestamp.

        The completions table stores individual completion events
        and links each event to its related habit through habit_id.
        """
        with self.connect() as connection:
            cursor = connection.cursor()

            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS habits (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    periodicity TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )

            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS completions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    habit_id INTEGER NOT NULL,
                    completed_at TEXT NOT NULL,
                    FOREIGN KEY (habit_id)
                    REFERENCES habits(id)
                )
                """
            )

            connection.commit()

    def save_habit(self, habit):
        """
        Save a Habit object to the database.

        The creation datetime is stored using ISO format so that
        it can later be converted back into a datetime object.

        Args:
            habit: Habit object to persist.

        Returns:
            The database ID assigned to the saved habit.
        """
        with self.connect() as connection:
            cursor = connection.cursor()

            cursor.execute(
                """
                INSERT INTO habits (
                    name,
                    periodicity,
                    created_at
                )
                VALUES (?, ?, ?)
                """,
                (
                    habit.name,
                    habit.periodicity,
                    habit.created_at.isoformat(),
                ),
            )

            connection.commit()

            habit.id = cursor.lastrowid

            return habit.id

    def load_habits(self):
        """
        Load all stored habits.

        Database rows are converted back into Habit objects.
        Stored ISO timestamps are reconstructed as datetime
        objects.

        Returns:
            A list of Habit objects ordered by database ID.
        """
        with self.connect() as connection:
            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT
                    id,
                    name,
                    periodicity,
                    created_at
                FROM habits
                ORDER BY id
                """
            )

            rows = cursor.fetchall()

        habits = []

        for row in rows:
            habit = Habit(
                habit_id=row[0],
                name=row[1],
                periodicity=row[2],
                created_at=datetime.fromisoformat(
                    row[3]
                ),
            )

            habits.append(habit)

        return habits

    def delete_habit(self, habit_id):
        """
        Delete a habit and all related completion records.

        Completion records are removed first so that no orphaned
        tracking data remains in the database.

        Args:
            habit_id: Database identifier of the habit to delete.
        """
        with self.connect() as connection:
            cursor = connection.cursor()

            cursor.execute(
                """
                DELETE FROM completions
                WHERE habit_id = ?
                """,
                (habit_id,),
            )

            cursor.execute(
                """
                DELETE FROM habits
                WHERE id = ?
                """,
                (habit_id,),
            )

            connection.commit()

    def save_completion(
        self,
        habit_id,
        completed_at=None,
    ):
        """
        Save a completion event for a habit.

        If no completion timestamp is provided, the current date
        and time are used automatically.

        Foreign-key validation ensures that the provided habit ID
        refers to an existing habit.

        Args:
            habit_id: Database identifier of the completed habit.
            completed_at: Optional datetime representing when the
                habit was completed.

        Returns:
            The database ID assigned to the completion record.

        Raises:
            sqlite3.IntegrityError: If habit_id does not reference
                an existing habit.
        """
        completed_at = (
            completed_at
            or datetime.now()
        )

        with self.connect() as connection:
            cursor = connection.cursor()

            cursor.execute(
                """
                INSERT INTO completions (
                    habit_id,
                    completed_at
                )
                VALUES (?, ?)
                """,
                (
                    habit_id,
                    completed_at.isoformat(),
                ),
            )

            connection.commit()

            return cursor.lastrowid

    def load_completions(
        self,
        habit_id=None,
    ):
        """
        Load completion records from the database.

        When habit_id is provided, only records belonging to that
        habit are returned. Without a habit ID, all completion
        records are loaded.

        Args:
            habit_id: Optional database identifier used to filter
                completion records.

        Returns:
            A list of dictionaries. Each dictionary contains the
            completion ID, related habit ID and completion datetime.
        """
        with self.connect() as connection:
            cursor = connection.cursor()

            if habit_id is None:
                cursor.execute(
                    """
                    SELECT
                        id,
                        habit_id,
                        completed_at
                    FROM completions
                    ORDER BY completed_at
                    """
                )
            else:
                cursor.execute(
                    """
                    SELECT
                        id,
                        habit_id,
                        completed_at
                    FROM completions
                    WHERE habit_id = ?
                    ORDER BY completed_at
                    """,
                    (habit_id,),
                )

            rows = cursor.fetchall()

        return [
            {
                "id": row[0],
                "habit_id": row[1],
                "completed_at":
                    datetime.fromisoformat(
                        row[2]
                    ),
            }
            for row in rows
        ]
