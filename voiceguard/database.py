"""SQLite audit-log persistence."""

import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Iterable


class AuditDatabase:
    def __init__(self, database_path: str = "voiceguard.db") -> None:
        self.database_path = str(Path(database_path))
        self.initialize()

    def initialize(self) -> None:
        with closing(sqlite3.connect(self.database_path)) as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS audit_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    transcript TEXT NOT NULL,
                    safe INTEGER NOT NULL,
                    violations TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            connection.commit()

    def record(self, transcript: str, safe: bool, violations: Iterable[dict]) -> int:
        import json

        with closing(sqlite3.connect(self.database_path)) as connection:
            cursor = connection.execute(
                "INSERT INTO audit_records (transcript, safe, violations) VALUES (?, ?, ?)",
                (transcript, int(safe), json.dumps(list(violations))),
            )
            connection.commit()
            return int(cursor.lastrowid)

    def summary(self) -> dict:
        import json

        with closing(sqlite3.connect(self.database_path)) as connection:
            connection.row_factory = sqlite3.Row
            total = connection.execute("SELECT COUNT(*) FROM audit_records").fetchone()[0]
            safe = connection.execute("SELECT COUNT(*) FROM audit_records WHERE safe = 1").fetchone()[0]
            rows = connection.execute("SELECT violations FROM audit_records").fetchall()

        severities: dict[str, int] = {"critical": 0, "high": 0, "medium": 0, "low": 0}
        rules: dict[str, int] = {}
        for row in rows:
            for violation in json.loads(row["violations"]):
                severities[violation["severity"]] = severities.get(violation["severity"], 0) + 1
                rule = violation["rule"]
                rules[rule] = rules.get(rule, 0) + 1

        return {
            "total_calls": total,
            "safe_calls": safe,
            "violating_calls": total - safe,
            "severities": severities,
            "rules": rules,
        }
