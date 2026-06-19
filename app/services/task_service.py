from __future__ import annotations

from datetime import date, datetime
from uuid import uuid4

import pandas as pd

from app.business_rules.priority import classify_priority, eisenhower_quadrant
from app.business_rules.subtasks import can_complete_parent_task
from app.config.settings import settings
from app.repositories.base import ActivityRepository


class TaskService:
    def __init__(self, repository: ActivityRepository) -> None:
        self.repository = repository

    def list_tasks(self, include_deleted: bool = False) -> pd.DataFrame:
        tasks = self.repository.list_tasks()
        if tasks.empty:
            return tasks
        tasks["is_deleted"] = tasks["is_deleted"].astype(str).str.lower().isin(["true", "1"])
        if not include_deleted:
            tasks = tasks[~tasks["is_deleted"]]
        projects = self.repository.list_projects()[["project_id", "name"]].rename(columns={"name": "project_name"})
        tasks = tasks.merge(projects, on="project_id", how="left")
        tasks["priority"] = tasks.apply(lambda row: classify_priority(int(row["urgency"]), int(row["importance"])), axis=1)
        tasks["quadrant"] = tasks.apply(lambda row: eisenhower_quadrant(int(row["urgency"]), int(row["importance"])), axis=1)
        return self._with_assignees(tasks)

    def list_statuses(self) -> list[str]:
        statuses = self.repository.list_statuses()
        if statuses.empty:
            return ["Backlog", "Pendiente", "En Progreso", "En Revision", "Bloqueado", "Completado"]
        return statuses.sort_values("position")["status"].tolist()

    def list_subtasks(self, task_id: str | None = None) -> pd.DataFrame:
        subtasks = self.repository.list_subtasks()
        if task_id:
            subtasks = subtasks[subtasks["task_id"] == task_id]
        return subtasks

    def create_task(
        self,
        name: str,
        description: str,
        project_id: str,
        due_date: date,
        status: str,
        urgency: int,
        importance: int,
        estimated_effort_hours: float,
        assignee_ids: list[str],
        actor: str | None = None,
    ) -> str:
        task_id = f"T{uuid4().hex[:8].upper()}"
        now = datetime.utcnow().isoformat(timespec="seconds")
        task = {
            "task_id": task_id,
            "name": name,
            "description": description,
            "project_id": project_id,
            "created_at": now,
            "due_date": due_date.isoformat(),
            "status": status,
            "urgency": urgency,
            "importance": importance,
            "estimated_effort_hours": estimated_effort_hours,
            "priority": classify_priority(urgency, importance),
            "updated_at": now,
            "is_deleted": False,
        }
        self.repository.save_task(task)
        self.repository.replace_task_assignees(task_id, assignee_ids)
        self._audit(actor, "Creacion", "TASK", task_id, "", str(task))
        return task_id

    def update_task_status(self, task_id: str, new_status: str, actor: str | None = None) -> None:
        tasks = self.repository.list_tasks()
        task_rows = tasks[tasks["task_id"] == task_id]
        if task_rows.empty:
            raise ValueError("La tarea no existe.")
        task = task_rows.iloc[0].to_dict()
        if new_status == "Completado":
            subtasks = self.list_subtasks(task_id)
            if not can_complete_parent_task(subtasks):
                raise ValueError("No se puede completar la tarea padre hasta completar todas las subtareas.")
        old_status = task["status"]
        task["status"] = new_status
        task["priority"] = classify_priority(int(task["urgency"]), int(task["importance"]))
        task["updated_at"] = datetime.utcnow().isoformat(timespec="seconds")
        self.repository.save_task(task)
        self._audit(actor, "Cambio de estado", "TASK", task_id, str(old_status), new_status)

    def soft_delete_task(self, task_id: str, actor: str | None = None) -> None:
        tasks = self.repository.list_tasks()
        task_rows = tasks[tasks["task_id"] == task_id]
        if task_rows.empty:
            raise ValueError("La tarea no existe.")
        task = task_rows.iloc[0].to_dict()
        task["is_deleted"] = True
        task["updated_at"] = datetime.utcnow().isoformat(timespec="seconds")
        self.repository.save_task(task)
        self._audit(actor, "Eliminacion logica", "TASK", task_id, "False", "True")

    def create_subtask(self, task_id: str, name: str, status: str, actor: str | None = None) -> str:
        subtask_id = f"ST{uuid4().hex[:8].upper()}"
        subtask = {"subtask_id": subtask_id, "task_id": task_id, "name": name, "status": status}
        self.repository.save_subtask(subtask)
        self._audit(actor, "Creacion", "SUBTASK", subtask_id, "", str(subtask))
        return subtask_id

    def update_subtask_status(self, subtask_id: str, status: str, actor: str | None = None) -> None:
        subtasks = self.repository.list_subtasks()
        rows = subtasks[subtasks["subtask_id"] == subtask_id]
        if rows.empty:
            raise ValueError("La subtarea no existe.")
        subtask = rows.iloc[0].to_dict()
        old_status = subtask["status"]
        subtask["status"] = status
        self.repository.save_subtask(subtask)
        self._audit(actor, "Actualizacion", "SUBTASK", subtask_id, str(old_status), status)

    def _with_assignees(self, tasks: pd.DataFrame) -> pd.DataFrame:
        assignees = self.repository.list_task_assignees()
        users = self.repository.list_users()[["user_id", "name"]]
        if assignees.empty:
            tasks["assignees"] = ""
            return tasks
        names = assignees.merge(users, on="user_id", how="left")
        grouped = names.groupby("task_id")["name"].apply(lambda values: ", ".join(values.dropna())).reset_index()
        grouped = grouped.rename(columns={"name": "assignees"})
        return tasks.merge(grouped, on="task_id", how="left").fillna({"assignees": ""})

    def _audit(self, actor: str | None, event_type: str, entity: str, entity_id: str, old: str, new: str) -> None:
        self.repository.append_history(
            {
                "event_id": f"E{uuid4().hex[:10].upper()}",
                "timestamp": datetime.utcnow().isoformat(timespec="seconds"),
                "user": actor or settings.default_user,
                "event_type": event_type,
                "entity": entity,
                "entity_id": entity_id,
                "old_value": old,
                "new_value": new,
            }
        )
