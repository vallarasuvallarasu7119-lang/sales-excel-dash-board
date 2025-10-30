import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Load data (assuming your CSV is in the same directory)
df = pd.read_csv("Product-Sales-Region.csv")

# Convert date columns to datetime objects
df['Date'] = pd.to_datetime(df['Date'])
df['OrderDate'] = pd.to_datetime(df['OrderDate'])
df['DeliveryDate'] = pd.to_datetime(df['DeliveryDate'])

# Create a month-year column for time-series analysis
df['YearMonth'] = df['Date'].dt.to_period('M')

# Calculate the actual sale amount after accounting for returns (if 'Returned' is 1, assume no sale)
# Note: The problem description suggests 'Returned' is an integer (0 or 1), 
# so 'Returned==0' will keep non-returned items.
df_sales = df[df['Returned'] == 0].copy()

# Add a calculated Gross Sales column for easier plotting
df_sales['GrossSales'] = df_sales['Quantity'] * df_sales['UnitPrice']

# --- 1. Sales Trend Over Time (Monthly) ---
monthly_sales = df_sales.groupby('YearMonth')['TotalPrice'].sum().reset_index()
monthly_sales['YearMonth'] = monthly_sales['YearMonth'].astype(str) # Convert Period to string for plotting

plt.figure(figsize=(12, 6))
sns.lineplot(data=monthly_sales, x='YearMonth', y='TotalPrice', marker='o')
plt.title('Monthly Sales Trend (Total Price)')
plt.xlabel('Month-Year')
plt.ylabel('Total Sales ($)')
plt.xticks(rotation=45)
plt.grid(True, linestyle='--', alpha=0.7)
plt.tight_layout()
plt.savefig('sales_trend_monthly.png')
plt.close()

# --- 2. Sales by Region (Bar Plot) ---
region_sales = df_sales.groupby('Region')['TotalPrice'].sum().reset_index()
region_sales = region_sales.sort_values(by='TotalPrice', ascending=False)

plt.figure(figsize=(10, 6))
sns.barplot(data=region_sales, x='Region', y='TotalPrice', palette='viridis')
plt.title('Total Sales by Region')
plt.xlabel('Region')
plt.ylabel('Total Sales ($)')
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig('sales_by_region.png')
plt.close()

# --- 3. Top 5 Products by Quantity Sold ---
product_quantity = df_sales.groupby('Product')['Quantity'].sum().reset_index()
top_5_products = product_quantity.sort_values(by='Quantity', ascending=False).head(5)

plt.figure(figsize=(10, 6))
sns.barplot(data=top_5_products, x='Quantity', y='Product', palette='magma')
plt.title('Top 5 Products by Quantity Sold')
plt.xlabel('Total Quantity Sold')
plt.ylabel('Product')
plt.tight_layout()
plt.savefig('top_5_products_quantity.png')
plt.close()

import streamlit as st
# ... (insert the data cleaning and preparation code here) ...

st.set_page_config(layout="wide") # Optional: uses the full width of the screen
st.title("Product Sales Dashboard")

# Create two columns for the bar charts
col1, col2 = st.columns(2)

# Column 1: Sales by Region
with col1:
    st.header("Sales by Region")
    # ... (insert the code for 'Sales by Region' plot here, 
    # replacing plt.savefig with st.pyplot(fig) after fig = plt.figure(...))
    # OR, for simplicity, use the generated file:
    st.image('sales_by_region.png')

# Column 2: Top Products
with col2:
    st.header("Top 5 Products by Quantity")
    # ... (insert the code for 'Top 5 Products' plot here) ...
    # OR, for simplicity, use the generated file:
    st.image('top_5_products_quantity.png')

# Full-width chart for the trend
st.header("Monthly Sales Trend")
# ... (insert the code for 'Sales Trend Over Time' plot here) ...
# OR, for simplicity, use the generated file:
st.image('sales_trend_monthly.png')

# Optional: Display the raw data
st.header("Raw Data Sample")
st.dataframe(df_sales.head())