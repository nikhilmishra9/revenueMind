import streamlit as st
from src.services.analytics_service import calculate_product_velocity
from src.visualization import charts

def render(df, api_key):
    st.subheader("Product Demand Velocity")
    velocity_df = calculate_product_velocity(df)
    st.plotly_chart(charts.plot_product_velocity(velocity_df), use_container_width=True)
    st.info("Identifies fast-moving products ensuring stock optimization.")
