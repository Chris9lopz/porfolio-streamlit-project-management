from __future__ import annotations

import streamlit as st

from app.components.layout import apply_page_config, render_sidebar_context
from app.services.container import get_services


apply_page_config()
render_sidebar_context()
services = get_services()

st.title("Eisenhower Matrix")
st.plotly_chart(services.metrics.eisenhower_chart(), use_container_width=True)

tasks = services.tasks.list_tasks()
if not tasks.empty:
    st.dataframe(
        tasks[["task_id", "name", "project_name", "assignees", "priority", "status", "urgency", "importance", "quadrant"]],
        use_container_width=True,
        hide_index=True,
    )
