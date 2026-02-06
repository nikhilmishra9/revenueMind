import streamlit as st
from src.services.analytics_service import detect_sales_anomalies
from src.services.ai_service import explain_anomalies_with_ai
from src.visualization import charts
from src.components.ai_components import render_ai_insight

def render(df, api_key):
    st.subheader("Statistical Anomaly Detection")
    st.info("Identifying unusual spikes or drops in daily sales performance (Outliers > 2 Std Dev).")
    
    # Calculate Anomalies
    daily_sales_anomalies = detect_sales_anomalies(df)
    
    # Plot Anomalies
    st.plotly_chart(charts.plot_anomalies(daily_sales_anomalies), use_container_width=True)
    
    # AI Explanation
    st.markdown("### 🤖 AI Anomaly Explanation")
    # Using the reusable component pattern
    render_ai_insight(api_key, explain_anomalies_with_ai, "Anomalies", daily_sales_anomalies, df)
    # Data Table
    with st.expander("View Anomaly Data"):
        st.dataframe(daily_sales_anomalies[daily_sales_anomalies['is_anomaly'] == True].sort_values('SALES', ascending=False))
