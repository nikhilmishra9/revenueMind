import pandas as pd
import numpy as np
import datetime as dt
from prophet import Prophet

def calculate_top_performers(df, n=10):
    """
    Calculate top performing products.
    """
    product_stats = df.groupby(['PRODUCTCODE', 'PRODUCTLINE']).agg({
        'SALES': 'sum',
        'QUANTITYORDERED': 'sum',
        'ORDERNUMBER': 'nunique'
    }).reset_index()
    
    product_stats.rename(columns={'ORDERNUMBER': 'ORDERS_COUNT'}, inplace=True)
    
    total_sales = df['SALES'].sum()
    product_stats['REVENUE_SHARE'] = (product_stats['SALES'] / total_sales) * 100
    
    return product_stats.sort_values('SALES', ascending=False).head(n)

def calculate_seasonality(df):
    """
    Resample data by month to find temporal patterns.
    """
    temp_df = df.copy()
    temp_df.set_index('ORDERDATE', inplace=True)
    
    monthly_stats = temp_df.resample('M').agg({
        'SALES': 'sum',
        'ORDERNUMBER': 'nunique',
        'CUSTOMERNAME': 'nunique'
    }).rename(columns={
        'SALES': 'MONTHLY_REVENUE',
        'ORDERNUMBER': 'ORDER_VOLUME',
        'CUSTOMERNAME': 'ACTIVE_CUSTOMERS'
    })
    
    return monthly_stats

def calculate_rfm(df):
    """
    Calculate RFM segments for customers.
    """
    snapshot_date = df['ORDERDATE'].max() + dt.timedelta(days=1)
    
    rfm = df.groupby('CUSTOMERNAME').agg({
        'ORDERDATE': lambda x: (snapshot_date - x.max()).days,
        'ORDERNUMBER': 'nunique',
        'SALES': 'sum'
    })
    
    rfm.rename(columns={
        'ORDERDATE': 'Recency',
        'ORDERNUMBER': 'Frequency',
        'SALES': 'Monetary'
    }, inplace=True)
    
    r_labels = range(4, 0, -1)
    f_labels = range(1, 5)
    m_labels = range(1, 5)
    
    r_quartiles = pd.qcut(rfm['Recency'], q=4, labels=r_labels)
    f_quartiles = pd.qcut(rfm['Frequency'].rank(method='first'), q=4, labels=f_labels)
    m_quartiles = pd.qcut(rfm['Monetary'], q=4, labels=m_labels)
    
    rfm = rfm.assign(R=r_quartiles.values, F=f_quartiles.values, M=m_quartiles.values)
    
    def join_rfm(x): 
        return str(int(x['R'])) + str(int(x['F'])) + str(int(x['M']))

    rfm['RFM_Segment'] = rfm.apply(join_rfm, axis=1)
    rfm['RFM_Score'] = rfm[['R', 'F', 'M']].sum(axis=1)
    
    def segment_customer(score):
        if score >= 11:
            return 'VIP'
        elif score >= 9:
            return 'Loyal'
        elif score >= 6:
            return 'Potential/Active'
        else:
            return 'At Risk'
            
    rfm['Customer_Segment'] = rfm['RFM_Score'].apply(segment_customer)
    
    return rfm

def identify_opportunity_segments(df):
    """
    Identifies key customer segments for targeted action based on RFM rules.
    """
    rfm = calculate_rfm(df)
    
    monetary_75 = rfm['Monetary'].quantile(0.75)
    recency_75 = rfm['Recency'].quantile(0.75) 
    at_risk_vip = rfm[(rfm['Monetary'] >= monetary_75) & (rfm['Recency'] >= recency_75)]
    
    freq_75 = rfm['Frequency'].quantile(0.75)
    monetary_50 = rfm['Monetary'].quantile(0.50)
    loyal_low_spenders = rfm[(rfm['Frequency'] >= freq_75) & (rfm['Monetary'] <= monetary_50)]
    
    recency_25 = rfm['Recency'].quantile(0.25)
    new_active = rfm[(rfm['Frequency'] <= 2) & (rfm['Recency'] <= recency_25)]
    
    return {
        "At-Risk VIPs": at_risk_vip.reset_index(),
        "Loyal Low Spenders": loyal_low_spenders.reset_index(),
        "New Potential": new_active.reset_index()
    }

def calculate_pricing_metrics(df):
    """
    Calculate pricing metrics including discount percentage.
    """
    df_pricing = df.copy()
    df_pricing['DISCOUNT_PERCENT'] = (df_pricing['MSRP'] - df_pricing['PRICEEACH']) / df_pricing['MSRP'] * 100
    return df_pricing

def calculate_cohort_retention(df):
    """
    Calculate Cohort Retention.
    """
    df_cohort = df.copy()
    df_cohort['OrderPeriod'] = df_cohort['ORDERDATE'].dt.to_period('M')
    df_cohort['CohortGroup'] = df_cohort.groupby('CUSTOMERNAME')['ORDERDATE'].transform('min').dt.to_period('M')
    
    cohort_data = df_cohort.groupby(['CohortGroup', 'OrderPeriod']).agg(n_customers=('CUSTOMERNAME', 'nunique')).reset_index()
    cohort_data['CohortPeriod'] = (cohort_data.OrderPeriod - cohort_data.CohortGroup).apply(lambda x: x.n)
    
    cohort_pivot = cohort_data.pivot_table(index='CohortGroup', columns='CohortPeriod', values='n_customers')
    cohort_size = cohort_pivot.iloc[:, 0]
    retention_matrix = cohort_pivot.divide(cohort_size, axis=0)
    retention_matrix.index = retention_matrix.index.strftime('%Y-%m')
    
    return retention_matrix

def detect_sales_anomalies(df):
    """
    Detects daily sales anomalies.
    """
    daily_sales = df.set_index('ORDERDATE').resample('D')['SALES'].sum().reset_index()
    daily_sales = daily_sales[daily_sales['SALES'] > 0]
    
    window = 30
    daily_sales['rolling_mean'] = daily_sales['SALES'].rolling(window=window, min_periods=7).mean()
    daily_sales['rolling_std'] = daily_sales['SALES'].rolling(window=window, min_periods=7).std()
    
    threshold = 2
    daily_sales['upper_bound'] = daily_sales['rolling_mean'] + (threshold * daily_sales['rolling_std'])
    daily_sales['lower_bound'] = daily_sales['rolling_mean'] - (threshold * daily_sales['rolling_std'])
    
    daily_sales['is_anomaly'] = (daily_sales['SALES'] > daily_sales['upper_bound']) | (daily_sales['SALES'] < daily_sales['lower_bound'])
    daily_sales['anomaly_type'] = np.where(daily_sales['SALES'] > daily_sales['upper_bound'], 'Spike', 
                                           np.where(daily_sales['SALES'] < daily_sales['lower_bound'], 'Drop', 'Normal'))
    
    return daily_sales

def simulate_revenue_scenario(base_revenue, price_change_pct, vol_change_pct):
    """
    Calculates the impact of price and volume changes on revenue.
    """
    price_effect_val = base_revenue * (price_change_pct / 100)
    vol_effect_val = base_revenue * (vol_change_pct / 100)
    interaction_val = base_revenue * (price_change_pct / 100) * (vol_change_pct / 100)
    
    new_revenue = base_revenue + price_effect_val + vol_effect_val + interaction_val
    
    return {
        "base_revenue": base_revenue,
        "price_effect": price_effect_val,
        "volume_effect": vol_effect_val,
        "interaction_effect": interaction_val,
        "new_revenue": new_revenue
    }

def predict_sales(df, months_ahead=6):
    """
    Predicts future sales using Facebook Prophet.
    """
    monthly_sales = df.set_index('ORDERDATE').resample('M')['SALES'].sum().reset_index()
    prophet_df = monthly_sales.rename(columns={'ORDERDATE': 'ds', 'SALES': 'y'})
    
    model = Prophet(weekly_seasonality=False, daily_seasonality=False)
    model.add_seasonality(name='monthly', period=30.5, fourier_order=5)
    model.fit(prophet_df)
    
    future = model.make_future_dataframe(periods=months_ahead, freq='M')
    forecast = model.predict(future)
    
    last_hist_date = prophet_df['ds'].max()
    forecast['type'] = forecast['ds'].apply(lambda x: 'History' if x <= last_hist_date else 'Forecast')
    
    result = forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper', 'type']]
    return result

def calculate_summary_metrics(df):
    """
    Calculate high-level metrics and monthly trends.
    """
    total_sales = df['SALES'].sum()
    total_orders = df['ORDERNUMBER'].nunique()
    active_customers = df['CUSTOMERNAME'].nunique()
    
    avg_order_value = total_sales / total_orders if total_orders > 0 else 0
    rev_per_customer = total_sales / active_customers if active_customers > 0 else 0
    
    monthly = df.set_index('ORDERDATE').resample('M').agg({
        'SALES': 'sum',
        'ORDERNUMBER': 'nunique',
        'CUSTOMERNAME': 'nunique'
    })
    
    monthly['AOV'] = monthly['SALES'] / monthly['ORDERNUMBER']
    monthly['RevPerCust'] = monthly['SALES'] / monthly['CUSTOMERNAME']
    monthly.fillna(0, inplace=True)
    monthly['Growth'] = monthly['SALES'].pct_change().fillna(0) * 100
    
    mom_growth = monthly['Growth'].iloc[-1] if len(monthly) > 0 else 0
    
    trends = {
        'total_sales': monthly['SALES'].tolist(),
        'total_orders': monthly['ORDERNUMBER'].tolist(),
        'active_customers': monthly['CUSTOMERNAME'].tolist(),
        'avg_order_value': monthly['AOV'].tolist(),
        'rev_per_customer': monthly['RevPerCust'].tolist(),
        'mom_growth': monthly['Growth'].tolist()
    }
    
    metrics = {
        'total_sales': total_sales,
        'total_orders': total_orders,
        'avg_order_value': avg_order_value,
        'active_customers': active_customers,
        'rev_per_customer': rev_per_customer,
        'mom_growth': mom_growth
    }
    return metrics, trends

def predict_churn(df):
    """
    Predict Customer Churn Risk.
    """
    snapshot_date = df['ORDERDATE'].max() + dt.timedelta(days=1)
    
    customer_history = df.sort_values(['CUSTOMERNAME', 'ORDERDATE'])
    customer_history['PrevOrderDate'] = customer_history.groupby('CUSTOMERNAME')['ORDERDATE'].shift(1)
    customer_history['DaysBetween'] = (customer_history['ORDERDATE'] - customer_history['PrevOrderDate']).dt.days
    
    avg_between = customer_history.groupby('CUSTOMERNAME')['DaysBetween'].mean().reset_index()
    avg_between.rename(columns={'DaysBetween': 'AvgDaysBetween'}, inplace=True)
    
    recency = df.groupby('CUSTOMERNAME')['ORDERDATE'].max().reset_index()
    recency['DaysSinceLast'] = (snapshot_date - recency['ORDERDATE']).dt.days
    
    churn_df = recency.merge(avg_between, on='CUSTOMERNAME', how='left')
    global_avg_between = churn_df['AvgDaysBetween'].median()
    churn_df['AvgDaysBetween'].fillna(global_avg_between, inplace=True)
    
    churn_df['ChurnRiskScore'] = churn_df['DaysSinceLast'] / churn_df['AvgDaysBetween']
    
    def churn_label(score):
        if score > 3: return 'High Risk'
        elif score > 1.5: return 'Medium Risk'
        else: return 'Low Risk'
        
    churn_df['RiskCategory'] = churn_df['ChurnRiskScore'].apply(churn_label)
    return churn_df

def calculate_clv(df):
    """
    Calculate Customer Lifetime Value (Historical + Projected).
    """
    clv = df.groupby('CUSTOMERNAME').agg({
        'SALES': 'sum',
        'ORDERDATE': ['min', 'max', 'nunique']
    }).reset_index()
    
    clv.columns = ['CUSTOMERNAME', 'Historical_Revenue', 'First_Order', 'Last_Order', 'Order_Count']
    clv['Tenure_Months'] = ((clv['Last_Order'] - clv['First_Order']).dt.days / 30).clip(lower=1)
    clv['Avg_Monthly_revenue'] = clv['Historical_Revenue'] / clv['Tenure_Months']
    clv['Projected_Revenue_12M'] = clv['Avg_Monthly_revenue'] * 12
    clv['Total_CLV'] = clv['Historical_Revenue'] + clv['Projected_Revenue_12M']
    
    return clv.sort_values('Total_CLV', ascending=False)

def calculate_product_velocity(df):
    """
    Calculate Product Demand Velocity.
    """
    total_months = ((df['ORDERDATE'].max() - df['ORDERDATE'].min()).days / 30) or 1
    
    velocity = df.groupby(['PRODUCTCODE', 'PRODUCTLINE']).agg({
        'QUANTITYORDERED': 'sum',
        'SALES': 'sum'
    }).reset_index()
    
    velocity['Avg_Qty_Per_Month'] = velocity['QUANTITYORDERED'] / total_months
    velocity['Avg_Revenue_Per_Month'] = velocity['SALES'] / total_months
    
    return velocity.sort_values('Avg_Qty_Per_Month', ascending=False)

def calculate_territory_performance(df):
    """
    Analyze performance by Territory.
    """
    terr = df.groupby('TERRITORY').agg({
        'SALES': 'sum',
        'ORDERNUMBER': 'nunique',
        'CUSTOMERNAME': 'nunique'
    }).reset_index()
    
    terr.rename(columns={'SALES': 'Total_Revenue', 'ORDERNUMBER': 'Order_Count', 'CUSTOMERNAME': 'Active_Customers'}, inplace=True)
    return terr

def get_monthly_breakdown(df):
    """
    Get detailed monthly statistics.
    """
    df['YearMonth'] = df['ORDERDATE'].dt.to_period('M')
    
    monthly_category = df.groupby(['YearMonth', 'PRODUCTLINE'])['SALES'].sum().reset_index()
    monthly_category['YearMonth'] = monthly_category['YearMonth'].astype(str)
    
    monthly_products = df.groupby(['YearMonth', 'PRODUCTCODE'])['SALES'].sum().reset_index()
    monthly_products = monthly_products.sort_values(['YearMonth', 'SALES'], ascending=[True, False])
    
    top_products = monthly_products.groupby('YearMonth').head(1).reset_index(drop=True)
    top_products['YearMonth'] = top_products['YearMonth'].astype(str)
    top_products.rename(columns={'SALES': 'Top_Product_Revenue', 'PRODUCTCODE': 'Top_Product_Code'}, inplace=True)
    
    monthly_summary = df.groupby('YearMonth')['SALES'].sum().reset_index()
    monthly_summary['YearMonth'] = monthly_summary['YearMonth'].astype(str)
    monthly_summary['MoM Growth'] = monthly_summary['SALES'].pct_change().fillna(0) * 100
    
    detailed_stats = monthly_summary.merge(top_products, on='YearMonth', how='left')
    
    return monthly_category, detailed_stats

def calculate_market_basket(df, min_support=0.01):
    """
    Simple Market Basket Analysis.
    """
    df_basket = df[['ORDERNUMBER', 'PRODUCTCODE']].drop_duplicates()
    df_pairs = df_basket.merge(df_basket, on='ORDERNUMBER', suffixes=('_A', '_B'))
    df_pairs = df_pairs[df_pairs['PRODUCTCODE_A'] < df_pairs['PRODUCTCODE_B']]
    
    pair_counts = df_pairs.groupby(['PRODUCTCODE_A', 'PRODUCTCODE_B']).size().reset_index(name='Frequency')
    total_orders = df['ORDERNUMBER'].nunique()
    pair_counts['Support'] = pair_counts['Frequency'] / total_orders
    
    return pair_counts.sort_values('Frequency', ascending=False).head(50)

def calculate_pareto(df, dimension='PRODUCTCODE'):
    """
    Calculate Pareto Principle metrics (80/20 rule).
    """
    data = df.groupby(dimension)['SALES'].sum().reset_index().sort_values('SALES', ascending=False)
    data['Cumulative_Sales'] = data['SALES'].cumsum()
    data['Cumulative_Percentage'] = 100 * data['Cumulative_Sales'] / data['SALES'].sum()
    return data

def analyze_deal_size(df):
    """
    Analyze sales by Deal Size.
    """
    return df.groupby(['DEALSIZE', 'YEAR_ID'])['SALES'].sum().reset_index()
