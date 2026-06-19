from __future__ import annotations

import streamlit as st

from app.components.layout import apply_page_config, render_sidebar_context, require_developer_role
from app.services.container import get_services


apply_page_config()
render_sidebar_context()
services = get_services()

st.title("Subtareas")
tasks = services.tasks.list_tasks()
statuses = services.tasks.list_statuses()

if tasks.empty:
    st.info("Cree una tarea antes de agregar subtareas.")
else:
    task_options = dict(zip(tasks["name"], tasks["task_id"]))
    selected_task_name = st.selectbox("Tarea padre", list(task_options.keys()))
    selected_task_id = task_options[selected_task_name]

    if require_developer_role():
        with st.form("subtask_form", clear_on_submit=True):
            name = st.text_input("Nombre de subtarea")
            status = st.selectbox("Estado", statuses)
            submitted = st.form_submit_button("Crear subtarea")
        if submitted:
            services.tasks.create_subtask(selected_task_id, name, status, st.session_state.get("actor"))
            st.success("Subtarea creada.")
            st.rerun()

    subtasks = services.tasks.list_subtasks(selected_task_id)
    for _, subtask in subtasks.iterrows():
        cols = st.columns([3, 2])
        cols[0].write(subtask["name"])
        if st.session_state.get("role", "Desarrollador") == "Desarrollador":
            new_status = cols[1].selectbox(
                "Estado",
                statuses,
                index=statuses.index(subtask["status"]) if subtask["status"] in statuses else 0,
                key=f"subtask_{subtask['subtask_id']}",
            )
            if new_status != subtask["status"]:
                services.tasks.update_subtask_status(subtask["subtask_id"], new_status, st.session_state.get("actor"))
                st.rerun()
        else:
            cols[1].write(subtask["status"])
