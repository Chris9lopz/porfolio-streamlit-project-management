from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from app.repositories.base import ActivityRepository

logger = logging.getLogger(__name__)


class SqliteRepository(ActivityRepository):
    """Repositorio local basado en SQLite (SQLAlchemy).

    Implementa el mismo contrato que ``CsvRepository`` para permitir cambiar el
    backend de persistencia sin modificar servicios ni reglas de negocio.
    En el primer arranque, si la base esta vacia, se siembra a partir de los
    archivos CSV existentes en ``data/`` (o con datos minimos por defecto).
    """

    COLUMNS = {
        "users": ["user_id", "name", "job_title", "team", "weekly_availability_hours"],
        "projects": ["project_id", "name", "description", "start_date", "expected_end_date", "status", "leader_user_id"],
        "tasks": ["task_id", "name", "description", "project_id", "created_at", "due_date", "status", "urgency", "importance", "estimated_effort_hours", "priority", "updated_at", "is_deleted"],
        "task_assignees": ["task_id", "user_id"],
        "subtasks": ["subtask_id", "task_id", "name", "status"],
        "task_history": ["event_id", "timestamp", "user", "event_type", "entity", "entity_id", "old_value", "new_value"],
        "config_status": ["status", "position"],
    }

    PRIMARY_KEYS = {
        "users": "user_id",
        "projects": "project_id",
        "tasks": "task_id",
        "subtasks": "subtask_id",
        "task_history": "event_id",
    }

    def __init__(self, db_path: Path, seed_dir: Path | None = None) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.seed_dir = Path(seed_dir) if seed_dir else self.db_path.parent
        self.engine: Engine = create_engine(f"sqlite:///{self.db_path}", future=True)
        self._ensure_schema()
        self._seed_if_empty()

    # --- lecturas -----------------------------------------------------------
    def list_users(self) -> pd.DataFrame:
        return self._read("users")

    def list_projects(self) -> pd.DataFrame:
        return self._read("projects")

    def list_tasks(self) -> pd.DataFrame:
        return self._read("tasks")

    def list_task_assignees(self) -> pd.DataFrame:
        return self._read("task_assignees")

    def list_subtasks(self) -> pd.DataFrame:
        return self._read("subtasks")

    def list_history(self) -> pd.DataFrame:
        return self._read("task_history")

    def list_statuses(self) -> pd.DataFrame:
        return self._read("config_status")

    # --- escrituras ---------------------------------------------------------
    def save_task(self, task: dict) -> None:
        self._upsert("tasks", task)

    def save_project(self, project: dict) -> None:
        self._upsert("projects", project)

    def save_subtask(self, subtask: dict) -> None:
        self._upsert("subtasks", subtask)

    def replace_task_assignees(self, task_id: str, user_ids: list[str]) -> None:
        with self.engine.begin() as conn:
            conn.execute(text("DELETE FROM task_assignees WHERE task_id = :tid"), {"tid": task_id})
            for user_id in user_ids:
                conn.execute(
                    text("INSERT INTO task_assignees (task_id, user_id) VALUES (:tid, :uid)"),
                    {"tid": task_id, "uid": user_id},
                )

    def append_history(self, event: dict) -> None:
        self._insert("task_history", event)

    # --- internos -----------------------------------------------------------
    def _read(self, table: str) -> pd.DataFrame:
        try:
            frame = pd.read_sql_table(table, self.engine)
        except ValueError:
            return pd.DataFrame(columns=self.COLUMNS[table])
        return frame[self.COLUMNS[table]] if not frame.empty else pd.DataFrame(columns=self.COLUMNS[table])

    def _insert(self, table: str, row: dict) -> None:
        columns = self.COLUMNS[table]
        cols = ", ".join(columns)
        placeholders = ", ".join(f":{c}" for c in columns)
        params = {c: row.get(c) for c in columns}
        with self.engine.begin() as conn:
            conn.execute(text(f"INSERT INTO {table} ({cols}) VALUES ({placeholders})"), params)

    def _upsert(self, table: str, row: dict) -> None:
        key = self.PRIMARY_KEYS[table]
        columns = self.COLUMNS[table]
        params = {c: row.get(c) for c in columns}
        updates = ", ".join(f"{c} = :{c}" for c in columns if c != key)
        cols = ", ".join(columns)
        placeholders = ", ".join(f":{c}" for c in columns)
        sql = (
            f"INSERT INTO {table} ({cols}) VALUES ({placeholders}) "
            f"ON CONFLICT({key}) DO UPDATE SET {updates}"
        )
        with self.engine.begin() as conn:
            conn.execute(text(sql), params)

    def _ensure_schema(self) -> None:
        ddl = {
            "users": "user_id TEXT PRIMARY KEY, name TEXT, job_title TEXT, team TEXT, weekly_availability_hours REAL",
            "projects": "project_id TEXT PRIMARY KEY, name TEXT, description TEXT, start_date TEXT, expected_end_date TEXT, status TEXT, leader_user_id TEXT",
            "tasks": "task_id TEXT PRIMARY KEY, name TEXT, description TEXT, project_id TEXT, created_at TEXT, due_date TEXT, status TEXT, urgency INTEGER, importance INTEGER, estimated_effort_hours REAL, priority TEXT, updated_at TEXT, is_deleted INTEGER",
            "task_assignees": "task_id TEXT, user_id TEXT, PRIMARY KEY (task_id, user_id)",
            "subtasks": "subtask_id TEXT PRIMARY KEY, task_id TEXT, name TEXT, status TEXT",
            "task_history": "event_id TEXT PRIMARY KEY, timestamp TEXT, user TEXT, event_type TEXT, entity TEXT, entity_id TEXT, old_value TEXT, new_value TEXT",
            "config_status": "status TEXT PRIMARY KEY, position INTEGER",
        }
        with self.engine.begin() as conn:
            for table, schema in ddl.items():
                conn.execute(text(f"CREATE TABLE IF NOT EXISTS {table} ({schema})"))

    def _seed_if_empty(self) -> None:
        for table in self.COLUMNS:
            if not self._read(table).empty:
                continue
            frame = self._load_seed(table)
            if frame.empty:
                continue
            frame[self.COLUMNS[table]].to_sql(table, self.engine, if_exists="append", index=False)
            logger.info("Tabla %s sembrada con %d filas", table, len(frame))

    def _load_seed(self, table: str) -> pd.DataFrame:
        path = self.seed_dir / f"{table}.csv"
        if path.exists():
            try:
                return pd.read_csv(path, keep_default_na=False)
            except pd.errors.EmptyDataError:
                return pd.DataFrame(columns=self.COLUMNS[table])
        if table == "config_status":
            return pd.DataFrame(
                [
                    {"status": "Backlog", "position": 1},
                    {"status": "Pendiente", "position": 2},
                    {"status": "En Progreso", "position": 3},
                    {"status": "En Revision", "position": 4},
                    {"status": "Bloqueado", "position": 5},
                    {"status": "Completado", "position": 6},
                ]
            )
        return pd.DataFrame(columns=self.COLUMNS[table])
