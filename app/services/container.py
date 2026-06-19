from __future__ import annotations

from dataclasses import dataclass

from app.config.settings import settings
from app.repositories.base import ActivityRepository
from app.repositories.csv_repository import CsvRepository
from app.repositories.snowflake_repository import SnowflakeRepository
from app.repositories.sqlite_repository import SqliteRepository
from app.services.metrics_service import MetricsService
from app.services.project_service import ProjectService
from app.services.task_service import TaskService


@dataclass(frozen=True)
class Services:
    repository: ActivityRepository
    tasks: TaskService
    projects: ProjectService
    metrics: MetricsService


def get_repository() -> ActivityRepository:
    if settings.repository == "snowflake":
        return SnowflakeRepository(settings)
    if settings.repository == "sqlite":
        return SqliteRepository(settings.sqlite_path, seed_dir=settings.data_dir)
    return CsvRepository(settings.data_dir)


def get_services() -> Services:
    repository = get_repository()
    return Services(
        repository=repository,
        tasks=TaskService(repository),
        projects=ProjectService(repository),
        metrics=MetricsService(repository),
    )
