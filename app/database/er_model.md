# Modelo Entidad-Relacion

```mermaid
erDiagram
    USERS ||--o{ PROJECTS : lidera
    USERS ||--o{ TASK_ASSIGNEES : asignado
    PROJECTS ||--o{ TASKS : contiene
    TASKS ||--o{ TASK_ASSIGNEES : tiene
    TASKS ||--o{ SUBTASKS : contiene
    TASKS ||--o{ TASK_HISTORY : audita
    CONFIG_STATUS ||--o{ TASKS : configura

    USERS {
        varchar user_id PK
        varchar name
        varchar job_title
        varchar team
        number weekly_availability_hours
    }
    PROJECTS {
        varchar project_id PK
        varchar name
        varchar description
        date start_date
        date expected_end_date
        varchar status
        varchar leader_user_id FK
    }
    TASKS {
        varchar task_id PK
        varchar name
        varchar description
        varchar project_id FK
        timestamp created_at
        date due_date
        varchar status
        number urgency
        number importance
        number estimated_effort_hours
        varchar priority
        timestamp updated_at
        boolean is_deleted
    }
    TASK_ASSIGNEES {
        varchar task_id FK
        varchar user_id FK
    }
    SUBTASKS {
        varchar subtask_id PK
        varchar task_id FK
        varchar name
        varchar status
    }
    TASK_HISTORY {
        varchar event_id PK
        timestamp timestamp
        varchar user
        varchar event_type
        varchar entity
        varchar entity_id
        variant old_value
        variant new_value
    }
    CONFIG_STATUS {
        varchar status PK
        number position
    }
```
