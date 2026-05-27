import os
from dotenv import load_dotenv
import sys
import pandas as pd
from alpaca.trading.client import TradingClient
from alpaca.trading.requests import MarketOrderRequest
from alpaca.trading.enums import OrderSide, TimeInForce

# Append system root to handle local configurations
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import config

# PRODUCTION CONFIGURATION (FREE PAPER TRADING STAGING)
ALPACA_API_KEY = os.getenv("ALPACA_API_KEY")
ALPACA_SECRET_KEY = os.getenv("ALPACA_SECRET_KEY")

# Setting paper=True guarantees I am operating safely inside the demo environment
trading_client = TradingClient(ALPACA_API_KEY, ALPACA_SECRET_KEY, paper=True)

def check_target_signal() -> str:
    """
    I read my latest structural vector row from the processed engine file 
    to extract the mathematical target flag determined by my model.
    """
    results_path = os.path.join(config.DATA_DIR, "processed_signals.csv")
    df = pd.read_csv(results_path, index_col=0, parse_dates=True)
    
    # Extract the absolute newest directional flag ('SPY', 'QQQ', or 'cash')
    latest_flag = df["signal_ticker"].iloc[-1]
    return str(latest_flag).upper()

def get_active_position() -> str:
    """
    I query the remote live broker servers to audit my current 
    open inventory tracking allocations.
    """
    positions = trading_client.get_all_positions()
    for pos in positions:
        if pos.symbol in ["SPY", "QQQ"]:
            return str(pos.symbol)
    return "CASH"

def execute_rebalance():
    print("=== [CRON ACTIVATION] COHESIVE SYSTEM REBALANCE INITIALIZED ===")
    
    target_asset = check_target_signal()
    current_asset = get_active_position()
    
    print(f"I evaluated my model target signal: {target_asset} | My current broker exposure: {current_asset}")
    
    # CASE 1: Desired state matches current state -> Maintain position
    if target_asset == current_asset:
        print("I confirmed my live portfolio is perfectly aligned. No execution required.")
        return
        
    # CASE 2: Regime shift detected -> I liquidate previous exposure to unlock capital
    if current_asset != "CASH":
        print(f"I am winding down my current open position in {current_asset}...")
        trading_client.close_position(current_asset)
        
    # CASE 3: Model establishes a structural alpha signal -> I deploy full buying power
    if target_asset != "CASH":
        print(f"I am establishing my new aggressive long position in {target_asset}...")
        
        # Ingest total liquid buying power from my broker account object
        account_data = trading_client.get_account()
        cash_available = float(account_data.cash)
        
        # I deploy a Notional Cash Market Order using 98% of my buying power.
        # This native feature buys fractional shares instantly while protecting against order rejection.
        market_order_data = MarketOrderRequest(
            symbol=target_asset,
            notional=cash_available * 0.98,
            side=OrderSide.BUY,
            time_in_force=TimeInForce.DAY
        )
        
        trading_client.submit_order(order_data=market_order_data)
        print(f"I successfully broadcasted my buying execution script for {target_asset}.")
        
    print("=== [CRON RUN TERMINATED] PORTFOLIO ALIGNMENT SUCCESSFUL ===")

if __name__ == "__main__":
    execute_rebalance()