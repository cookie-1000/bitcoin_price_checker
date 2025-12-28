import streamlit as st
import requests

st.title("🪙 Crypto Price Checker")

crypto = st.selectbox("Choose a cryptocurrency:", 
                      ["bitcoin", "ethereum", "dogecoin"])

if st.button("Get Price"):
    response = requests.get(f"https://api.coingecko.com/api/v3/simple/price?ids={crypto}&vs_currencies=usd")
    data = response.json()
    price = data[crypto]['usd']
    
    st.success(f"{crypto.title()}: ${price:,}")