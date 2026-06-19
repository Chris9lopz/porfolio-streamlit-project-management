from __future__ import annotations

import pandas as pd

from app.config.settings import Settings
from app.repositories.base import ActivityRepository


class SnowflakeRepository(ActivityRepository):
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._connection = None

    def _connect(self):
        import snowflake.connector

        if self._connection is None:
            self._connection = snowflake.connector.connect(
                account=self.settings.snowflake_account,
                user=self.settings.snowflake_user,
                password=self.settings.snowflake_password,
                warehouse=self.settings.snowflake_warehouse,
                database=self.settings.snowflake_database,
                schema=self.settings.snowflake_schema,
            )
        return self._connection

    def _query(self, sql: str) -> pd.DataFrame:
        frame = pd.read_sql(sql, self._connect())
        frame.columns = [column.lower() for column in frame.columns]
        return frame

    def list_users(self) -> pd.DataFrame:
        return self._query("select * from users")

    def list_projects(self) -> pd.DataFrame:
        return self._query("select * from projects")

    def list_tasks(self) -> pd.DataFrame:
        return self._query("select * from tasks")

    def list_task_assignees(self) -> pd.DataFrame:
        return self._query("select * from task_assignees")

    def list_subtasks(self) -> pd.DataFrame:
        return self._query("select * from subtasks")

    def list_history(self) -> pd.DataFrame:
        return self._query("select * from task_history order by timestamp desc")

    def list_statuses(self) -> pd.DataFrame:
        return self._query("select * from config_status order by position")

    def save_task(self, task: dict) -> None:
        self._merge(
            "tasks",
            task,
            "task_id",
            [
                "task_id",
                "name",
                "description",
                "project_id",
                "created_at",
                "due_date",
                "status",
                "urgency",
                "importance",
                "estimated_effort_hours",
                "priority",
                "updated_at",
                "is_deleted",
            ],
        )

    def save_project(self, project: dict) -> None:
        self._merge(
            "projects",
            project,
            "project_id",
            ["project_id", "name", "description", "start_date", "expected_end_date", "status", "leader_user_id"],
        )

    def save_subtask(self, subtask: dict) -> None:
        self._merge("subtasks", subtask, "subtask_id", ["subtask_id", "task_id", "name", "status"])

    def replace_task_assignees(self, task_id: str, user_ids: list[str]) -> None:
        connection = self._connect()
        cursor = connection.cursor()
        try:
            cursor.execute("begin")
            cursor.execute("delete from task_assignees where task_id = %(task_id)s", {"task_id": task_id})
            for user_id in user_ids:
                cursor.execute(
                    "insert into task_assignees (task_id, user_id) values (%(task_id)s, %(user_id)s)",
                    {"task_id": task_id, "user_id": user_id},
                )
            cursor.execute("commit")
        except Exception:
            cursor.execute("rollback")
            raise
        finally:
            cursor.close()

    def append_history(self, event: dict) -> None:
        columns = ["event_id", "timestamp", "user", "event_type", "entity", "entity_id", "old_value", "new_value"]
        sql_columns = ["event_id", "timestamp", "\"user\"", "event_type", "entity", "entity_id", "old_value", "new_value"]
        placeholders = ", ".join(f"%({column})s" for column in columns)
        sql = f"insert into task_history ({', '.join(sql_columns)}) values ({placeholders})"
        cursor = self._connect().cursor()
        try:
            cursor.execute(sql, event)
        finally:
            cursor.close()

    def _merge(self, table: str, row: dict, key: str, columns: list[str]) -> None:
        source_columns = ", ".join(f"%({column})s as {column}" for column in columns)
        update_columns = [column for column in columns if column != key]
        update_clause = ", ".join(f"target.{column} = source.{column}" for column in update_columns)
        insert_columns = ", ".join(columns)
        insert_values = ", ".join(f"source.{column}" for column in columns)
        sql = f"""
            merge into {table} target
            using (select {source_columns}) source
            on target.{key} = source.{key}
            when matched then update set {update_clause}
            when not matched then insert ({insert_columns}) values ({insert_values})
        """
        cursor = self._connect().cursor()
        try:
            cursor.execute(sql, row)
        finally:
            cursor.close()
