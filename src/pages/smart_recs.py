import streamlit as st
from src.services.analytics_service import identify_opportunity_segments
from src.services.ai_service import get_segment_action_plan
from src.components.ai_components import render_ai_insight

def render(df, api_key):
    st.subheader("Targeted Recommendation Engine")
    st.info("AI-detected customer segments that represent key opportunities for retention, upsell, or activation.")
    
    segments = identify_opportunity_segments(df)
    
    # Summary Metrics
    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("At-Risk VIPs", len(segments["At-Risk VIPs"]), help="High spenders who haven't bought recently")
    with c2:
        st.metric("Loyal Low Spenders", len(segments["Loyal Low Spenders"]), help="Frequent buyers with low avg order value")
    with c3:
        st.metric("New Potential", len(segments["New Potential"]), help="Recent customers with only 1-2 purchases")
        
    st.divider()
    
    # Action Tabs
    tabs = st.tabs(segments.keys())
    
    for i, (seg_name, seg_df) in enumerate(segments.items()):
        with tabs[i]:
            if seg_df.empty:
                st.warning(f"No customers currently match the criteria for {seg_name}.")
            else:
                # Calculate simple stats for AI context
                avg_val = seg_df['Monetary'].mean() if not seg_df.empty else 0
                count = len(seg_df)
                
                st.markdown(f"#### {seg_name} ({count} Customers)")
                
                # AI Strategy Button
                render_ai_insight(api_key, get_segment_action_plan, f"Action_{i}", seg_name, count, avg_val)
                
                with st.expander("View Customer List"):
                    st.dataframe(seg_df[['CUSTOMERNAME', 'Recency', 'Frequency', 'Monetary']].sort_values('Monetary', ascending=False))
