from __future__ import annotations

import pandas as pd

from app.business_rules.capacity import capacity_percentage, capacity_status
from app.business_rules.priority import classify_priority, eisenhower_quadrant, priority_score
from app.business_rules.subtasks import can_complete_parent_task


def test_priority_classification() -> None:
    assert priority_score(4, 5) == 20
    assert classify_priority(4, 5) == "Critica"
    assert classify_priority(3, 4) == "Alta"
    assert classify_priority(2, 3) == "Media"
    assert classify_priority(1, 2) == "Baja"


def test_eisenhower_quadrants() -> None:
    assert eisenhower_quadrant(4, 4) == "Hacer Ahora"
    assert eisenhower_quadrant(2, 4) == "Planificar"
    assert eisenhower_quadrant(4, 2) == "Delegar"
    assert eisenhower_quadrant(1, 1) == "Eliminar"


def test_capacity_status() -> None:
    assert capacity_percentage(20, 40) == 50
    assert capacity_status(79.9) == "Verde"
    assert capacity_status(80) == "Amarillo"
    assert capacity_status(101) == "Rojo"


def test_parent_task_completion_requires_all_subtasks_done() -> None:
    incomplete = pd.DataFrame(
        [
            {"subtask_id": "ST001", "task_id": "T001", "status": "Completado"},
            {"subtask_id": "ST002", "task_id": "T001", "status": "En Progreso"},
        ]
    )
    complete = incomplete.assign(status="Completado")

    assert can_complete_parent_task(incomplete) is False
    assert can_complete_parent_task(complete) is True
