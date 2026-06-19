from __future__ import annotations

from dataclasses import dataclass
from datetime import date

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from app.business_rules.capacity import capacity_percentage, capacity_status
from app.business_rules.priority import eisenhower_quadrant
from app.repositories.base import ActivityRepository


@dataclass(frozen=True)
class DashboardMetrics:
    total_tasks: int
    open_tasks: int
    closed_tasks: int
    overdue_tasks: int
    overallocated_people: int
    average_lead_time_days: float
    average_cycle_time_days: float


class MetricsService:
    def __init__(self, repository: ActivityRepository) -> None:
        self.repository = repository

    def get_dashboard_metrics(self) -> DashboardMetrics:
        tasks = self._active_tasks()
        if tasks.empty:
            return DashboardMetrics(0, 0, 0, 0, 0, 0, 0)
        tasks["due_date"] = pd.to_datetime(tasks["due_date"]).dt.date
        closed = tasks[tasks["status"] == "Completado"]
        overdue = tasks[(tasks["due_date"] < date.today()) & (tasks["status"] != "Completado")]
        capacity = self.capacity_by_person()
        return DashboardMetrics(
            total_tasks=len(tasks),
            open_tasks=len(tasks[tasks["status"] != "Completado"]),
            closed_tasks=len(closed),
            overdue_tasks=len(overdue),
            overallocated_people=len(capacity[capacity["capacity_status"] == "Rojo"]),
            average_lead_time_days=self._average_days(tasks, "created_at", "updated_at"),
            average_cycle_time_days=self._average_days(closed, "created_at", "updated_at"),
        )

    def capacity_by_person(self) -> pd.DataFrame:
        users = self.repository.list_users()
        tasks = self._active_tasks()
        assignees = self.repository.list_task_assignees()
        if users.empty:
            return pd.DataFrame()
        if tasks.empty or assignees.empty:
            users["assigned_effort_hours"] = 0.0
        else:
            open_tasks = tasks[tasks["status"] != "Completado"][["task_id", "estimated_effort_hours"]]
            assigned = assignees.merge(open_tasks, on="task_id", how="inner")
            effort = assigned.groupby("user_id")["estimated_effort_hours"].sum().reset_index()
            users = users.merge(effort, on="user_id", how="left")
            users["assigned_effort_hours"] = users["estimated_effort_hours"].fillna(0.0)
            users = users.drop(columns=["estimated_effort_hours"])
        users["capacity_used_pct"] = users.apply(
            lambda row: capacity_percentage(float(row["assigned_effort_hours"]), float(row["weekly_availability_hours"])),
            axis=1,
        )
        users["capacity_status"] = users["capacity_used_pct"].apply(capacity_status)
        return users

    def tasks_by_status_chart(self) -> go.Figure:
        tasks = self._active_tasks()
        if tasks.empty:
            return go.Figure()
        counts = tasks.groupby("status").size().reset_index(name="tasks")
        return px.bar(counts, x="status", y="tasks", color="status", title="Tareas por estado")

    def tasks_by_priority_chart(self) -> go.Figure:
        tasks = self._active_tasks()
        if tasks.empty:
            return go.Figure()
        counts = tasks.groupby("priority").size().reset_index(name="tasks")
        return px.pie(counts, names="priority", values="tasks", title="Tareas por prioridad")

    def tasks_by_project_chart(self) -> go.Figure:
        tasks = self._tasks_with_projects()
        if tasks.empty:
            return go.Figure()
        counts = tasks.groupby("project_name").size().reset_index(name="tasks")
        return px.bar(counts, x="project_name", y="tasks", title="Tareas por proyecto")

    def weekly_trend_chart(self) -> go.Figure:
        tasks = self._active_tasks()
        if tasks.empty:
            return go.Figure()
        tasks["created_at"] = pd.to_datetime(tasks["created_at"])
        trend = tasks.groupby(tasks["created_at"].dt.to_period("W").astype(str)).size().reset_index(name="tasks")
        trend = trend.rename(columns={"created_at": "week"})
        return px.line(trend, x="week", y="tasks", markers=True, title="Tendencia semanal")

    def monthly_trend_chart(self) -> go.Figure:
        tasks = self._active_tasks()
        if tasks.empty:
            return go.Figure()
        tasks["created_at"] = pd.to_datetime(tasks["created_at"])
        trend = tasks.groupby(tasks["created_at"].dt.to_period("M").astype(str)).size().reset_index(name="tasks")
        trend = trend.rename(columns={"created_at": "month"})
        return px.line(trend, x="month", y="tasks", markers=True, title="Tendencia mensual")

    def eisenhower_chart(self) -> go.Figure:
        tasks = self._tasks_with_projects()
        if tasks.empty:
            return go.Figure()
        tasks["quadrant"] = tasks.apply(lambda row: eisenhower_quadrant(int(row["urgency"]), int(row["importance"])), axis=1)
        figure = px.scatter(
            tasks,
            x="urgency",
            y="importance",
            color="quadrant",
            size="estimated_effort_hours",
            hover_data=["name", "project_name", "priority", "status"],
            title="Eisenhower Matrix",
            range_x=[0.5, 5.5],
            range_y=[0.5, 5.5],
        )
        figure.add_vline(x=3, line_dash="dash", line_color="gray")
        figure.add_hline(y=3, line_dash="dash", line_color="gray")
        return figure

    def export_metrics(self) -> pd.DataFrame:
        metrics = self.get_dashboard_metrics()
        return pd.DataFrame([metrics.__dict__])

    def _active_tasks(self) -> pd.DataFrame:
        tasks = self.repository.list_tasks()
        if tasks.empty:
            return tasks
        tasks["is_deleted"] = tasks["is_deleted"].astype(str).str.lower().isin(["true", "1"])
        return tasks[~tasks["is_deleted"]].copy()

    def _tasks_with_projects(self) -> pd.DataFrame:
        tasks = self._active_tasks()
        projects = self.repository.list_projects()[["project_id", "name"]].rename(columns={"name": "project_name"})
        return tasks.merge(projects, on="project_id", how="left")

    def _average_days(self, tasks: pd.DataFrame, start_column: str, end_column: str) -> float:
        if tasks.empty:
            return 0.0
        start = pd.to_datetime(tasks[start_column])
        end = pd.to_datetime(tasks[end_column])
        return round((end - start).dt.total_seconds().mean() / 86400, 2)
