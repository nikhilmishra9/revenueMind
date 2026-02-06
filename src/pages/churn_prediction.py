import streamlit as st
from src.services.analytics_service import predict_churn
from src.services.ai_service import get_churn_analysis
from src.visualization import charts
from src.components.ai_components import render_ai_insight

def render(df, api_key):
    churn_df = predict_churn(df)
    
    # Add AI Analysis with inline header
    render_ai_insight(api_key, get_churn_analysis, "Churn", churn_df, header="Customer Churn Prediction")
    
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(charts.plot_churn_risk(churn_df), use_container_width=True)
    with col2:
        st.write("### High Risk Customers")
        st.dataframe(churn_df[churn_df['RiskCategory'] == 'High Risk'][['CUSTOMERNAME', 'DaysSinceLast', 'AvgDaysBetween', 'ChurnRiskScore']].sort_values('ChurnRiskScore', ascending=False))
        
    st.info("Risk Score = Days Since Last Order / Avg Days Between Orders. > 3.0 is High Risk.")
