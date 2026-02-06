import streamlit as st
from src.services.analytics_service import calculate_pareto
from src.visualization import charts

def render(df, api_key):
    st.subheader("Pareto Analysis (80/20 Rule)")
    tabs = st.tabs(["By Product", "By Customer"])
    
    with tabs[0]:
        pareto_product = calculate_pareto(df, 'PRODUCTCODE')
        st.plotly_chart(charts.plot_pareto(pareto_product, 'Product'), use_container_width=True)
        
    with tabs[1]:
        pareto_customer = calculate_pareto(df, 'CUSTOMERNAME')
        st.plotly_chart(charts.plot_pareto(pareto_customer, 'Customer'), use_container_width=True)
