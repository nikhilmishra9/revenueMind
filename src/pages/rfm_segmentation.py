import streamlit as st
from src.services.analytics_service import calculate_rfm
from src.visualization import charts

def render(df, api_key):
    st.subheader("Customer Segmentation (RFM)")
    rfm_df = calculate_rfm(df)
    
    c1, c2 = st.columns([2, 1])
    
    with c1:
        st.plotly_chart(charts.plot_rfm_scatter(rfm_df), use_container_width=True)
        
    with c2:
        st.plotly_chart(charts.plot_rfm_distribution(rfm_df), use_container_width=True)
        
    with st.expander("View RFM Details"):
        st.dataframe(rfm_df[['Recency', 'Frequency', 'Monetary', 'Customer_Segment']].sort_values('Monetary', ascending=False))
