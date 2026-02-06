import streamlit as st
from src.services.analytics_service import calculate_cohort_retention
from src.visualization import charts

def render(df, api_key):
    st.subheader("Cohort Analysis (Retention)")
    retention_matrix = calculate_cohort_retention(df)
    st.plotly_chart(charts.plot_cohort_retention(retention_matrix), use_container_width=True)
    st.info("Visualizes the percentage of customers returning in subsequent months after their first purchase.")
