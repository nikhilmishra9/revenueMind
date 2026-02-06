import streamlit as st
from src.services.analytics_service import predict_sales
from src.visualization import charts

def render(df, api_key):
    st.subheader("Sales Forecasting")
    months_ahead = st.slider("Months to Forecast", 1, 12, 6)
    forecast_df = predict_sales(df, months_ahead)
    st.plotly_chart(charts.plot_forecast(forecast_df), use_container_width=True)
