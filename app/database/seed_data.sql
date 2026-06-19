insert into config_status (status, position) values
    ('Backlog', 1),
    ('Pendiente', 2),
    ('En Progreso', 3),
    ('En Revision', 4),
    ('Bloqueado', 5),
    ('Completado', 6);

insert into users (user_id, name, job_title, team, weekly_availability_hours) values
    ('U001', 'Ana Torres', 'Product Owner', 'Producto', 36),
    ('U002', 'Luis Rojas', 'Backend Developer', 'Ingenieria', 40),
    ('U003', 'Marta Gomez', 'Data Analyst', 'Datos', 32);

insert into projects (project_id, name, description, start_date, expected_end_date, status, leader_user_id) values
    ('P001', 'Portal Interno', 'Centralizar flujos operativos', '2026-06-01', '2026-08-15', 'Activo', 'U001'),
    ('P002', 'Modelo de Indicadores', 'Metricas ejecutivas automatizadas', '2026-05-20', '2026-07-30', 'Activo', 'U003');
