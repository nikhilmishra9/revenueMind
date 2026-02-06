import streamlit as st
from src.services.analytics_service import calculate_market_basket
from src.visualization import charts

def render(df, api_key):
    st.subheader("Market Basket Analysis")
    basket_df = calculate_market_basket(df)
    st.plotly_chart(charts.plot_market_basket(basket_df), use_container_width=True)
    st.markdown("**Top Associated Products**")
    st.dataframe(basket_df.head(10))
