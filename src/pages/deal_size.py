import streamlit as st
from src.services.analytics_service import analyze_deal_size
from src.visualization import charts

def render(df, api_key):
    st.subheader("Deal Size Analysis")
    deal_stats = analyze_deal_size(df)
    st.plotly_chart(charts.plot_deal_size_distribution(deal_stats), use_container_width=True)
