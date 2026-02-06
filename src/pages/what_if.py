import streamlit as st
from src.services.analytics_service import simulate_revenue_scenario
from src.services.ai_service import assess_scenario_risk
from src.visualization import charts
from src.components.ai_components import render_ai_insight

def render(df, api_key):
    st.subheader("Predictive Scenario Simulator")
    st.info("Adjust Price and Volume assumptions to simulate future revenue impact.")
    
    # Base Metric
    current_rev = df['SALES'].sum()
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        with st.container(border=True):
            st.markdown("#### Scenario Inputs")
            price_delta = st.slider("Price Change (%)", -20, 20, 0, 1, format="%d%%")
            vol_delta = st.slider("Volume Change (%)", -20, 20, 0, 1, format="%d%%")
            
            # Recalculate
            sim_results = simulate_revenue_scenario(current_rev, price_delta, vol_delta)
            
            st.divider()
            
            # Display Results
            new_rev = sim_results['new_revenue']
            delta = new_rev - current_rev
            st.metric("Projected Revenue", f"${new_rev:,.0f}", f"{delta:+,.0f}", delta_color="normal")
            
            st.metric("Price Effect", f"${sim_results['price_effect']:+,.0f}")
            st.metric("Volume Effect", f"${sim_results['volume_effect']:+,.0f}")
            
    with col2:
        # Waterfall Chart
        st.plotly_chart(charts.plot_scenario_waterfall(sim_results), use_container_width=True)
        
    # AI Risk Assessment
    st.markdown("### 🤖 Strategy Risk Advisor")
    scenario_context = {
        "price_change": price_delta, 
        "volume_change": vol_delta
    }
    render_ai_insight(api_key, assess_scenario_risk, "Risk", scenario_context)
