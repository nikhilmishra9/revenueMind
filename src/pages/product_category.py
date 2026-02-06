import streamlit as st
from src.services.analytics_service import calculate_top_performers
from src.services.ai_service import get_product_analysis
from src.visualization import charts
from src.components.ai_components import render_ai_insight

def render(df, api_key):
    # Calculate data first
    top_products = calculate_top_performers(df)
    cat_sales = df.groupby('PRODUCTLINE')['SALES'].sum().reset_index()
    
    # Add AI Analysis with inline header replaces subheader
    render_ai_insight(api_key, get_product_analysis, "Products", top_products, cat_sales, header="Category & Product Analysis")
    
    c1, c2 = st.columns(2)
    
    with c1:
        st.markdown("**Sales by Category**")
        st.plotly_chart(charts.plot_sales_by_category(df), use_container_width=True)
        
    with c2:
        st.markdown("**Top Performing Products**")
        # Recalculate or reuse top_products? It's cheap.
        st.plotly_chart(charts.plot_top_products(top_products), use_container_width=True)
