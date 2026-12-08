Executive Retail BI Dashboard
An interactive Business Intelligence dashboard built with Python, Streamlit, Pandas, and Plotly. The project analyzes customer shopping transactions across shopping malls in Istanbul, providing insights into sales performance, customer behavior, and product categories.

1. Project Overview
This project aims to transform retail transaction data into an interactive BI dashboard that helps users explore business performance, identify trends, compare shopping malls, and understand customer purchasing behavior.

2. Dataset
The project uses the Customer Shopping Dataset, containing customer transaction records from shopping malls in Istanbul.

• Dataset file: data/customer_shopping_data.csv
• The CSV file is included in this repository.
• Data is loaded using a relative file path.
• Streamlit’s @st.cache_data decorator is used to cache the dataset loading process.

3. Dashboard Features
Interactive Sidebar Filters

The dashboard includes five interactive filters:

• Date Range
• Shopping Mall
• Product Category
• Payment Method
• Customer Gender

The dashboard also handles empty filter results with an appropriate warning message.

KPI Metrics

Five KPI cards provide an overview of business performance:

1. Total Revenue
2. Total Orders
3. Average Order Value
4. Units Sold
5. Unique Customers

Where comparison data is available, KPI changes are compared with the previous equal-length period.

Interactive Visualizations

The dashboard provides interactive Plotly charts covering:

• Monthly Revenue and Orders Trend
• Product Category Performance
• Payment Method Distribution
• Shopping Mall and Category Comparison
• Customer Segment Relationships
• Interactive Drill-down Analysis

Automated Business Insights

The dashboard generates insights based on the selected filters, including:

• Leading shopping mall
• Top-performing product category
• Lowest-performing shopping mall
• Lowest-revenue month

Additional Features

• Shopping mall performance scorecard.
• Filtered data export through CSV download.
• Custom Streamlit theme.
• Cached dataset loading.

4. Revenue Calculation
The dashboard uses the dataset’s price column as the transaction revenue and does not multiply it by quantity again. This calculation follows the current project data interpretation to avoid potentially double-counting transaction values.

5. Technologies Used
• Python
• Streamlit
• Pandas
• NumPy
• Plotly
• Statsmodels

6. Project Structure
BIDM-Assignment-3/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── .streamlit/
│   └── config.toml
│
├── data/
│   └── customer_shopping_data.csv
│
└── screenshots/
    └── dashboard-overview.png
7. Installation and Local Setup
Requirements

Python must be installed on your computer.

Setup Instructions

1. Clone or download this repository.
2. Open the project folder in VS Code.
3. Create a virtual environment:
python -m venv .venv
4. Activate the virtual environment.

Windows PowerShell:
.venv\Scripts\Activate.ps1
macOS / Linux:
source .venv/bin/activate
1. Install the required dependencies:
pip install -r requirements.txt
2. Run the Streamlit application:
streamlit run app.py
8. Dashboard Screenshot
9. Business Insights and Recommendations
The dashboard supports business decision-making through interactive analysis.

Based on the actual results displayed by the dashboard, possible recommendations include:

1. Shopping Mall Performance: Investigate lower-revenue shopping malls to identify opportunities for improving sales performance.
2. Product Category Strategy: Use category-level revenue comparisons to prioritize products and categories with stronger customer demand.
3. Sales Trend Monitoring: Monitor monthly revenue trends and consider targeted promotional campaigns during weaker sales periods.

10. Deployment
The application is intended to be deployed using Streamlit Community Cloud.

Live Dashboard URL: To be added after successful deployment.

11. Academic Information
Course: Business Intelligence and Data Mining (BIDM)
Assignment: Assignment 3 – Build and Deploy Your Executive BI Dashboard