import streamlit as st
from src.services.analytics_service import calculate_pricing_metrics
from src.visualization import charts

def render(df, api_key):
    st.subheader("Pricing & Margin Analysis")
    pricing_df = calculate_pricing_metrics(df)
    st.plotly_chart(charts.plot_pricing_distribution(pricing_df), use_container_width=True)
    st.info("Analyze the distribution of discounts to understand pricing strategy effectiveness.")
