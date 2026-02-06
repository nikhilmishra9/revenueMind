import streamlit as st
from src.services.analytics_service import calculate_territory_performance
from src.visualization import charts

def render(df, api_key):
    st.subheader("Territory Performance")
    terr_df = calculate_territory_performance(df)
    st.plotly_chart(charts.plot_territory_performance(terr_df), use_container_width=True)
