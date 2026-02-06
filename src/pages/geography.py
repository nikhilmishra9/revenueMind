import streamlit as st
from src.visualization import charts

def render(df, api_key):
    st.subheader("Geographic Distribution")
    st.plotly_chart(charts.plot_geography(df), use_container_width=True)
