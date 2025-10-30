import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
from io import BytesIO

# --- Configuration and Setup ---
# Set page configuration
st.set_page_config(layout="wide", page_title="NIFTY 50 Dashboard")

# Custom CSS for better aesthetics
st.markdown('''
<style>
.main {
    background-color: #f0f2f6;
}
.stPlotlyChart {
    border: 1px solid #e6e6e6;
    border-radius: 5px;
    padding: 10px;
    background-color: white;
}
.stMarkdown h1 {
    color: #4CAF50;
    text-align: center;
}
.stMarkdown h2 {
    color: #2196F3;
}
</style>
''', unsafe_allow_html=True)


# --- Data Loading and Preprocessing ---
@st.cache_data
def load_data():
    # Assuming the file 'NIFTY 50.csv' is available in the same directory
    try:
        df = pd.read_csv("NIFTY 50.csv")
    except FileNotFoundError:
        st.error("NIFTY 50.csv not found. Please ensure the file is in the same directory as your Streamlit app.")
        st.stop()

    # Clean column names
    df.columns = df.columns.str.strip()

    # Convert 'Date' to datetime and set as index
    # Note: Assumes the format '%d-%b-%Y' (e.g., 10-OCT-2024)
    df['Date'] = pd.to_datetime(df['Date'], format='%d-%b-%Y')
    df = df.set_index('Date').sort_index()

    # Calculate key metrics
    df['Daily Return (%)'] = df['Close'].pct_change() * 100
    df['Price Change (₹)'] = df['Close'].diff()
    df['Trading Range'] = df['High'] - df['Low']

    return df

df = load_data()


# --- Dashboard Header ---
st.title("📊 NIFTY 50 Stock Market Dashboard")


# --- Sidebar Filters ---
st.sidebar.header("Date Range Filter")
min_date = df.index.min().to_pydatetime()
max_date = df.index.max().to_pydatetime()

start_date = st.sidebar.date_input("Start Date", value=min_date, min_value=min_date, max_value=max_date)
end_date = st.sidebar.date_input("End Date", value=max_date, min_value=min_date, max_value=max_date)

# Filter the data
filtered_df = df.loc[pd.to_datetime(start_date):pd.to_datetime(end_date)]

if filtered_df.empty:
    st.error("No data available for the selected date range.")
    st.stop()


# --- Key Metrics (KIPs) ---
st.header("📈 Key Performance Indicators (KIPs)")

# Calculate KIPs for the filtered period inside the Streamlit app
current_close = filtered_df['Close'].iloc[-1]
previous_close = filtered_df['Close'].iloc[-2] if len(filtered_df) > 1 else current_close
period_change = current_close - filtered_df['Close'].iloc[0]
period_return = (current_close / filtered_df['Close'].iloc[0] - 1) * 100
avg_volume = filtered_df['Shares Traded'].mean()
avg_turnover = filtered_df['Turnover (₹ Cr)'].mean()

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(label="Latest Closing Price (₹)", value=f"{current_close:,.2f}", delta=f"{current_close - previous_close:,.2f}")

with col2:
    st.metric(label="Period Total Return (%)", value=f"{period_return:,.2f}%", delta=f"{period_change:,.2f} (Change)")

with col3:
    st.metric(label="Avg. Daily Shares Traded", value=f"{avg_volume:,.0f}")

with col4:
    st.metric(label="Avg. Daily Turnover (₹ Cr)", value=f"{avg_turnover:,.2f}")

st.markdown("""---""")


# --- Chart Section 1: Price and Volume ---

st.header("💹 Price & Volume Analysis")

# 1. Closing Price Trend (using Plotly for interactivity)
st.subheader("Closing Price Trend")
fig_price = px.line(filtered_df.reset_index(), x='Date', y='Close',
                    title='NIFTY 50 Closing Price Over Time',
                    template="plotly_white")
fig_price.update_xaxes(rangeslider_visible=True)
st.plotly_chart(fig_price, use_container_width=True)

# 2. Volume (Shares Traded) - Bar Chart
st.subheader("Daily Trading Volume (Shares Traded)")
fig_volume = px.bar(filtered_df.reset_index(), x='Date', y='Shares Traded',
                    title='Daily Trading Volume',
                    template="plotly_white",
                    color_discrete_sequence=['#FF9800']) # Orange color
fig_volume.update_layout(yaxis=dict(tickformat="s")) # Format y-axis to show in thousands/millions
st.plotly_chart(fig_volume, use_container_width=True)

st.markdown("""---""")


# --- Chart Section 2: Volatility and Returns ---
st.header("🔬 Volatility & Return Distribution")

col5, col6 = st.columns(2)

with col5:
    # 3. Daily Returns Histogram (using Seaborn/Matplotlib for statistical plots)
    st.subheader("Daily Return Distribution")
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.histplot(filtered_df['Daily Return (%)'].dropna(), bins=30, kde=True, ax=ax, color='#E91E63') # Pink
    ax.set_title('Distribution of Daily Returns')
    ax.set_xlabel('Daily Return (%)')
    ax.set_ylabel('Frequency')
    st.pyplot(fig)

with col6:
    # 4. Box Plot of Daily Return
    st.subheader("Daily Return Quartiles")
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.boxplot(y=filtered_df['Daily Return (%)'].dropna(), ax=ax, color='#00BCD4') # Cyan
    ax.set_title('Daily Return Box Plot')
    ax.set_ylabel('Daily Return (%)')
    st.pyplot(fig)

st.markdown("""---""")

# --- Table View ---
st.header("📋 Raw Data View")
st.dataframe(filtered_df[['Open', 'High', 'Low', 'Close', 'Shares Traded', 'Turnover (₹ Cr)', 'Daily Return (%)']].sort_index(ascending=False))

# --- Data Download Button ---
@st.cache_data
def convert_df_to_csv(df):
    # IMPORTANT: Cache the conversion to prevent computation on every rerun
    return df.to_csv().encode('utf-8')

csv_data = convert_df_to_csv(filtered_df)

st.download_button(
    label="Download Filtered Data as CSV",
    data=csv_data,
    file_name='nifty_50_filtered_data.csv',
    mime='text/csv',
)