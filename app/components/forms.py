from __future__ import annotations

from datetime import date

import pandas as pd
import streamlit as st


def task_form(projects: pd.DataFrame, users: pd.DataFrame, statuses: list[str]) -> dict | None:
    with st.form("task_form", clear_on_submit=True):
        name = st.text_input("Nombre")
        description = st.text_area("Descripcion")
        project_options = dict(zip(projects["name"], projects["project_id"]))
        project_name = st.selectbox("Proyecto", list(project_options.keys()))
        assignee_options = dict(zip(users["name"], users["user_id"]))
        assignee_names = st.multiselect("Responsables", list(assignee_options.keys()))
        due_date = st.date_input("Fecha limite", value=date.today())
        status = st.selectbox("Estado", statuses)
        urgency = st.slider("Urgencia", 1, 5, 3)
        importance = st.slider("Importancia", 1, 5, 3)
        estimated_effort = st.number_input("Esfuerzo estimado (horas)", min_value=0.0, value=4.0, step=1.0)
        submitted = st.form_submit_button("Crear tarea")
    if not submitted:
        return None
    return {
        "name": name,
        "description": description,
        "project_id": project_options[project_name],
        "assignee_ids": [assignee_options[name] for name in assignee_names],
        "due_date": due_date,
        "status": status,
        "urgency": urgency,
        "importance": importance,
        "estimated_effort_hours": estimated_effort,
    }


def project_form(users: pd.DataFrame) -> dict | None:
    with st.form("project_form", clear_on_submit=True):
        name = st.text_input("Nombre del proyecto")
        description = st.text_area("Descripcion")
        start_date = st.date_input("Fecha inicio", value=date.today())
        expected_end_date = st.date_input("Fecha fin esperada", value=date.today())
        status = st.selectbox("Estado", ["Activo", "En pausa", "Finalizado"])
        leader_options = dict(zip(users["name"], users["user_id"]))
        leader_name = st.selectbox("Lider del proyecto", list(leader_options.keys()))
        submitted = st.form_submit_button("Crear proyecto")
    if not submitted:
        return None
    return {
        "name": name,
        "description": description,
        "start_date": start_date,
        "expected_end_date": expected_end_date,
        "status": status,
        "leader_user_id": leader_options[leader_name],
    }
