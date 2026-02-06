import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

def plot_sales_trend(monthly_data):
    """
    Plot monthly revenue trend.
    """
    fig = px.line(monthly_data, y='MONTHLY_REVENUE', title='Monthly Revenue Trend')
    fig.update_layout(xaxis_title='Date', yaxis_title='Revenue ($)')
    return fig

def plot_sales_by_category(df):
    """
    Plot sales dist by product line.
    """
    cat_sales = df.groupby('PRODUCTLINE')['SALES'].sum().reset_index()
    fig = px.pie(cat_sales, values='SALES', names='PRODUCTLINE', title='Sales by Product Line', hole=0.4)
    return fig

def plot_rfm_scatter(rfm_data):
    """
    Scatter plot of Recency vs Frequency colored by Segment.
    """
    fig = px.scatter(rfm_data, x='Recency', y='Frequency', 
                     color='Customer_Segment', size='Monetary',
                     hover_data=['Customer_Segment', 'Monetary'],
                     title='RFM Segments: Recency vs Frequency')
    return fig

def plot_rfm_distribution(rfm_data):
    """
    Bar chart of Customer Count per Segment.
    """
    seg_counts = rfm_data['Customer_Segment'].value_counts().reset_index()
    seg_counts.columns = ['Segment', 'Customer Count']
    
    fig = px.bar(seg_counts, x='Segment', y='Customer Count', color='Segment', title='Customer Segments Distribution')
    return fig

def plot_top_products(top_products_data):
    """
    Bar chart for top products.
    """
    fig = px.bar(top_products_data, x='SALES', y='PRODUCTCODE', orientation='h', 
                 text='SALES', title='Top 10 Products by Revenue')
    fig.update_traces(texttemplate='%{text:.2s}', textposition='outside')
    fig.update_layout(yaxis={'categoryorder':'total ascending'})
    return fig

def plot_geography(df):
    """
    Choropleth map of sales by country.
    """
    country_sales = df.groupby('COUNTRY')['SALES'].sum().reset_index()
    
    # We might need ISO codes for proper Choropleth, 
    # but basic country names often work with 'locationmode="country names"'
    fig = px.choropleth(country_sales, locations='COUNTRY', locationmode='country names',
                        color='SALES', hover_name='COUNTRY',
                        color_continuous_scale=px.colors.sequential.Plasma,
                        title='Global Sales Distribution')
    return fig

def plot_pricing_distribution(df):
    """
    Histogram of discount percentages.
    """
    fig = px.histogram(df, x='DISCOUNT_PERCENT', nbins=50, title='Distribution of Discounts',
                       labels={'DISCOUNT_PERCENT': 'Discount %'})
    return fig

def plot_cohort_retention(retention_matrix):
    """
    Heatmap of Cohort Retention.
    """
    fig = px.imshow(retention_matrix, 
                    labels=dict(x="Months Since First Order", y="Cohort Group", color="Retention Ratio"),
                    x=retention_matrix.columns,
                    y=retention_matrix.index,
                    title="Customer Retention by Cohort",
                    color_continuous_scale='Blues')
    return fig

def plot_market_basket(basket_df):
    """
    Heatmap of Product Associations (Top 50 pairs).
    """
    # Create pivot for heatmap
    pivot_basket = basket_df.pivot(index='PRODUCTCODE_A', columns='PRODUCTCODE_B', values='Frequency')
    
    fig = px.imshow(pivot_basket, 
                    title="Market Basket Analysis (Top Associated Products)",
                    labels=dict(x="Product B", y="Product A", color="Frequency"))
    return fig

def plot_pareto(pareto_df, dimension_name='Product'):
    """
    Pareto Chart: Bar for Sales, Line for Cumulative %.
    """
    fig = go.Figure()

    # Bar chart for Sales
    fig.add_trace(go.Bar(
        x=pareto_df.iloc[:20][pareto_df.columns[0]], 
        y=pareto_df.iloc[:20]['SALES'],
        name='Sales',
        marker_color='rgb(55, 83, 109)'
    ))

    # Line chart for Cumulative %
    fig.add_trace(go.Scatter(
        x=pareto_df.iloc[:20][pareto_df.columns[0]],
        y=pareto_df.iloc[:20]['Cumulative_Percentage'],
        name='Cumulative %',
        yaxis='y2',
        mode='lines+markers',
        marker_color='rgb(26, 118, 255)'
    ))

    fig.update_layout(
        title=f'Pareto Analysis: Top {dimension_name}s',
        xaxis_title=dimension_name,
        yaxis=dict(title='Sales'),
        yaxis2=dict(title='Cumulative %', overlaying='y', side='right', range=[0, 110]),
        legend=dict(x=0.8, y=0.95)
    )
    return fig

def plot_deal_size_distribution(deal_stats):
    """
    Sunburst of Sales by Year -> Deal Size.
    """
    fig = px.sunburst(deal_stats, path=['YEAR_ID', 'DEALSIZE'], values='SALES',
                      title="Sales Distribution by Year and Deal Size")
    return fig

def plot_forecast(forecast_df):
    """
    Line chart for Sales Forecast with Confidence Intervals (Prophet).
    Expects cols: ds, yhat, yhat_lower, yhat_upper, type
    """
    fig = go.Figure()

    # 1. Confidence Interval (Background)
    # We only plot bands for the Forecast part usually, or both. Let's do both for continuity.
    fig.add_trace(go.Scatter(
        x=pd.concat([forecast_df['ds'], forecast_df['ds'][::-1]]),
        y=pd.concat([forecast_df['yhat_upper'], forecast_df['yhat_lower'][::-1]]),
        fill='toself',
        fillcolor='rgba(0,100,80,0.2)',
        line=dict(color='rgba(255,255,255,0)'),
        hoverinfo="skip",
        showlegend=False,
        name='Confidence Interval'
    ))

    # 2. Historical Fitted Values
    history = forecast_df[forecast_df['type'] == 'History']
    fig.add_trace(go.Scatter(
        x=history['ds'],
        y=history['yhat'],
        mode='lines',
        name='Historical Trend',
        line=dict(color='rgb(31, 119, 180)')
    ))

    # 3. Forecast Values
    future = forecast_df[forecast_df['type'] == 'Forecast']
    fig.add_trace(go.Scatter(
        x=future['ds'],
        y=future['yhat'],
        mode='lines',
        name='Forecast',
        line=dict(color='rgb(255, 127, 14)', dash='dash')
    ))

    fig.update_layout(
        title="Sales Forecast with Confidence Intervals (Prophet)",
        xaxis_title="Date",
        yaxis_title="Sales ($)",
        hovermode="x unified"
    )
    return fig

def plot_churn_risk(churn_df):
    """
    Histogram of Churn Risk Scores & Pie of Categories.
    """
    # Pie chart for risk categories
    cat_counts = churn_df['RiskCategory'].value_counts().reset_index()
    cat_counts.columns = ['RiskCategory', 'Count']
    
    fig = px.pie(cat_counts, values='Count', names='RiskCategory', 
                 title="Customer Churn Risk Distribution",
                 color='RiskCategory',
                 color_discrete_map={'High Risk': 'red', 'Medium Risk': 'orange', 'Low Risk': 'green'},
                 hole=0.4)
    return fig

def plot_clv_distribution(clv_df):
    """
    Histogram of Customer Lifetime Value.
    """
    fig = px.histogram(clv_df, x='Total_CLV', nbins=50, 
                       title="Distribution of Customer Lifetime Value (Historical + Projected)",
                       labels={'Total_CLV': 'Lifetime Value ($)'})
    return fig

def plot_product_velocity(velocity_df):
    """
    Scatter plot of Avg Qty/Month vs Revenue/Month.
    """
    fig = px.scatter(velocity_df, x='Avg_Qty_Per_Month', y='Avg_Revenue_Per_Month',
                     size='Avg_Revenue_Per_Month', color='PRODUCTLINE',
                     hover_name='PRODUCTCODE',
                     title="Product Demand Velocity: Quantity vs Revenue",
                     labels={'Avg_Qty_Per_Month': 'Avg Quantity Sold / Month',
                             'Avg_Revenue_Per_Month': 'Avg Revenue / Month'})
    return fig

def plot_territory_performance(terr_df):
    """
    Bar chart of Revenue by Territory.
    """
    fig = px.bar(terr_df, x='TERRITORY', y='Total_Revenue',
                 color='Total_Revenue',
                 title="Performance by Territory",
                 labels={'Total_Revenue': 'Revenue ($)'})
    return fig

def plot_sparkline(data):
    """
    Create a sparkline chart (minimal line chart).
    """
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        y=data,
        mode='lines',
        fill='tozeroy',
        line=dict(color='#2E86C1', width=2),
        fillcolor='rgba(46, 134, 193, 0.2)'
    ))
    
    fig.update_layout(
        xaxis=dict(visible=False, fixedrange=True),
        yaxis=dict(visible=False, fixedrange=True),
        margin=dict(l=0, r=0, t=0, b=0),
        height=50,
        showlegend=False,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )
    
    return fig

def plot_monthly_breakdown(monthly_category):
    """
    Stacked Bar Chart of Sales by Product Line over Time.
    """
    fig = px.bar(monthly_category, x='YearMonth', y='SALES', color='PRODUCTLINE',
                 title="Monthly Sales Breakdown by Product Line",
                 labels={'SALES': 'Revenue ($)', 'YearMonth': 'Month'},
                 barmode='stack')
    
    return fig
    return fig

def plot_anomalies(anomaly_df):
    """
    Plot Daily Sales with Anomalies highlighted.
    """
    fig = go.Figure()

    # 1. Actual Sales Line
    fig.add_trace(go.Scatter(
        x=anomaly_df['ORDERDATE'], 
        y=anomaly_df['SALES'],
        mode='lines',
        name='Daily Sales',
        line=dict(color='blue', width=1),
        opacity=0.6
    ))
    
    # 2. Rolling Mean (Trend)
    fig.add_trace(go.Scatter(
        x=anomaly_df['ORDERDATE'], 
        y=anomaly_df['rolling_mean'],
        mode='lines',
        name='30-Day Trend',
        line=dict(color='grey', dash='dash'),
        opacity=0.7
    ))

    # 3. Anomalies (Spikes)
    spikes = anomaly_df[anomaly_df['anomaly_type'] == 'Spike']
    fig.add_trace(go.Scatter(
        x=spikes['ORDERDATE'],
        y=spikes['SALES'],
        mode='markers',
        name='Spike Anomaly',
        marker=dict(color='red', size=8, symbol='circle'),
        text=spikes.apply(lambda row: f"Sales: ${row['SALES']:,.0f}<br>Threshold: ${row['upper_bound']:,.0f}", axis=1),
        hoverinfo='text+x'
    ))

    # 4. Anomalies (Drops)
    drops = anomaly_df[anomaly_df['anomaly_type'] == 'Drop']
    fig.add_trace(go.Scatter(
        x=drops['ORDERDATE'],
        y=drops['SALES'],
        mode='markers',
        name='Drop Anomaly',
        marker=dict(color='orange', size=8, symbol='x'),
        text=drops.apply(lambda row: f"Sales: ${row['SALES']:,.0f}<br>Threshold: ${row['lower_bound']:,.0f}", axis=1),
        hoverinfo='text+x'
    ))

    fig.update_layout(
        title="Daily Sales Anomalies (vs 30-Day Rolling stats)",
        xaxis_title="Date",
        yaxis_title="Sales ($)",
        hovermode="x unified"
    )
    return fig

def plot_scenario_waterfall(sim_results):
    """
    Waterfall chart for What-If Scenario.
    """
    fig = go.Figure(go.Waterfall(
        name = "Revenue Impact",
        orientation = "v",
        measure = ["relative", "relative", "relative", "relative", "total"],
        x = ["Base Revenue", "Price Effect", "Volume Effect", "Interaction", "Projected Revenue"],
        textposition = "outside",
        text = [f"${v/1000:,.1f}k" for v in [
            sim_results['base_revenue'], 
            sim_results['price_effect'], 
            sim_results['volume_effect'], 
            sim_results['interaction_effect'], 
            sim_results['new_revenue']
        ]],
        y = [
            sim_results['base_revenue'], 
            sim_results['price_effect'], 
            sim_results['volume_effect'], 
            sim_results['interaction_effect'], 
            0 # The 'total' bar is calculated automatically
        ],
        connector = {"line":{"color":"rgb(63, 63, 63)"}},
    ))

    fig.update_layout(
        title = "Revenue Impact Analysis",
        showlegend = False
    )
    return fig
