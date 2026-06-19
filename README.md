# Sistema de Gestion de Actividades

Aplicacion interna en Streamlit para gestionar proyectos, tareas, subtareas, priorizacion, capacidad del equipo, auditoria y metricas ejecutivas.

## Ejecucion local

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app/main.py
```

Por defecto usa persistencia CSV en `data/`. El backend se selecciona con la variable `APP_REPOSITORY`:

- `csv` (por defecto): archivos en `data/`.
- `sqlite`: base local SQLite vía SQLAlchemy. Se crea en `data/app.db` (configurable con `APP_SQLITE_PATH`) y se siembra automáticamente desde los CSV de `data/` en el primer arranque.
- `snowflake`: backend remoto; configure las variables `SNOWFLAKE_*`.

Cambiar de backend no requiere modificar servicios ni reglas de negocio (patrón Repository).

```powershell
# Ejecutar con backend SQLite local
$env:APP_REPOSITORY = "sqlite"
streamlit run app/main.py
```

## Estructura

- `app/main.py`: entrada Streamlit.
- `app/pages/`: vistas de Dashboard, Kanban, Eisenhower, Capacidad, Proyectos y Auditoria.
- `app/services/`: casos de uso de negocio.
- `app/business_rules/`: priorizacion, capacidad y restricciones de subtareas.
- `app/repositories/`: contratos y repositorios CSV/SQLite/Snowflake.
- `app/database/`: DDL Snowflake, seed SQL y modelo ER.
- `tests/`: pruebas basicas de reglas criticas.

## Modelo de despliegue

1. Validar localmente con CSV.
2. Crear objetos Snowflake con `app/database/snowflake_ddl.sql`.
3. Cargar datos base con `app/database/seed_data.sql`.
4. Configurar secretos de Streamlit o variables de entorno.
5. Cambiar `APP_REPOSITORY=snowflake` cuando el repositorio Snowflake este habilitado.
