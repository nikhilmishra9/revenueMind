import streamlit as st
import pandas as pd

def render_filters(df):
    """
    Renders sidebar filters and returns the filtered dataframe.
    """
    st.sidebar.header("Filter Data")
    
    filter_mode = st.sidebar.radio("Filter Mode", ["Yearly", "Presets", "Custom"], index=0)
    
    if filter_mode == "Yearly":
        years = sorted(df['YEAR_ID'].unique())
        selected_year = st.sidebar.multiselect("Select Year", years, default=years)
        if selected_year:
            filtered_df = df[df['YEAR_ID'].isin(selected_year)]
        else:
            filtered_df = df
            
    elif filter_mode == "Presets":
        max_date = df['ORDERDATE'].max()
        preset = st.sidebar.selectbox("Select Range", ["Last 30 Days", "Last 3 Months", "Last 6 Months", "All Time"])
        
        if preset == "Last 30 Days":
            start_date = max_date - pd.Timedelta(days=30)
        elif preset == "Last 3 Months":
            start_date = max_date - pd.Timedelta(days=90)
        elif preset == "Last 6 Months":
            start_date = max_date - pd.Timedelta(days=180)
        else:
            start_date = df['ORDERDATE'].min()
            
        filtered_df = df[df['ORDERDATE'] >= start_date]
        st.sidebar.info(f"Data from {start_date.date()} to {max_date.date()}")
        
    else: # Custom
        min_date = df['ORDERDATE'].min().date()
        max_date = df['ORDERDATE'].max().date()
        
        date_range = st.sidebar.date_input(
            "Select Date Range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date
        )
        
        if isinstance(date_range, tuple) and len(date_range) == 2:
            start_dt, end_dt = date_range
            filtered_df = df[(df['ORDERDATE'].dt.date >= start_dt) & (df['ORDERDATE'].dt.date <= end_dt)]
        else:
            filtered_df = df
            
    return filtered_df

def render_navigation():
    """
    Renders sidebar navigation groups and returns the selected page.
    Manages session state for exclusive radio button selection.
    """
    if 'current_page' not in st.session_state:
        st.session_state['current_page'] = "Summary Metrics"
        
    def get_index(options, current):
        try:
            return options.index(current)
        except ValueError:
            return None

    def on_nav_change(key_name):
        if key_name in st.session_state:
            st.session_state['current_page'] = st.session_state[key_name]
        
        all_nav_keys = ["nav_grp_overview", "nav_grp_sales", "nav_grp_product", "nav_grp_customer", "nav_grp_financial"]
        for k in all_nav_keys:
            if k != key_name:
                st.session_state[k] = None

    # Group 1: Overview
    st.sidebar.caption("📊 Overview")
    valid_pages_overview = ["Summary Metrics", "Data View"]
    st.sidebar.radio(
        "Overview", 
        valid_pages_overview, 
        label_visibility="collapsed", 
        key="nav_grp_overview",
        index=get_index(valid_pages_overview, st.session_state['current_page']),
        on_change=on_nav_change, args=("nav_grp_overview",)
    )

    # Group 2: Sales Performance
    st.sidebar.caption("📈 Sales Performance")
    valid_pages_sales = ["Temporal Patterns", "Geography", "🗺️ Territory Performance", "🔮 Forecasting", "🔎 Anomaly Detection"]
    st.sidebar.radio(
        "Sales Performance", 
        valid_pages_sales, 
        label_visibility="collapsed", 
        key="nav_grp_sales",
        index=get_index(valid_pages_sales, st.session_state['current_page']),
        on_change=on_nav_change, args=("nav_grp_sales",)
    )

    # Group 3: Product & Inventory
    st.sidebar.caption("📦 Product & Inventory")
    valid_pages_product = ["Product & Category", "🚀 Product Demand", "🧺 Market Basket", "⚖️ Pareto Principle"]
    st.sidebar.radio(
        "Product & Inventory", 
        valid_pages_product, 
        label_visibility="collapsed", 
        key="nav_grp_product",
        index=get_index(valid_pages_product, st.session_state['current_page']),
        on_change=on_nav_change, args=("nav_grp_product",)
    )

    # Group 4: Customer Insights
    st.sidebar.caption("👥 Customer Insights")
    valid_pages_customer = ["RFM Segmentation", "👥 Cohort Retention", "⚠️ Churn Prediction", "💎 Customer Lifetime Value", "🎯 Smart Recommendations"]
    st.sidebar.radio(
        "Customer Insights", 
        valid_pages_customer, 
        label_visibility="collapsed", 
        key="nav_grp_customer",
        index=get_index(valid_pages_customer, st.session_state['current_page']),
        on_change=on_nav_change, args=("nav_grp_customer",)
    )

    # Group 5: Financials
    st.sidebar.caption("💰 Financials")
    valid_pages_financial = ["💰 Pricing & Margins", "📏 Deal Size", "🎲 What-If Simulator"]
    st.sidebar.radio(
        "Financials", 
        valid_pages_financial, 
        label_visibility="collapsed", 
        key="nav_grp_financial",
        index=get_index(valid_pages_financial, st.session_state['current_page']),
        on_change=on_nav_change, args=("nav_grp_financial",)
    )
    
    return st.session_state['current_page']

def render_ai_settings():
    """
    Renders AI settings in sidebar and returns API key.
    """
    with st.sidebar.expander("✨ AI Settings"):
        api_key = st.text_input("Gemini API Key", type="password", help="Enter your Google Gemini API Key to enable AI insights.")
    return api_key
