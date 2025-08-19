import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime, timedelta

# Page configuration
st.set_page_config(
    page_title="Vehicle Registration Dashboard",
    page_icon="🚗",
    layout="wide"
)

# Title
st.title("🚗 Vehicle Registration Analytics Dashboard")
st.markdown("### Investor-Focused Insights on Indian Vehicle Market")

# Create enhanced sample data with growth calculations
@st.cache_data
def create_enhanced_data():
    """Create comprehensive vehicle registration data with growth metrics"""
    np.random.seed(42)
    
    # Extended date range for better trend analysis
    dates = pd.date_range(start='2021-01-01', end='2024-11-01', freq='M')
    
    manufacturers_2w = ['Hero MotoCorp', 'Honda', 'TVS', 'Bajaj', 'Yamaha', 'Royal Enfield']
    manufacturers_4w = ['Maruti Suzuki', 'Hyundai', 'Tata', 'Mahindra', 'Toyota', 'Kia']
    
    data = []
    
    for date in dates:
        # 2-Wheeler data with realistic growth patterns
        for mfg in manufacturers_2w:
            base_numbers = {
                'Hero MotoCorp': 50000, 'Honda': 35000, 'TVS': 25000, 
                'Bajaj': 20000, 'Yamaha': 15000, 'Royal Enfield': 8000
            }
            
            # Add yearly growth trends
            year_growth = {2021: 1.0, 2022: 1.05, 2023: 1.12, 2024: 1.18}
            
            # Add seasonal patterns (higher in Oct-Dec, lower in Jun-Aug)
            seasonal_factor = 1.0
            if date.month in [10, 11, 12]:  # Festival season
                seasonal_factor = 1.3
            elif date.month in [6, 7, 8]:  # Monsoon
                seasonal_factor = 0.8
            
            base = base_numbers[mfg]
            growth = year_growth.get(date.year, 1.2)
            registrations = int(base * growth * seasonal_factor * (1 + np.random.normal(0, 0.1)))
            
            data.append({
                'Date': date,
                'Year': date.year,
                'Quarter': f"Q{(date.month-1)//3 + 1}",
                'Month': date.strftime('%b'),
                'Vehicle_Category': '2-Wheeler',
                'Manufacturer': mfg,
                'Registrations': max(0, registrations)
            })
        
        # 4-Wheeler data
        for mfg in manufacturers_4w:
            base_numbers = {
                'Maruti Suzuki': 15000, 'Hyundai': 8000, 'Tata': 6000, 
                'Mahindra': 5000, 'Toyota': 4000, 'Kia': 3000
            }
            
            year_growth = {2021: 1.0, 2022: 1.08, 2023: 1.15, 2024: 1.22}
            
            # Different seasonal pattern for 4W
            seasonal_factor = 1.0
            if date.month in [3, 4, 10, 11]:  # Peak buying seasons
                seasonal_factor = 1.2
            elif date.month in [6, 7, 8]:  # Monsoon
                seasonal_factor = 0.9
            
            base = base_numbers[mfg]
            growth = year_growth.get(date.year, 1.2)
            registrations = int(base * growth * seasonal_factor * (1 + np.random.normal(0, 0.15)))
            
            data.append({
                'Date': date,
                'Year': date.year,
                'Quarter': f"Q{(date.month-1)//3 + 1}",
                'Month': date.strftime('%b'),
                'Vehicle_Category': '4-Wheeler',
                'Manufacturer': mfg,
                'Registrations': max(0, registrations)
            })
    
    df = pd.DataFrame(data)
    
    # Calculate YoY Growth
    df = df.sort_values(['Vehicle_Category', 'Manufacturer', 'Date'])
    df['YoY_Growth'] = df.groupby(['Vehicle_Category', 'Manufacturer'])['Registrations'].pct_change(12) * 100
    
    # Calculate QoQ Growth (quarterly aggregation)
    quarterly_df = df.groupby(['Vehicle_Category', 'Manufacturer', 'Year', 'Quarter'])['Registrations'].sum().reset_index()
    quarterly_df = quarterly_df.sort_values(['Vehicle_Category', 'Manufacturer', 'Year', 'Quarter'])
    quarterly_df['QoQ_Growth'] = quarterly_df.groupby(['Vehicle_Category', 'Manufacturer'])['Registrations'].pct_change() * 100
    
    # Merge QoQ back to main dataframe
    df = df.merge(quarterly_df[['Vehicle_Category', 'Manufacturer', 'Year', 'Quarter', 'QoQ_Growth']], 
                  on=['Vehicle_Category', 'Manufacturer', 'Year', 'Quarter'], how='left')
    
    return df

# Load data
df = create_enhanced_data()

# Sidebar filters
st.sidebar.header("📊 Dashboard Filters")

# Date range filter
min_year, max_year = int(df['Year'].min()), int(df['Year'].max())
year_range = st.sidebar.slider(
    "Select Year Range",
    min_value=min_year,
    max_value=max_year,
    value=(max_year-2, max_year),
    step=1
)

# Vehicle category filter
categories = st.sidebar.multiselect(
    "Vehicle Categories",
    options=df['Vehicle_Category'].unique(),
    default=df['Vehicle_Category'].unique()
)

# Manufacturer filter
manufacturers = st.sidebar.multiselect(
    "Manufacturers",
    options=sorted(df['Manufacturer'].unique()),
    default=sorted(df['Manufacturer'].unique())
)

# Filter data
df_filtered = df[
    (df['Year'] >= year_range[0]) & (df['Year'] <= year_range[1]) &
    (df['Vehicle_Category'].isin(categories)) &
    (df['Manufacturer'].isin(manufacturers))
]

# Main metrics
st.header("📈 Key Performance Indicators")

col1, col2, col3, col4 = st.columns(4)

with col1:
    total_registrations = df_filtered['Registrations'].sum()
    st.metric("Total Registrations", f"{total_registrations:,}")

with col2:
    latest_yoy = df_filtered['YoY_Growth'].dropna().iloc[-12:].mean() if len(df_filtered['YoY_Growth'].dropna()) > 0 else 0
    st.metric("Avg YoY Growth", f"{latest_yoy:.1f}%", delta=f"{latest_yoy:.1f}%")

with col3:
    latest_qoq = df_filtered['QoQ_Growth'].dropna().iloc[-4:].mean() if len(df_filtered['QoQ_Growth'].dropna()) > 0 else 0
    st.metric("Avg QoQ Growth", f"{latest_qoq:.1f}%", delta=f"{latest_qoq:.1f}%")

with col4:
    top_manufacturer = df_filtered.groupby('Manufacturer')['Registrations'].sum().idxmax()
    st.metric("Top Manufacturer", top_manufacturer)

# Growth Analysis Section
st.header("📊 Growth Analysis")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Year-over-Year Growth Trends")
    
    # YoY growth by manufacturer
    yoy_data = df_filtered.groupby(['Date', 'Manufacturer'])['YoY_Growth'].mean().reset_index()
    yoy_data = yoy_data.dropna()
    
    if not yoy_data.empty:
        fig_yoy = px.line(
            yoy_data,
            x='Date',
            y='YoY_Growth',
            color='Manufacturer',
            title='YoY Growth % by Manufacturer',
            labels={'YoY_Growth': 'YoY Growth (%)'}
        )
        fig_yoy.add_hline(y=0, line_dash="dash", line_color="red", annotation_text="Zero Growth")
        st.plotly_chart(fig_yoy, use_container_width=True)
    else:
        st.info("YoY data not available for selected filters")

with col2:
    st.subheader("Quarter-over-Quarter Growth")
    
    # QoQ growth heatmap
    qoq_pivot = df_filtered.groupby(['Year', 'Quarter', 'Manufacturer'])['QoQ_Growth'].mean().reset_index()
    
    if not qoq_pivot.empty:
        # Select top 5 manufacturers for cleaner visualization
        top_manufacturers = df_filtered.groupby('Manufacturer')['Registrations'].sum().nlargest(5).index
        qoq_pivot_filtered = qoq_pivot[qoq_pivot['Manufacturer'].isin(top_manufacturers)]
        
        fig_qoq = px.bar(
            qoq_pivot_filtered,
            x='Quarter',
            y='QoQ_Growth',
            color='Manufacturer',
            facet_col='Year',
            title='QoQ Growth % by Quarter and Year',
            labels={'QoQ_Growth': 'QoQ Growth (%)'}
        )
        st.plotly_chart(fig_qoq, use_container_width=True)
    else:
        st.info("QoQ data not available for selected filters")

# Market Analytics
st.header("🏆 Market Performance")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Growth Leaders (Latest YoY)")
    
    # Get latest YoY growth for each manufacturer
    latest_growth = df_filtered.groupby('Manufacturer')['YoY_Growth'].apply(lambda x: x.dropna().iloc[-1] if len(x.dropna()) > 0 else 0).sort_values(ascending=False)
    
    growth_df = pd.DataFrame({
        'Manufacturer': latest_growth.index,
        'Latest_YoY_Growth': latest_growth.values
    }).head(8)
    
    fig_growth_leaders = px.bar(
        growth_df,
        x='Latest_YoY_Growth',
        y='Manufacturer',
        orientation='h',
        title='Growth Leaders - Latest YoY %',
        color='Latest_YoY_Growth',
        color_continuous_scale='RdYlGn'
    )
    st.plotly_chart(fig_growth_leaders, use_container_width=True)

with col2:
    st.subheader("Market Share vs Growth")
    
    # Market share vs growth analysis
    market_analysis = df_filtered.groupby('Manufacturer').agg({
        'Registrations': 'sum',
        'YoY_Growth': lambda x: x.dropna().iloc[-1] if len(x.dropna()) > 0 else 0
    }).reset_index()
    
    total_registrations = market_analysis['Registrations'].sum()
    market_analysis['Market_Share'] = (market_analysis['Registrations'] / total_registrations) * 100
    
    fig_bubble = px.scatter(
        market_analysis,
        x='Market_Share',
        y='YoY_Growth',
        size='Registrations',
        color='Manufacturer',
        title='Market Share vs Growth Rate',
        labels={
            'Market_Share': 'Market Share (%)',
            'YoY_Growth': 'Latest YoY Growth (%)',
            'Registrations': 'Total Registrations'
        },
        hover_data=['Registrations']
    )
    st.plotly_chart(fig_bubble, use_container_width=True)

# Seasonal Analysis
st.header("📅 Seasonal Trends")

seasonal_data = df_filtered.groupby(['Month', 'Vehicle_Category'])['Registrations'].mean().reset_index()
month_order = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
seasonal_data['Month'] = pd.Categorical(seasonal_data['Month'], categories=month_order, ordered=True)
seasonal_data = seasonal_data.sort_values('Month')

fig_seasonal = px.line(
    seasonal_data,
    x='Month',
    y='Registrations',
    color='Vehicle_Category',
    title='Average Monthly Registration Patterns',
    markers=True
)
st.plotly_chart(fig_seasonal, use_container_width=True)

# Investment Insights
st.header("💡 Investment Insights")

# Calculate insights
total_2w = df_filtered[df_filtered['Vehicle_Category'] == '2-Wheeler']['Registrations'].sum()
total_4w = df_filtered[df_filtered['Vehicle_Category'] == '4-Wheeler']['Registrations'].sum()
growth_leaders = latest_growth.head(3)
volatile_stocks = df_filtered.groupby('Manufacturer')['YoY_Growth'].std().sort_values(ascending=False).head(3)

col1, col2 = st.columns(2)

with col1:
    st.info(f"🏍️ **2-Wheeler Dominance**: 2W segment accounts for {(total_2w/(total_2w+total_4w)*100):.1f}% of total registrations")
    st.success(f"🚀 **Top Growth Leader**: {growth_leaders.index[0]} with {growth_leaders.iloc[0]:.1f}% YoY growth")
    st.warning(f"⚠️ **Highest Volatility**: {volatile_stocks.index[0]} shows most volatile growth patterns")

with col2:
    # Peak season insight
    peak_month = seasonal_data.groupby('Month')['Registrations'].sum().idxmax()
    st.info(f"📈 **Peak Season**: {peak_month} typically shows highest registrations")
    
    # Market concentration
    top_3_share = market_analysis.nlargest(3, 'Market_Share')['Market_Share'].sum()
    st.warning(f"🎯 **Market Concentration**: Top 3 manufacturers control {top_3_share:.1f}% market share")
    
    # Growth sustainability
    consistent_growth = (latest_growth > 5).sum()
    st.success(f"📊 **Growth Sustainability**: {consistent_growth} manufacturers show >5% growth")

# Data Export Section
st.header("📥 Data Export")
if st.button("Generate Growth Report"):
    growth_report = df_filtered.groupby('Manufacturer').agg({
        'Registrations': 'sum',
        'YoY_Growth': lambda x: x.dropna().iloc[-1] if len(x.dropna()) > 0 else 0,
        'QoQ_Growth': lambda x: x.dropna().iloc[-1] if len(x.dropna()) > 0 else 0
    }).round(2)
    
    st.subheader("📊 Manufacturer Growth Report")
    st.dataframe(growth_report, use_container_width=True)

# Footer
st.markdown("---")
st.markdown("*Advanced Vehicle Registration Analytics Dashboard - Built for Investment Decision Making*")