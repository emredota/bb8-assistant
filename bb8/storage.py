"""SQLite storage for tasks and file hashes."""
import sqlite3


class Store:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                priority INTEGER NOT NULL DEFAULT 2,
                done INTEGER NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS hashes (
                path TEXT PRIMARY KEY,
                sha256 TEXT NOT NULL
            );
        """)

    def add_task(self, title, priority=2):
        # "?" placeholders keep user text from being run as SQL
        with self.db:
            cursor = self.db.execute(
                "INSERT INTO tasks (title, priority) VALUES (?, ?)", (title, priority))
        return cursor.lastrowid

    def open_tasks(self):
        return self.db.execute(
            "SELECT id, title, priority FROM tasks WHERE done = 0 "
            "ORDER BY priority, id").fetchall()

    def finish_task(self, task_id):
        with self.db:
            cursor = self.db.execute(
                "UPDATE tasks SET done = 1 WHERE id = ? AND done = 0", (task_id,))
        return cursor.rowcount == 1

    def save_hash(self, path, digest):
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO hashes VALUES (?, ?)", (path, digest))

    def get_hash(self, path):
        row = self.db.execute("SELECT sha256 FROM hashes WHERE path = ?", (path,)).fetchone()
        return row[0] if row else None

    def close(self):
        self.db.close()
