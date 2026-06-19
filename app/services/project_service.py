from __future__ import annotations

from datetime import date
from uuid import uuid4

import pandas as pd

from app.repositories.base import ActivityRepository


class ProjectService:
    def __init__(self, repository: ActivityRepository) -> None:
        self.repository = repository

    def list_projects(self) -> pd.DataFrame:
        projects = self.repository.list_projects()
        users = self.repository.list_users()[["user_id", "name"]].rename(columns={"name": "leader_name"})
        return projects.merge(users, left_on="leader_user_id", right_on="user_id", how="left")

    def create_project(
        self,
        name: str,
        description: str,
        start_date: date,
        expected_end_date: date,
        status: str,
        leader_user_id: str,
    ) -> str:
        project_id = f"P{uuid4().hex[:8].upper()}"
        self.repository.save_project(
            {
                "project_id": project_id,
                "name": name,
                "description": description,
                "start_date": start_date.isoformat(),
                "expected_end_date": expected_end_date.isoformat(),
                "status": status,
                "leader_user_id": leader_user_id,
            }
        )
        return project_id
