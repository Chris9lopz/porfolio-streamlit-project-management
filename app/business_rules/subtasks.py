from __future__ import annotations

import pandas as pd


def can_complete_parent_task(subtasks: pd.DataFrame) -> bool:
    if subtasks.empty:
        return True
    return bool((subtasks["status"] == "Completado").all())
