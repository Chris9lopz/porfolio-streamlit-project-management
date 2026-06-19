from __future__ import annotations

import streamlit as st

from app.components.forms import task_form
from app.components.layout import apply_page_config, render_sidebar_context, require_developer_role
from app.services.container import get_services


apply_page_config()
render_sidebar_context()
services = get_services()

st.title("Kanban")
tasks = services.tasks.list_tasks()
projects = services.repository.list_projects()
users = services.repository.list_users()
statuses = services.tasks.list_statuses()

with st.expander("Crear tarea", expanded=False):
    if require_developer_role():
        payload = task_form(projects, users, statuses)
        if payload:
            services.tasks.create_task(actor=st.session_state.get("actor"), **payload)
            st.success("Tarea creada.")
            st.rerun()

filter_cols = st.columns(4)
project_filter = filter_cols[0].selectbox("Proyecto", ["Todos"] + projects["name"].tolist())
assignee_filter = filter_cols[1].selectbox("Responsable", ["Todos"] + users["name"].tolist())
priority_filter = filter_cols[2].selectbox("Prioridad", ["Todas", "Critica", "Alta", "Media", "Baja"])
status_filter = filter_cols[3].selectbox("Estado", ["Todos"] + statuses)
search = st.text_input("Busqueda", placeholder="Nombre o descripcion")

filtered = tasks.copy()
if project_filter != "Todos":
    filtered = filtered[filtered["project_name"] == project_filter]
if assignee_filter != "Todos":
    filtered = filtered[filtered["assignees"].str.contains(assignee_filter, case=False, na=False)]
if priority_filter != "Todas":
    filtered = filtered[filtered["priority"] == priority_filter]
if status_filter != "Todos":
    filtered = filtered[filtered["status"] == status_filter]
if search:
    filtered = filtered[
        filtered["name"].str.contains(search, case=False, na=False)
        | filtered["description"].str.contains(search, case=False, na=False)
    ]

columns = st.columns(len(statuses))
can_edit = st.session_state.get("role", "Desarrollador") == "Desarrollador"
priority_color = {"Critica": "#D64545", "Alta": "#E8871E", "Media": "#D9A441", "Baja": "#4B9B6A"}

for index, status in enumerate(statuses):
    with columns[index]:
        st.subheader(status)
        status_tasks = filtered[filtered["status"] == status]
        for _, task in status_tasks.iterrows():
            border = priority_color.get(task["priority"], "#888888")
            disabled = "opacity:0.55;" if task["status"] == "Bloqueado" else ""
            st.markdown(
                f"""
                <div style="border-left: 6px solid {border}; padding: 0.6rem; margin-bottom: 0.6rem; background: #f7f7f9; border-radius: 6px; {disabled}">
                    <strong>{task['name']}</strong><br>
                    <small>{task['project_name']} · {task['assignees']}</small><br>
                    <small>Prioridad: {task['priority']} · Vence: {task['due_date']}</small>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if can_edit:
                new_status = st.selectbox(
                    "Mover a",
                    statuses,
                    index=statuses.index(status),
                    key=f"move_{task['task_id']}",
                    label_visibility="collapsed",
                )
                if new_status != status:
                    try:
                        services.tasks.update_task_status(task["task_id"], new_status, st.session_state.get("actor"))
                        st.success("Estado actualizado.")
                        st.rerun()
                    except ValueError as exc:
                        st.error(str(exc))

st.download_button(
    "Exportar tareas CSV",
    tasks.to_csv(index=False),
    file_name="tareas.csv",
    mime="text/csv",
)
