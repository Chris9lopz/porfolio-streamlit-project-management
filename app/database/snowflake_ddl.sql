create table if not exists users (
    user_id varchar primary key,
    name varchar not null,
    job_title varchar not null,
    team varchar not null,
    weekly_availability_hours number(10, 2) not null
);

create table if not exists projects (
    project_id varchar primary key,
    name varchar not null,
    description varchar,
    start_date date not null,
    expected_end_date date not null,
    status varchar not null,
    leader_user_id varchar references users(user_id)
);

create table if not exists tasks (
    task_id varchar primary key,
    name varchar not null,
    description varchar,
    project_id varchar references projects(project_id),
    created_at timestamp_ntz not null,
    due_date date not null,
    status varchar not null,
    urgency number(1, 0) not null,
    importance number(1, 0) not null,
    estimated_effort_hours number(10, 2) not null,
    priority varchar not null,
    updated_at timestamp_ntz not null,
    is_deleted boolean default false
);

create table if not exists task_assignees (
    task_id varchar references tasks(task_id),
    user_id varchar references users(user_id),
    primary key (task_id, user_id)
);

create table if not exists subtasks (
    subtask_id varchar primary key,
    task_id varchar references tasks(task_id),
    name varchar not null,
    status varchar not null
);

create table if not exists task_history (
    event_id varchar primary key,
    timestamp timestamp_ntz not null,
    "user" varchar not null,
    event_type varchar not null,
    entity varchar not null,
    entity_id varchar not null,
    old_value variant,
    new_value variant
);

create table if not exists config_status (
    status varchar primary key,
    position number not null
);
