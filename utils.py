from src.services.data_service import load_data
from src.services.ai_service import (
    generate_weekly_report, 
    explain_anomalies_with_ai, 
    assess_scenario_risk, 
    get_segment_action_plan, 
    get_ai_summary, 
    get_temporal_analysis, 
    get_product_analysis, 
    get_churn_analysis, 
    answer_data_question,
    generate_gemini_response
)
from src.services.analytics_service import (
    calculate_top_performers,
    calculate_seasonality,
    calculate_rfm,
    identify_opportunity_segments,
    calculate_pricing_metrics,
    calculate_cohort_retention,
    detect_sales_anomalies,
    simulate_revenue_scenario,
    predict_sales,
    calculate_summary_metrics,
    predict_churn,
    calculate_clv,
    calculate_product_velocity,
    calculate_territory_performance,
    get_monthly_breakdown,
    calculate_market_basket,
    calculate_pareto,
    analyze_deal_size
)
