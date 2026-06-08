import os
import time
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from bot.logging_config import setup_logging
from bot.client import BinanceClient
from bot.orders import OrderManager, OrderError
from bot.validators import (
    validate_symbol, validate_side, validate_order_type,
    validate_quantity, validate_price
)
import typer

# Setup logging
setup_logging()

# Page configuration
st.set_page_config(page_title="Trading Bot Dashboard", layout="wide")

# Custom CSS for strict design rules
st.markdown("""
<style>
    /* Force white/light gray background */
    .stApp {
        background-color: #F8F8F8;
    }
    
    /* Monospace for specific elements */
    .mono-font {
        font-family: monospace;
    }
    
    /* Plain table styling */
    .dataframe {
        font-family: monospace;
    }
    
    /* Clean boxes for success/error */
    .success-box {
        background-color: #f0fdf4;
        border-left: 4px solid #16a34a;
        padding: 1rem;
        margin: 1rem 0;
        color: #16a34a;
        font-weight: 500;
    }
    .error-box {
        background-color: #fef2f2;
        border-left: 4px solid #dc2626;
        padding: 1rem;
        margin: 1rem 0;
        color: #dc2626;
        font-weight: 500;
    }
</style>
""", unsafe_allow_html=True)

# Initialize Session State
if "order_history" not in st.session_state:
    st.session_state.order_history = []

def load_client():
    load_dotenv()
    api_key = os.getenv("API_KEY")
    api_secret = os.getenv("API_SECRET")
    if not api_key or not api_secret:
        return None
    return BinanceClient(api_key, api_secret)

st.title("Binance Futures Testnet Trading")

client = load_client()
if not client:
    st.markdown('<div class="error-box">API_KEY and API_SECRET must be set in the .env file.</div>', unsafe_allow_html=True)
    st.stop()

manager = OrderManager(client)

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("Order Form")
    with st.form("order_form"):
        symbol = st.text_input("Symbol", value="BTCUSDT")
        side = st.selectbox("Side", ["BUY", "SELL"])
        order_type = st.selectbox("Order Type", ["MARKET", "LIMIT", "STOP_LIMIT"])
        quantity = st.number_input("Quantity", min_value=0.001, value=0.01, step=0.001, format="%.3f")
        
        # Conditionally show Price and Stop Price
        if order_type in ("LIMIT", "STOP_LIMIT"):
            price = st.number_input("Price", min_value=0.0, value=0.0, step=10.0, format="%.2f")
        else:
            price = 0.0
            
        if order_type == "STOP_LIMIT":
            stop_price = st.number_input("Stop Price", min_value=0.0, value=0.0, step=10.0, format="%.2f")
        else:
            stop_price = 0.0
        
        submitted = st.form_submit_button("Place Order")

with col2:
    st.subheader("Order Output")
    if submitted:
        try:
            # Validations
            symbol = validate_symbol(symbol)
            side = validate_side(side)
            order_type = validate_order_type(order_type)
            quantity = validate_quantity(quantity)
            
            p = None
            sp = None
            
            if order_type in ("LIMIT", "STOP_LIMIT"):
                if price <= 0:
                    raise ValueError(f"Price is required and must be > 0 for {order_type} orders.")
                p = validate_price(price)
            
            if order_type == "STOP_LIMIT":
                if stop_price <= 0:
                    raise ValueError("Stop price is required and must be > 0 for STOP_LIMIT orders.")
                sp = validate_price(stop_price)

            st.markdown(f"**Order Summary:** Placing {order_type} {side} for {quantity} {symbol}")
            
            with st.spinner("Placing order..."):
                if order_type == "MARKET":
                    res = manager.place_market_order(symbol, side, quantity)
                elif order_type == "LIMIT":
                    res = manager.place_limit_order(symbol, side, quantity, p)
                elif order_type == "STOP_LIMIT":
                    res = manager.place_stop_limit_order(symbol, side, quantity, p, sp)
            
            order_id = res.get("orderId", "N/A")
            status = res.get("status", "N/A")
            exec_qty = res.get("executedQty", "N/A")
            avg_price = res.get("avgPrice", "N/A")
            
            # Response table
            res_df = pd.DataFrame([{
                "Order ID": order_id,
                "Status": status,
                "Executed Qty": exec_qty,
                "Avg Price": avg_price
            }])
            st.table(res_df)
            
            st.markdown('<div class="success-box">Order placed successfully!</div>', unsafe_allow_html=True)
            
            # Add to history
            st.session_state.order_history.append({
                "Time": time.strftime("%Y-%m-%d %H:%M:%S"),
                "Symbol": symbol,
                "Side": side,
                "Type": order_type,
                "Quantity": quantity,
                "Price": p if p else "-",
                "OrderId": order_id,
                "Status": status
            })
            
        except (typer.BadParameter, ValueError) as e:
            st.markdown(f'<div class="error-box">Validation Error: {str(e)}</div>', unsafe_allow_html=True)
        except OrderError as e:
            st.markdown(f'<div class="error-box">API Error: {str(e)}</div>', unsafe_allow_html=True)
        except Exception as e:
            st.markdown(f'<div class="error-box">Connection failed, check your network or inputs: {str(e)}</div>', unsafe_allow_html=True)
    else:
        st.write("Submit an order to see the output here.")

st.divider()

st.subheader("Order History")
if st.session_state.order_history:
    df = pd.DataFrame(st.session_state.order_history)
    st.dataframe(df, use_container_width=True)
else:
    st.write("No orders placed in this session.")
