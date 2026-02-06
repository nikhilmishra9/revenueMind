# 🧠 RevenueMind | AI Sales Analytics Dashboard

**RevenueMind** is a professional, AI-powered interactive data analytics dashboard built with **Streamlit**, **Plotly**, and **Google Gemini**. This application provides comprehensive insights into sales performance, customer behavior, product trends, and predictive analytics—all enhanced with natural language AI summaries to help stakeholders make faster, data-driven decisions.

---

## 🚀 Overview

The **RevenueMind Dashboard** transforms raw sales data into actionable intelligence through:

- **15+ Interactive Visualizations**: From temporal trends to geographic heatmaps
- **Predictive Analytics**: Churn risk scoring, CLV estimation, and sales forecasting
- **AI-Powered Insights**: Context-aware natural language summaries powered by Google Gemini
- **Modular Navigation**: Sidebar-based page system for focused analysis
- **Real-time Metrics**: Live KPI calculations with sparkline trend indicators

---

## � Key Features

### 1. 📈 **Summary Metrics** (Executive Dashboard)
The landing page provides an at-a-glance view of business health through key performance indicators:
- **Financial Performance Metrics**: Total Revenue, Average Order Value (AOV), MoM Growth.
- **Customer Health Metrics**: Active Customers, Total Orders, Revenue per Customer.
Each metric includes a **sparkline visualization** for instant trend identification.
**🤖 AI Feature**: Click **"✨ Describe"** for an executive summary of business trajectory and key insights.

### 2. � **Temporal Patterns** (Seasonality & Trends)
- **Monthly Sales Trend Chart**: Visualizes revenue progression to spot peaks (e.g., Nov/Dec seasonality).
- **Monthly Deep Dive**: Stacked bar charts and detailed tables showing product line contributions.
**🤖 AI Feature**: Detects seasonal patterns, peak months, and alarming dips automatically.

### 3. �️ **Product & Category Analysis**
- **Sales by Category**: Revenue distribution across product lines.
- **Top Performing Products**: Ranked list of bestsellers to optimize inventory.
**🤖 AI Feature**: Recommends inventory priorities and strategies for underperforming categories.

### 4. ⭐ **RFM Segmentation** (Customer Classification)
Segments customers using **Recency, Frequency, Monetary (RFM)**:
- **VIP**: Top tier, high spenders.
- **Loyal**: Consistent frequent buyers.
- **At Risk**: Disengaged customers.
Includes interactive scatter plots and distribution charts.

### 5. ⚠️ **Churn Prediction** (Risk Scoring)
Identifies customers at risk of leaving:
- **Risk Score** = `Days Since Last Order` / `Avg Days Between Orders`.
- Scores > 3.0 indicate **High Risk**.
**🤖 AI Feature**: Suggests specific retention campaigns (e.g., re-engagement emails) for high-risk accounts.

### 6. 💎 **Customer Lifetime Value (CLV)**
- **CLV Calculation**: Historical purchase patterns + 12-month projections.
- **Top Customers Table**: Ranked list enabling focused account management.

### 7. 🚀 **Product Demand Velocity**
- **Velocity Metric**: Avg quantity sold per month.
- **Scatter Plot**: Maps Revenue vs. Velocity to find "Fast Movers" and "Slow Movers".

### 8. 🗺️ **Territory Performance**
- **Geographic Analysis**: Revenue and order volume by region (EMEA, APAC, NA).

### 9. 💰 **Pricing & Margins**
- **Price Distribution**: Visualizes spread of unit prices and discount impact.

### 10. 👥 **Cohort Retention Analysis**
- **Retention Matrix**: Heatmap showing customer return rates by acquisition cohort.

### 11. 🧺 **Market Basket Analysis**
- **Co-purchase Analysis**: Finds frequently bought together products (e.g., "Classic Cars" + "Vintage Cars").

### 12. 📏 **Deal Size Analysis**
- **Segmentation**: Breaks down orders into Small, Medium, and Large deal sizes.

### 13. ⚖️ **Pareto Principle (80/20 Analysis)**
- **Validation**: Shows if 20% of products/customers drive 80% of revenue.

### 14. 🔮 **Sales Forecasting**
- **Prophet Model**: Predicts sales for the next 6-12 months.
- **Confidence Intervals**: Visualizes forecast uncertainty range.

### 15. 📝 **Automated Weekly Reports**
- **One-Click Brief**: AI synthesizes the last 7 days of performance into an executive report.

### 16. 🔎 **Anomaly Detection**
- **Statistical Outliers**: Flags days where sales deviate >2 Std Dev from the rolling mean.
- **AI Explanation**: Explains *why* the anomaly occurred (e.g., "Spike driven by large order from Client X").

### 17. 🎲 **What-If Simulator**
- **Scenario Planning**: Adjust Price/Volume sliders to model future revenue.
- **Waterfall Chart**: Visualizes the impact of changes.
- **AI Risk Assessment**: Evaluates the realism of your strategy (e.g., "A 20% price hike is risky").

### 18. 🎯 **Smart Recommendations**
- **Actionable Segments**: Automatically identifies "At-Risk VIPs", "Loyal Low Spenders", and "New Potential".
- **AI Strategy**: Generates specific marketing actions and email subject lines for each group.

---

## 🤖 AI Integration (Google Gemini)

RevenueMind embeds AI deeply into the workflow:
1.  **Context-Aware**: The AI knows which page you are on (Forecasting vs. Churn) and adjusts its analysis.
2.  **Ask Data**: A floating chat interface that translates natural language (e.g., "Best selling product in 2024?") into pandas queries.
3.  **Robust Fallback**: Automatically switches between `gemini-1.5-flash` and `pro` models for reliability.

---

## 🏗️ Project Structure

The project follows a scalable, modular architecture:

```text
SalesAnalysis/
├── main.py                     # 🟢 Application Entry Point
├── pyproject.toml              # 🔧 Project Config
├── requirements.txt            # 📦 Dependencies
├── data/                       # 💾 Data
│   └── sales_data_sample.csv
├── assets/                     # 🖼️ Assets
│   └── logo.png               # RevenueMind Logo
├── src/                        # 🧠 Source Code
│   ├── components/             # 🧱 UI Components (Sidebar, Chat)
│   ├── pages/                  # 📄 Page Modules (Summary, Forecasting, etc.)
│   ├── services/               # ⚙️ Backend Services (Data, AI, Analytics)
│   └── visualization/          # 📊 Plotly Charts
└── tests/                      # 🧪 Test Suite
    ├── test_analytics.py       # Business Logic Tests
    └── test_ai.py              # AI Safety Tests
```

---

## ⚙️ Installation & Setup

### Prerequisites
- Python 3.10+
- Google Gemini API Key

### 1. Installation
```bash
git clone https://github.com/nikhilmishra9/revenueMind.git
cd revenueMind
pip install -r requirements.txt
```

### 2. Run Application
```bash
streamlit run main.py
```

### 3. Run Tests
```bash
python -m pytest
```

---
**RevenueMind** — *Empowering decisions with Data & AI.*
