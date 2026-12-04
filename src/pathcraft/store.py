"""SQLite persistence for the single local learner."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from pathcraft.models import GapItem, LearningPath, Profile


class Store:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS profile (
                    id TEXT PRIMARY KEY,
                    payload TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS gaps (
                    profile_id TEXT PRIMARY KEY,
                    payload TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS learning_path (
                    profile_id TEXT PRIMARY KEY,
                    payload TEXT NOT NULL
                );
                """
            )

    def save_profile(self, profile: Profile) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO profile (id, payload) VALUES (?, ?)",
                (profile.id, profile.model_dump_json()),
            )

    def load_profile(self, profile_id: str = "default") -> Profile | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT payload FROM profile WHERE id = ?", (profile_id,)
            ).fetchone()
        if row is None:
            return None
        return Profile.model_validate_json(row["payload"])

    def save_gaps(self, gaps: list[GapItem], profile_id: str = "default") -> None:
        payload = json.dumps([g.model_dump(mode="json") for g in gaps])
        with self._connect() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO gaps (profile_id, payload) VALUES (?, ?)",
                (profile_id, payload),
            )

    def load_gaps(self, profile_id: str = "default") -> list[GapItem] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT payload FROM gaps WHERE profile_id = ?", (profile_id,)
            ).fetchone()
        if row is None:
            return None
        return [GapItem.model_validate(item) for item in json.loads(row["payload"])]

    def save_path(self, path: LearningPath, profile_id: str = "default") -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO learning_path (profile_id, payload) VALUES (?, ?)",
                (profile_id, path.model_dump_json()),
            )

    def load_path(self, profile_id: str = "default") -> LearningPath | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT payload FROM learning_path WHERE profile_id = ?",
                (profile_id,),
            ).fetchone()
        if row is None:
            return None
        return LearningPath.model_validate_json(row["payload"])
