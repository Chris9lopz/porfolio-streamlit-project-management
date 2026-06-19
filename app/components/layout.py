from __future__ import annotations

import streamlit as st


def apply_page_config() -> None:
    st.set_page_config(
        page_title="Gestion de Actividades",
        page_icon=":clipboard:",
        layout="wide",
        initial_sidebar_state="expanded",
    )


def render_sidebar_context() -> None:
    st.sidebar.title("Gestion del Equipo")
    st.sidebar.caption("Vista global de proyectos, tareas, prioridad y capacidad.")
    st.sidebar.selectbox("Rol", ["Desarrollador", "Administrador"], key="role")
    st.sidebar.text_input("Usuario actual", value="local.dev", key="actor")


def require_developer_role() -> bool:
    if st.session_state.get("role", "Desarrollador") != "Desarrollador":
        st.warning("Rol Administrador: solo lectura.")
        return False
    return True
