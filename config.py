import os
from dotenv import load_dotenv

# Load the local hidden environment variables
load_dotenv()

# Macro and Broker Credentials fetched from secure environment
FRED_API_KEY = os.getenv("FRED_API_KEY")
ALPACA_API_KEY = os.getenv("ALPACA_API_KEY")
ALPACA_SECRET_KEY = os.getenv("ALPACA_SECRET_KEY")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

FRED_SERIES = {
    "fed_balance": "WALCL",
    "tga": "WTREGEN",
    "rrp": "RRPONTSYD",
    "bond_10y": "GS10"
}

# Multi-Asset Configuration
TARGET_TICKERS = ["SPY", "QQQ"]  # Monitored institutional assets
START_DATE = "2015-01-01"

# ---- MOMENTUM & TREND CONTROLS ----
LIQUIDITY_SMA_WINDOW = 20
MOMENTUM_LOOKBACK = 126    
TREND_FILTER_WINDOW = 200  