from __future__ import annotations

from pathlib import Path

import pandas as pd

from app.repositories.base import ActivityRepository


class CsvRepository(ActivityRepository):
    COLUMNS = {
        "users": ["user_id", "name", "job_title", "team", "weekly_availability_hours"],
        "projects": ["project_id", "name", "description", "start_date", "expected_end_date", "status", "leader_user_id"],
        "tasks": ["task_id", "name", "description", "project_id", "created_at", "due_date", "status", "urgency", "importance", "estimated_effort_hours", "priority", "updated_at", "is_deleted"],
        "task_assignees": ["task_id", "user_id"],
        "subtasks": ["subtask_id", "task_id", "name", "status"],
        "task_history": ["event_id", "timestamp", "user", "event_type", "entity", "entity_id", "old_value", "new_value"],
        "config_status": ["status", "position"],
    }

    def __init__(self, data_dir: Path) -> None:
        self.data_dir = data_dir
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self._ensure_files()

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

    def save_task(self, task: dict) -> None:
        self._upsert("tasks", task, "task_id")

    def save_project(self, project: dict) -> None:
        self._upsert("projects", project, "project_id")

    def save_subtask(self, subtask: dict) -> None:
        self._upsert("subtasks", subtask, "subtask_id")

    def replace_task_assignees(self, task_id: str, user_ids: list[str]) -> None:
        assignees = self.list_task_assignees()
        assignees = assignees[assignees["task_id"] != task_id]
        rows = pd.DataFrame([{"task_id": task_id, "user_id": user_id} for user_id in user_ids])
        self._write("task_assignees", pd.concat([assignees, rows], ignore_index=True))

    def append_history(self, event: dict) -> None:
        history = self.list_history()
        self._write("task_history", pd.concat([history, pd.DataFrame([event])], ignore_index=True))

    def _path(self, name: str) -> Path:
        return self.data_dir / f"{name}.csv"

    def _read(self, name: str) -> pd.DataFrame:
        try:
            return pd.read_csv(self._path(name), keep_default_na=False)
        except pd.errors.EmptyDataError:
            return pd.DataFrame(columns=self.COLUMNS[name])

    def _write(self, name: str, frame: pd.DataFrame) -> None:
        frame.to_csv(self._path(name), index=False)

    def _upsert(self, name: str, row: dict, key: str) -> None:
        frame = self._read(name)
        row_frame = pd.DataFrame([row])
        if frame.empty or key not in frame.columns or row[key] not in frame[key].astype(str).tolist():
            updated = pd.concat([frame, row_frame], ignore_index=True)
        else:
            frame = frame[frame[key].astype(str) != str(row[key])]
            updated = pd.concat([frame, row_frame], ignore_index=True)
        self._write(name, updated)

    def _ensure_files(self) -> None:
        seeds = {
            "users": [
                {"user_id": "U001", "name": "Ana Torres", "job_title": "Product Owner", "team": "Producto", "weekly_availability_hours": 36},
                {"user_id": "U002", "name": "Luis Rojas", "job_title": "Backend Developer", "team": "Ingenieria", "weekly_availability_hours": 40},
                {"user_id": "U003", "name": "Marta Gomez", "job_title": "Data Analyst", "team": "Datos", "weekly_availability_hours": 32},
            ],
            "projects": [
                {"project_id": "P001", "name": "Portal Interno", "description": "Centralizar flujos operativos", "start_date": "2026-06-01", "expected_end_date": "2026-08-15", "status": "Activo", "leader_user_id": "U001"},
                {"project_id": "P002", "name": "Modelo de Indicadores", "description": "Metricas ejecutivas automatizadas", "start_date": "2026-05-20", "expected_end_date": "2026-07-30", "status": "Activo", "leader_user_id": "U003"},
            ],
            "tasks": [
                {"task_id": "T001", "name": "Definir modelo ER", "description": "Alinear entidades principales", "project_id": "P001", "created_at": "2026-06-03T09:00:00", "due_date": "2026-06-12", "status": "En Progreso", "urgency": 4, "importance": 5, "estimated_effort_hours": 12, "priority": "Critica", "updated_at": "2026-06-10T09:00:00", "is_deleted": False},
                {"task_id": "T002", "name": "Construir dashboard ejecutivo", "description": "KPIs y visualizaciones Plotly", "project_id": "P002", "created_at": "2026-06-04T10:00:00", "due_date": "2026-06-18", "status": "Pendiente", "urgency": 3, "importance": 4, "estimated_effort_hours": 20, "priority": "Alta", "updated_at": "2026-06-10T09:00:00", "is_deleted": False},
                {"task_id": "T003", "name": "Revisar capacidad semanal", "description": "Detectar sobreasignacion", "project_id": "P001", "created_at": "2026-06-05T11:00:00", "due_date": "2026-06-20", "status": "Backlog", "urgency": 2, "importance": 4, "estimated_effort_hours": 8, "priority": "Media", "updated_at": "2026-06-10T09:00:00", "is_deleted": False},
            ],
            "task_assignees": [
                {"task_id": "T001", "user_id": "U001"},
                {"task_id": "T001", "user_id": "U002"},
                {"task_id": "T002", "user_id": "U003"},
                {"task_id": "T003", "user_id": "U002"},
            ],
            "subtasks": [
                {"subtask_id": "ST001", "task_id": "T001", "name": "Listar tablas base", "status": "Completado"},
                {"subtask_id": "ST002", "task_id": "T001", "name": "Validar relaciones", "status": "En Progreso"},
            ],
            "task_history": [],
            "config_status": [
                {"status": "Backlog", "position": 1},
                {"status": "Pendiente", "position": 2},
                {"status": "En Progreso", "position": 3},
                {"status": "En Revision", "position": 4},
                {"status": "Bloqueado", "position": 5},
                {"status": "Completado", "position": 6},
            ],
        }
        for name, rows in seeds.items():
            path = self._path(name)
            if not path.exists():
                pd.DataFrame(rows, columns=self.COLUMNS[name]).to_csv(path, index=False)
