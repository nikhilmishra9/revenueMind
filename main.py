import streamlit as st
import importlib

# Page Config
st.set_page_config(page_title="RevenueMind | AI Sales Analytics", page_icon="assets/logo.png", layout="wide")

# Custom CSS
st.markdown("""
<style>
/* Streamlit specific card styling can go here if needed */
</style>
""", unsafe_allow_html=True)

from src.services.data_service import load_data
from src.components.sidebar import render_filters, render_navigation, render_ai_settings
from src.components.ai_components import show_chat_dialog

# Load Data
@st.cache_data
def get_data():
    return load_data('data/sales_data_sample.csv')

try:
    df = get_data()
except FileNotFoundError:
    st.error("Error: 'sales_data_sample.csv' not found. Please ensure the file is in the 'data' directory.")
    st.stop()

# --- Sidebar ---
st.sidebar.image("assets/logo.png", use_container_width=True)

# 1. Filters
filtered_df = render_filters(df)

# 2. Navigation
current_page = render_navigation()

# 3. AI Settings
api_key = render_ai_settings()

# --- Main Content Routing ---
# Title is handled by the logo or we can have a smaller title
# st.title("📊 Sales Analytics Dashboard") # Removed old title
st.title("RevenueMind Dashboard")

# Page Routing Map
page_map = {
    "Summary Metrics": "src.pages.dashboard_summary",
    "Temporal Patterns": "src.pages.temporal_patterns",
    "Product & Category": "src.pages.product_category",
    "Geography": "src.pages.geography",
    "🗺️ Territory Performance": "src.pages.territory",
    "🔮 Forecasting": "src.pages.forecasting",
    "🔎 Anomaly Detection": "src.pages.anomaly_detection",
    "RFM Segmentation": "src.pages.rfm_segmentation",
    "👥 Cohort Retention": "src.pages.cohort_retention",
    "⚠️ Churn Prediction": "src.pages.churn_prediction",
    "💎 Customer Lifetime Value": "src.pages.clv",
    "🚀 Product Demand": "src.pages.product_demand",
    "🧺 Market Basket": "src.pages.market_basket",
    "⚖️ Pareto Principle": "src.pages.pareto",
    "💰 Pricing & Margins": "src.pages.pricing_margins",
    "📏 Deal Size": "src.pages.deal_size",
    "🎲 What-If Simulator": "src.pages.what_if",
    "🎯 Smart Recommendations": "src.pages.smart_recs",
    "Data View": "src.pages.data_view"
}

# Reset chat dialog if page changed
if st.session_state.get('last_page') != current_page:
    st.session_state['chat_dialog_open'] = False
    st.session_state['last_page'] = current_page
if 'last_page' not in st.session_state:
    st.session_state['last_page'] = "Summary Metrics"

# Render Page
if current_page in page_map:
    module_name = page_map[current_page]
    module = importlib.import_module(module_name)
    module.render(filtered_df, api_key)
else:
    st.error(f"Page '{current_page}' not found.")

# Chat Dialog
if st.session_state.get('chat_dialog_open', False):
    show_chat_dialog(filtered_df, api_key)
