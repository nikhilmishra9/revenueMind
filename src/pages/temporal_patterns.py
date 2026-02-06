import streamlit as st
from src.services.analytics_service import calculate_seasonality, get_monthly_breakdown
from src.services.ai_service import get_temporal_analysis
from src.visualization import charts
from src.components.ai_components import render_ai_insight

def render(df, api_key):
    monthly_sales = calculate_seasonality(df)
    
    # Add AI analysis for Temporal Patterns with inline header
    render_ai_insight(api_key, get_temporal_analysis, "Seasonality", monthly_sales.reset_index(), header="### Monthly Sales Trends")
    
    st.plotly_chart(charts.plot_sales_trend(monthly_sales), use_container_width=True)
    
    st.markdown("---")
    st.markdown("### Monthly Deep Dive")
    monthly_category, detailed_stats = get_monthly_breakdown(df)
    
    # Stacked Bar Chart
    st.plotly_chart(charts.plot_monthly_breakdown(monthly_category), use_container_width=True)
    
    st.write("### Monthly Performance Table")
    st.dataframe(detailed_stats.style.format({
        "SALES": "${:,.2f}",
        "MoM Growth": "{:+.2f}%",
        "Top_Product_Revenue": "${:,.2f}"
    }))
    
    # Seasonality Observation
    st.info("💡 Note: Check for peaks around November/December for potential holiday seasonality.")
