from __future__ import annotations

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field


ProjectStatus = Literal["Activo", "En pausa", "Finalizado"]
TaskStatus = Literal["Backlog", "Pendiente", "En Progreso", "En Revision", "Bloqueado", "Completado"]
Priority = Literal["Critica", "Alta", "Media", "Baja"]


class User(BaseModel):
    user_id: str
    name: str
    job_title: str
    team: str
    weekly_availability_hours: float = Field(gt=0)


class Project(BaseModel):
    project_id: str
    name: str
    description: str
    start_date: date
    expected_end_date: date
    status: ProjectStatus
    leader_user_id: str


class Task(BaseModel):
    task_id: str
    name: str
    description: str
    project_id: str
    created_at: datetime
    due_date: date
    status: str
    urgency: int = Field(ge=1, le=5)
    importance: int = Field(ge=1, le=5)
    estimated_effort_hours: float = Field(ge=0)
    priority: Priority
    updated_at: datetime
    is_deleted: bool = False


class Subtask(BaseModel):
    subtask_id: str
    task_id: str
    name: str
    status: str


class HistoryEvent(BaseModel):
    event_id: str
    timestamp: datetime
    user: str
    event_type: str
    entity: str
    entity_id: str
    old_value: str
    new_value: str
