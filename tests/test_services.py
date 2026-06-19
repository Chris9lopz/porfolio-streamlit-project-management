from __future__ import annotations

import pytest

from app.repositories.csv_repository import CsvRepository
from app.services.task_service import TaskService


def test_task_service_blocks_parent_completion_with_open_subtasks(tmp_path) -> None:
    repository = CsvRepository(tmp_path)
    service = TaskService(repository)

    with pytest.raises(ValueError, match="subtareas"):
        service.update_task_status("T001", "Completado", "tester")
