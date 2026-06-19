from __future__ import annotations

import streamlit as st

from app.components.layout import apply_page_config, render_sidebar_context
from app.services.container import get_services


apply_page_config()
render_sidebar_context()
services = get_services()

st.title("Dashboard Ejecutivo")
metrics = services.metrics.get_dashboard_metrics()

columns = st.columns(6)
columns[0].metric("Total", metrics.total_tasks)
columns[1].metric("Abiertas", metrics.open_tasks)
columns[2].metric("Cerradas", metrics.closed_tasks)
columns[3].metric("Vencidas", metrics.overdue_tasks)
columns[4].metric("Lead Time", f"{metrics.average_lead_time_days} dias")
columns[5].metric("Sobreasignados", metrics.overallocated_people)

left, right = st.columns(2)
with left:
    st.plotly_chart(services.metrics.tasks_by_status_chart(), use_container_width=True)
    st.plotly_chart(services.metrics.tasks_by_project_chart(), use_container_width=True)
with right:
    st.plotly_chart(services.metrics.tasks_by_priority_chart(), use_container_width=True)
    st.plotly_chart(services.metrics.weekly_trend_chart(), use_container_width=True)

st.plotly_chart(services.metrics.monthly_trend_chart(), use_container_width=True)

st.download_button(
    "Exportar metricas CSV",
    services.metrics.export_metrics().to_csv(index=False),
    file_name="metricas.csv",
    mime="text/csv",
)
