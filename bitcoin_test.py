import streamlit as st
import requests
from datetime import datetime, timedelta
import pandas as pd

# Page config with dark theme
st.set_page_config(
    page_title="Crypto Price Tracker", 
    page_icon="💰", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for dark theme
st.markdown("""
    <style>
    .stMetric {
        background-color: #1e1e1e;
        padding: 15px;
        border-radius: 10px;
        border: 1px solid #333;
    }
    .main {
        background-color: #0e1117;
    }
    h1 {
        color: #ffd700;
    }
    </style>
    """, unsafe_allow_html=True)

# Title
st.title("💰 Cryptocurrency Price Tracker")
st.markdown("---")

# Sidebar
st.sidebar.header("⚙️ Settings")

# Theme selector
theme = st.sidebar.selectbox(
    "🎨 Theme",
    ["Dark", "Light"]
)

if theme == "Light":
    st.markdown("""
        <style>
        .main {
            background-color: #ffffff;
        }
        h1 {
            color: #1f77b4;
        }
        </style>
        """, unsafe_allow_html=True)

# Crypto selection
crypto_options = {
    "Bitcoin": "bitcoin",
    "Ethereum": "ethereum", 
    "Dogecoin": "dogecoin",
    "Cardano": "cardano",
    "Solana": "solana",
    "Ripple": "ripple"
}

selected_cryptos = st.sidebar.multiselect(
    "Select cryptocurrencies:",
    options=list(crypto_options.keys()),
    default=["Bitcoin", "Ethereum"]
)

# Time range for charts
time_range = st.sidebar.select_slider(
    "📅 Chart Time Range",
    options=["1 Day", "7 Days", "30 Days", "90 Days", "1 Year"],
    value="7 Days"
)

# Map time range to days
days_map = {
    "1 Day": 1,
    "7 Days": 7,
    "30 Days": 30,
    "90 Days": 90,
    "1 Year": 365
}
days = days_map[time_range]

# Refresh button
if st.sidebar.button("🔄 Refresh Data"):
    st.rerun()

# Main content
if selected_cryptos:
    st.subheader("📊 Current Prices")
    
    # Create columns for price metrics
    cols = st.columns(len(selected_cryptos))
    
    for idx, crypto_name in enumerate(selected_cryptos):
        crypto_id = crypto_options[crypto_name]
        
        try:
            # Fetch current price data
            response = requests.get(
                f"https://api.coingecko.com/api/v3/simple/price?ids={crypto_id}&vs_currencies=usd&include_24hr_change=true"
            )
            data = response.json()
            
            price = data[crypto_id]['usd']
            change_24h = data[crypto_id].get('usd_24h_change', 0)
            
            # Display metrics
            with cols[idx]:
                st.metric(
                    label=crypto_name,
                    value=f"${price:,.2f}",
                    delta=f"{change_24h:.2f}%"
                )
        except Exception as e:
            with cols[idx]:
                st.error(f"Error loading {crypto_name}")
    
    # Price Charts Section
    st.markdown("---")
    st.subheader("📈 Price History Charts")
    
    # Create tabs for each crypto
    if len(selected_cryptos) > 0:
        tabs = st.tabs(selected_cryptos)
        
        for idx, crypto_name in enumerate(selected_cryptos):
            crypto_id = crypto_options[crypto_name]
            
            with tabs[idx]:
                try:
                    # Fetch historical data
                    hist_response = requests.get(
                        f"https://api.coingecko.com/api/v3/coins/{crypto_id}/market_chart?vs_currency=usd&days={days}"
                    )
                    hist_data = hist_response.json()
                    
                    # Convert to DataFrame
                    prices = hist_data['prices']
                    df = pd.DataFrame(prices, columns=['timestamp', 'price'])
                    df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
                    df = df.set_index('timestamp')
                    
                    # Display chart
                    st.line_chart(df, use_container_width=True, height=400)
                    
                    # Show stats
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Highest", f"${df['price'].max():,.2f}")
                    with col2:
                        st.metric("Lowest", f"${df['price'].min():,.2f}")
                    with col3:
                        avg_price = df['price'].mean()
                        st.metric("Average", f"${avg_price:,.2f}")
                    
                except Exception as e:
                    st.error(f"Could not load chart data for {crypto_name}")
    
    # Additional info
    st.markdown("---")
    st.caption(f"⏰ Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    st.caption("📡 Data provided by CoinGecko API")
    
else:
    st.info("👈 Please select at least one cryptocurrency from the sidebar")

# Footer
st.markdown("---")
st.markdown("Built with ❤️ using Streamlit | Created by Siddh!")
