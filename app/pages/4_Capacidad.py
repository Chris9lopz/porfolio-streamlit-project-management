from __future__ import annotations

import plotly.express as px
import streamlit as st

from app.components.layout import apply_page_config, render_sidebar_context
from app.services.container import get_services


apply_page_config()
render_sidebar_context()
services = get_services()

st.title("Capacidad del Equipo")
capacity = services.metrics.capacity_by_person()

if capacity.empty:
    st.info("No hay usuarios cargados.")
else:
    st.plotly_chart(
        px.bar(
            capacity,
            x="name",
            y="capacity_used_pct",
            color="capacity_status",
            hover_data=["job_title", "team", "assigned_effort_hours", "weekly_availability_hours"],
            title="Capacidad utilizada por persona",
        ),
        use_container_width=True,
    )
    st.dataframe(capacity, use_container_width=True, hide_index=True)
