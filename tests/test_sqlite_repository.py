from __future__ import annotations

from datetime import date

import pytest

from app.repositories.sqlite_repository import SqliteRepository
from app.services.task_service import TaskService


def _repo(tmp_path) -> SqliteRepository:
    # Sin seed_dir con CSV: arranca solo con config_status por defecto.
    return SqliteRepository(tmp_path / "app.db", seed_dir=tmp_path)


def test_sqlite_seeds_default_statuses(tmp_path) -> None:
    repo = _repo(tmp_path)
    assert repo.list_statuses()["status"].tolist() == [
        "Backlog",
        "Pendiente",
        "En Progreso",
        "En Revision",
        "Bloqueado",
        "Completado",
    ]


def test_sqlite_create_task_persists_with_assignees_and_audit(tmp_path) -> None:
    repo = _repo(tmp_path)
    repo.save_project(
        {
            "project_id": "P001",
            "name": "Demo",
            "description": "",
            "start_date": "2026-06-01",
            "expected_end_date": "2026-08-01",
            "status": "Activo",
            "leader_user_id": "U001",
        }
    )
    service = TaskService(repo)

    task_id = service.create_task(
        name="Tarea critica",
        description="desc",
        project_id="P001",
        due_date=date(2026, 7, 1),
        status="Backlog",
        urgency=5,
        importance=5,
        estimated_effort_hours=10,
        assignee_ids=["U001", "U002"],
        actor="tester",
    )

    tasks = service.list_tasks()
    row = tasks[tasks["task_id"] == task_id].iloc[0]
    assert row["priority"] == "Critica"
    assert row["quadrant"] == "Hacer Ahora"
    assert len(repo.list_history()) == 1


def test_sqlite_blocks_parent_completion_with_open_subtasks(tmp_path) -> None:
    repo = _repo(tmp_path)
    service = TaskService(repo)
    repo.save_task(
        {
            "task_id": "T100",
            "name": "Padre",
            "description": "",
            "project_id": "P001",
            "created_at": "2026-06-01T00:00:00",
            "due_date": "2026-07-01",
            "status": "En Progreso",
            "urgency": 3,
            "importance": 3,
            "estimated_effort_hours": 5,
            "priority": "Media",
            "updated_at": "2026-06-01T00:00:00",
            "is_deleted": False,
        }
    )
    service.create_subtask("T100", "pendiente", "En Progreso", "tester")

    with pytest.raises(ValueError, match="subtareas"):
        service.update_task_status("T100", "Completado", "tester")
