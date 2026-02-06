import google.generativeai as genai
import datetime as dt
import datetime
import pandas as pd
import numpy as np
import re

def generate_weekly_report(df, api_key):
    """
    Generates a weekly executive brief using Gemini, based on the last 7 days of data.
    """
    if not api_key:
        return "Please enter your Gemini API Key in the sidebar to generate the weekly report."
        
    try:
        # 1. Determine "Current" Week (Last 7 days of data)
        max_date = df['ORDERDATE'].max()
        current_week_start = max_date - datetime.timedelta(days=6) # Inclusive 7 days
        
        # 2. Determine "Previous" Week
        prev_week_start = current_week_start - datetime.timedelta(days=7)
        prev_week_end = current_week_start - datetime.timedelta(days=1)
        
        # 3. Filter Data
        current_week_df = df[(df['ORDERDATE'] >= current_week_start) & (df['ORDERDATE'] <= max_date)]
        prev_week_df = df[(df['ORDERDATE'] >= prev_week_start) & (df['ORDERDATE'] <= prev_week_end)]
        
        # 4. Calculate Key Metrics
        def get_metrics(data):
            if data.empty:
                return {"revenue": 0, "orders": 0, "customers": 0, "top_products": []}
            return {
                "revenue": data['SALES'].sum(),
                "orders": data['ORDERNUMBER'].nunique(),
                "customers": data['CUSTOMERNAME'].nunique(),
                "top_products": data.groupby('PRODUCTLINE')['SALES'].sum().nlargest(3).reset_index().to_dict('records')
            }
            
        cur_metrics = get_metrics(current_week_df)
        prev_metrics = get_metrics(prev_week_df)
        
        # 5. Calculate Growth Code used for prompt context
        revenue_growth = ((cur_metrics['revenue'] - prev_metrics['revenue']) / prev_metrics['revenue'] * 100) if prev_metrics['revenue'] > 0 else 0
        
        # 6. Construct Prompt
        prompt = f"""
        You are a Data Analyst writing a weekly executive brief for the VP of Sales.
        
        **Timeframe**: {current_week_start.date()} to {max_date.date()}
        
        **Current Week Performance**:
        - Total Revenue: ${cur_metrics['revenue']:,.2f} (WoW Growth: {revenue_growth:+.1f}%)
        - Total Orders: {cur_metrics['orders']}
        - Active Customers: {cur_metrics['customers']}
        
        **Top Performing Product Lines**:
        {chr(10).join([f"- {p['PRODUCTLINE']}: ${p['SALES']:,.2f}" for p in cur_metrics['top_products']])}
        
        **Previous Week Context**:
        - Revenue: ${prev_metrics['revenue']:,.2f}
        
        **Task**:
        Write a concise, professional executive summary (max 3-4 sentences). 
        - Highlight the key revenue achievement or trend.
        - Mention the top performing product category.
        - Provide a brief actionable recommendation based on the data.
        - Use bolding for key figures.
        - Do NOT simply list the stats again; synthesize them into a narrative.
        """
        
        return generate_gemini_response(prompt, api_key)
        
    except Exception as e:
        return f"Error generating report: {str(e)}"

def explain_anomalies_with_ai(anomalies, full_df, api_key):
    """
    Generates explanations for detected anomalies using Gemini.
    """
    if not api_key:
        return "Please provide an API Key to generate explanations."
    
    if anomalies.empty:
        return "No anomalies detected to explain."

    # Prepare context for the top 3 anomalies (by magnitude of deviation) to avoid token limits
    anomalies['deviation'] = abs(anomalies['SALES'] - anomalies['rolling_mean'])
    top_anomalies = anomalies.sort_values('deviation', ascending=False).head(3)
    
    explanation_context = ""
    for _, row in top_anomalies.iterrows():
        date = row['ORDERDATE']
        sales = row['SALES']
        type_ = row['anomaly_type']
        
        # Get context for that day (e.g., top products)
        day_data = full_df[full_df['ORDERDATE'].dt.date == date.date()]
        top_products = day_data.groupby('PRODUCTLINE')['SALES'].sum().nlargest(2).to_dict()
        
        explanation_context += f"- Date: {date.date()}, Type: {type_}, Sales: ${sales:,.0f} (vs Mean: ${row['rolling_mean']:,.0f}). Top Drivers: {top_products}\n"
        
    prompt = f"""
    You are a Data Detective. I have detected the following sales anomalies (spikes/drops) in our data.
    
    **Anomalies:**
    {explanation_context}
    
    **Task:**
    Provide a brief, bulleted explanation for EACH anomaly. 
    - Characterize the magnitude of the event.
    - Hypothesize why it happened based on the "Top Drivers" (product lines) provided.
    - Be concise and professional.
    - Escape any dollar signs with a backslash (\$).
    """
    
    return generate_gemini_response(prompt, api_key)

def assess_scenario_risk(scenario_input, api_key):
    """
    Uses AI to assess the realism and risk of a proposed scenario.
    """
    if not api_key:
        return "Please provide an API Key for risk assessment."
        
    prompt = f"""
    You are a Strategic Business Advisor. Evaluate the following hypothetical scenario for a wholesale distributor of classic car models.
    
    **Scenario Proposal:**
    - Target Segment: {scenario_input.get('segment', 'Overall Business')}
    - Proposed Price Change: {scenario_input['price_change']}%
    - Projected Volume Change: {scenario_input['volume_change']}%
    
    **Task:**
    1. Assess the realism. (e.g., usually a price HIKE leads to volume DROP. If they propose Price +10% AND Volume +10%, point out the risk of elasticity).
    2. Highlight 1-2 key risks (competitor response, customer churn).
    3. Provide a verdict: "Conservative", "Aggressive", or "Unrealistic".
    
    Keep it concise (max 3-4 bullet points). Escape dollar signs (\$).
    """
    
    return generate_gemini_response(prompt, api_key)

def get_segment_action_plan(segment_name, customer_count, avg_clv, api_key):
    """
    Generates a targeted action plan for a specific segment using AI.
    """
    if not api_key:
        return "Enter API Key for AI Strategy."
        
    prompt = f"""
    You are a Marketing Strategist.
    
    **Target Audience**: {segment_name}
    **Size**: {customer_count} customers
    **Avg Value**: ${avg_clv:,.0f}
    
    **Task**:
    1. Suggest ONE high-impact marketing action (e.g., specific email campaign, discount offer, or outreach).
    2. Write a catchy *Subject Line* for an email to this group.
    
    Keep it very brief (max 2 sentences for action, 1 line for subject). Escape dollar signs (\$).
    """
    
    return generate_gemini_response(prompt, api_key)

def get_ai_summary(metrics, trends, api_key):
    """
    Executive Dashboard Summary
    """
    context = f"""
    Analyze the following sales dashboard data and write a concise, professional executive summary (3-4 bullet points).
    Focus on Key Performance Indicators, Trends, and specific areas of growth or concern.
    
    Data:
    - Total Revenue: ${metrics['total_sales']:,.2f}
    - Total Orders: {metrics['total_orders']}
    - Active Customers: {metrics['active_customers']}
    - Average Order Value: ${metrics['avg_order_value']:,.2f}
    - Revenue Per Customer: ${metrics['rev_per_customer']:,.2f}
    - Month-Over-Month Growth: {metrics['mom_growth']:.2f}%
    
    Recent Monthly Revenue Trend (Last 6 Months): {[round(x, 0) for x in trends['total_sales'][-6:]]}
    """
    return generate_gemini_response(context, api_key)

def get_temporal_analysis(monthly_sales, api_key):
    """
    Seasonality and Trend Analysis
    """
    # Prepare simplified string of monthly data
    data_str = monthly_sales.to_string()
    
    prompt = f"""
    Act as a Sales Analyst. Analyze the following monthly sales data for seasonality and significant trends.
    Identify:
    1. Peak selling months (Seasonality).
    2. Any alarming low periods.
    3. The overall direction of the trend.
    
    Keep it concise (3 bullet points).
    
    Data:
    {data_str}
    """
    return generate_gemini_response(prompt, api_key)

def get_product_analysis(top_products, sales_by_cat, api_key):
    """
    Product Performance Analysis
    """
    top_prod_str = top_products.head(5).to_string()
    cat_str = sales_by_cat.to_string()
    
    prompt = f"""
    Analyze the product performance data.
    1. Which categories are driving the most revenue?
    2. Comment on the top performing products and potential inventory priorities.
    3. Suggest one action to boost lagging categories if any.
    
    Concise output (3-4 sentences).
    
    Top Products:
    {top_prod_str}
    
    Category Sales:
    {cat_str}
    """
    return generate_gemini_response(prompt, api_key)

def get_churn_analysis(churn_df, api_key):
    """
    Churn Risk Analysis
    """
    high_risk = churn_df[churn_df['RiskCategory'] == 'High Risk']
    risk_count = len(high_risk)
    total_count = len(churn_df)
    
    sample_risk = high_risk.head(5)[['CUSTOMERNAME', 'DaysSinceLast', 'ChurnRiskScore']].to_string()
    
    prompt = f"""
    Analyze the customer churn risk data.
    There are {risk_count} high-risk customers out of {total_count} total.
    
    1. Assess the severity of the churn risk.
    2. Based on the sample of high-risk customers provided, suggest a specific retention campaign (e.g., email re-engagement, discount).
    
    Sample High Risk Customers:
    {sample_risk}
    """
    return generate_gemini_response(prompt, api_key)

def answer_data_question(question, df, api_key):
    """
    Translates a natural language question into a pandas query, executes it,
    and returns a natural language answer.
    """
    genai.configure(api_key=api_key)
    
    # Prepare dataframe context
    schema_info = df.dtypes.to_string()
    columns_info = ', '.join(df.columns.tolist())
    sample_data = df.head(3).to_string()
    
    # Prompt to generate pandas query
    query_prompt = f"""You are a data analyst assistant. Given this sales dataframe:

COLUMNS: {columns_info}

SCHEMA:
{schema_info}

SAMPLE DATA:
{sample_data}

IMPORTANT SCHEMA NOTES:
- PRODUCTCODE = Individual product SKU/ID (use this for "product" queries)
- PRODUCTLINE = Product category/type (Classic Cars, Motorcycles, etc.)
- TERRITORY = Geographic region (EMEA, APAC, NA, Japan)
- CUSTOMERNAME = Individual customer name
- When asked about "products", use PRODUCTCODE unless specifically asked about "categories" or "product lines"

PANDAS INSTRUCTIONS:
- Generate executable pandas code using 'df'.
- For "top" or "best" queries, use .sort_values(ascending=False).head(n) on a Series or DataFrame.
- DO NOT call .sort_values() or .head() on scalar results (like the output of .sum(), .max(), or .count() if they return a single number).
- To get the name of the best category, use: df.groupby('PRODUCTLINE')['SALES'].sum().idxmax()
- To get the top categories with their sales, use: df.groupby('PRODUCTLINE')['SALES'].sum().sort_values(ascending=False).head(5)

User question: "{question}"

Generate a SINGLE valid pandas query that answers this question.
Return ONLY the executable Python code, no markdown, no explanations, no backticks, NO "Query:" prefix.
The output MUST be a single line of code that evaluates to the answer.
Use 'df' as the dataframe variable name.
Keep it simple and safe - only use pandas operations.

Examples:
- "best category by revenue": df.groupby('PRODUCTLINE')['SALES'].sum().idxmax()
- "top 5 territories": df.groupby('TERRITORY')['SALES'].sum().sort_values(ascending=False).head(5)
- "total sales 2004": df[df['YEAR_ID'] == 2004]['SALES'].sum()

Query:"""

    try:
        # Get query from AI
        generated_query = generate_gemini_response(query_prompt, api_key)
        
        # Clean query if it contains markdown or explanation
        if "```" in generated_query: # Use regex if more complex, but simple check first
             generated_query = re.sub(r'^```[a-zA-Z]*\n?', '', generated_query)
             generated_query = re.sub(r'\n?```$', '', generated_query)
        
        generated_query = generated_query.strip()
        
        # Validate the query (basic safety check)
        dangerous_patterns = ['import ', 'exec', 'eval', '__', 'open(', 'file', 'os.']
        if any(pattern in generated_query.lower() for pattern in dangerous_patterns):
            return "⚠️ The generated query contains potentially unsafe operations. Please try a different question."
        
        # Execute the query
        try:
            result = eval(generated_query, {"df": df, "pd": pd, "np": np})
            
            # Format the result for display
            if isinstance(result, (pd.Series, pd.DataFrame)):
                if len(result) == 0:
                    formatted_result = "No data found matching your criteria."
                elif isinstance(result, pd.Series) and len(result) == 1:
                    formatted_result = f"{result.iloc[0]}"
                elif isinstance(result, pd.DataFrame) and result.shape[0] <= 10:
                    formatted_result = result.to_string()
                else:
                    formatted_result = result.head(10).to_string() + f"\n\n(Showing top 10 of {len(result)} results)"
            else:
                formatted_result = str(result)
            
            # Generate natural language answer
            answer_prompt = f"""Based on this data query result, provide a clear, concise answer to the user's question.

User question: "{question}"

Query result: {formatted_result}

Provide a natural language answer (1-2 sentences). Be specific and include relevant numbers."""

            answer_response_text = generate_gemini_response(answer_prompt, api_key)
            return f"**Answer:** {answer_response_text}\n\n📊 **Data:**\n```\n{formatted_result}\n```"
                
        except Exception as exec_error:
            return f"⚠️ Could not execute the query. Error: {str(exec_error)}\n\nTry rephrasing your question or being more specific about what you want to know."
            
    except Exception as e:
        return f"⚠️ Error processing your question: {str(e)}\n\nPlease try again with a different question."

def generate_gemini_response(prompt, api_key):
    """
    Helper to send a prompt to Gemini with robust model fallback.
    """
    genai.configure(api_key=api_key)
    
    # Simplification: Creating the robust logic here again or importing it?
    # I'll paste the robust logic here to be self-contained in ai_service.
    
    try:
        working_models = []
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                working_models.append(m.name)
                
        # Priority: Flash > Pro 1.5 > Pro 1.0 > Legacy Pro
        priority_order = ['gemini-1.5-flash', 'gemini-1.5-pro', 'gemini-1.0-pro', 'gemini-pro']
        
        models_to_try = []
        for p in priority_order:
            for wm in working_models:
                if p in wm:
                   models_to_try.append(wm)
                   
        for wm in working_models:
            if wm not in models_to_try:
                models_to_try.append(wm)
                
        if not models_to_try:
             models_to_try = ['gemini-1.5-flash', 'gemini-1.5-pro']
        
        models_to_try = list(dict.fromkeys(models_to_try))
        
    except Exception:
        models_to_try = ['gemini-1.5-flash', 'gemini-1.5-pro']

    last_error = None
    
    for model_name in models_to_try:
        try:
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(prompt)
            return response.text.replace('$', '\$')
        except Exception as e:
            last_error = e
            continue
            
    return f"Error generation failed. Details: {str(last_error)}"
