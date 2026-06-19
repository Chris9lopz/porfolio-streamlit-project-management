from __future__ import annotations

import streamlit as st

from app.components.forms import project_form
from app.components.layout import apply_page_config, render_sidebar_context, require_developer_role
from app.services.container import get_services


apply_page_config()
render_sidebar_context()
services = get_services()

st.title("Proyectos")
users = services.repository.list_users()

with st.expander("Crear proyecto", expanded=False):
    if require_developer_role():
        payload = project_form(users)
        if payload:
            services.projects.create_project(**payload)
            st.success("Proyecto creado.")
            st.rerun()

projects = services.projects.list_projects()
st.dataframe(projects, use_container_width=True, hide_index=True)

st.download_button(
    "Exportar proyectos CSV",
    projects.to_csv(index=False),
    file_name="proyectos.csv",
    mime="text/csv",
)
