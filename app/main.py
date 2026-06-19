from __future__ import annotations

import streamlit as st

from app.components.layout import apply_page_config, render_sidebar_context
from app.services.container import get_services


apply_page_config()
services = get_services()

st.title("Gestion de Actividades del Equipo")
render_sidebar_context()

metrics = services.metrics.get_dashboard_metrics()

left, middle, right, fourth = st.columns(4)
left.metric("Total tareas", metrics.total_tasks)
middle.metric("Abiertas", metrics.open_tasks)
right.metric("Cerradas", metrics.closed_tasks)
fourth.metric("Vencidas", metrics.overdue_tasks)

st.subheader("Resumen ejecutivo")
st.write(
    "Vista global para priorizar trabajo, monitorear capacidad y mantener trazabilidad de cambios."
)

col_a, col_b = st.columns(2)
with col_a:
    st.plotly_chart(services.metrics.tasks_by_status_chart(), use_container_width=True)
with col_b:
    st.plotly_chart(services.metrics.tasks_by_priority_chart(), use_container_width=True)

st.subheader("Acciones rapidas")
tasks = services.tasks.list_tasks(include_deleted=False)
if tasks.empty:
    st.info("No hay tareas registradas.")
else:
    st.dataframe(
        tasks[["task_id", "name", "project_name", "assignees", "status", "priority", "due_date"]],
        use_container_width=True,
        hide_index=True,
    )
