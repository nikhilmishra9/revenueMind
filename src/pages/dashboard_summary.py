import streamlit as st
from src.services.ai_service import generate_weekly_report, get_ai_summary
from src.services.analytics_service import calculate_summary_metrics
from src.visualization import charts
from src.components.ai_components import render_ai_insight

def render(df, api_key):
    # --- Automated Weekly Report ---
    if api_key:
        with st.expander("📝 Weekly Executive Brief (AI Generated)", expanded=True):
            generate_report = False
            if 'weekly_report' not in st.session_state:
                generate_report = True
            
            if st.button("🔄 Regenerate Brief", key="regen_brief", help="Update the report with the latest data context"):
                generate_report = True
            
            if generate_report:
                with st.spinner("✍️ Writing Weekly Brief..."):
                    report_text = generate_weekly_report(df, api_key)
                    st.session_state['weekly_report'] = report_text
            
            if 'weekly_report' in st.session_state:
                st.markdown(st.session_state['weekly_report'])
    else:
        st.info("ℹ️ **Pro Tip:** Enter your Gemini API Key in the **✨ AI Settings** sidebar to unlock the **Automated Weekly Executive Brief** and AI-powered insights!")
    
    # --- Header & AI ---
    metrics, trends = calculate_summary_metrics(df)
    
    # Use reusable component with inline header
    render_ai_insight(api_key, get_ai_summary, "Summary", metrics, trends, header="### Executive Summary")

    # --- Financial Performance Section ---
    st.subheader("💰 Financial Performance")
    f1, f2, f3 = st.columns(3)
    
    with f1:
        with st.container(border=True):
            st.metric("Total Revenue", f"${metrics['total_sales']:,.2f}")
            st.plotly_chart(charts.plot_sparkline(trends['total_sales']), use_container_width=True, config={'displayModeBar': False})
            
    with f2:
        with st.container(border=True):
            st.metric("Avg Order Value", f"${metrics['avg_order_value']:,.2f}")
            st.plotly_chart(charts.plot_sparkline(trends['avg_order_value']), use_container_width=True, config={'displayModeBar': False})
            
    with f3:
        with st.container(border=True):
            st.metric("MoM Growth", f"{metrics['mom_growth']:+.2f}%", delta_color="normal")
            st.plotly_chart(charts.plot_sparkline(trends['mom_growth']), use_container_width=True, config={'displayModeBar': False})

    # --- Customer Health Section ---
    st.subheader("👥 Customer Health")
    c1, c2, c3 = st.columns(3)
    
    with c1:
        with st.container(border=True):
            st.metric("Active Customers", f"{metrics['active_customers']}")
            st.plotly_chart(charts.plot_sparkline(trends['active_customers']), use_container_width=True, config={'displayModeBar': False})
            
    with c2:
        with st.container(border=True):
            st.metric("Total Orders", f"{metrics['total_orders']}")
            st.plotly_chart(charts.plot_sparkline(trends['total_orders']), use_container_width=True, config={'displayModeBar': False})
            
    with c3:
        with st.container(border=True):
            st.metric("Revenue / Customer", f"${metrics['rev_per_customer']:,.2f}")
            st.plotly_chart(charts.plot_sparkline(trends['rev_per_customer']), use_container_width=True, config={'displayModeBar': False})
    
    st.markdown("---")
    st.info("💡 Tip: Use the 'Year' filter in the sidebar to analyze specific periods.")
