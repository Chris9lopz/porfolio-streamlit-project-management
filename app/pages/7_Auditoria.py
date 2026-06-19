from __future__ import annotations

import streamlit as st

from app.components.layout import apply_page_config, render_sidebar_context
from app.services.container import get_services


apply_page_config()
render_sidebar_context()
services = get_services()

st.title("Historial y Auditoria")
history = services.repository.list_history()
st.dataframe(history, use_container_width=True, hide_index=True)
