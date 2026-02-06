import streamlit as st
from src.services.analytics_service import calculate_clv
from src.visualization import charts

def render(df, api_key):
    st.subheader("Customer Lifetime Value (CLV)")
    clv_df = calculate_clv(df)
    
    st.plotly_chart(charts.plot_clv_distribution(clv_df), use_container_width=True)
    
    st.write("### Top Customers by CLV")
    st.dataframe(clv_df.head(20))
