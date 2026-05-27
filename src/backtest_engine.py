import os
import sys
import pandas as pd

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import config

def process_advanced_backtest(fee: float = 0.0005):
    df = pd.read_csv(os.path.join(config.DATA_DIR, "processed_signals.csv"), index_col=0, parse_dates=True)
    
    df["strategy_returns"] = 0.0
    df["position_allocation"] = 0.0
    df["market_returns"] = df["spy_close"].pct_change() 
    
    active_position = "cash"
    
    # SYSTEM CONFIGURATION: 3x Institutional Leverage Multiplier
    LEVERAGE_MULTIPLIER = 3.0
    
    for i in range(len(df) - 1):
        next_date = df.index[i + 1]
        target_signal = df["signal_ticker"].iloc[i]
        
        if active_position == "cash":
            if target_signal != "cash":
                active_position = target_signal
                df.loc[next_date, "strategy_returns"] -= fee
        else:
            t = active_position.lower()
            current_close = df[f"{t}_close"].iloc[i + 1]
            prev_close = df[f"{t}_close"].iloc[i]
            
            # Underlying asset baseline percentage change
            asset_pct_change = (current_close - prev_close) / prev_close
            
            # APPLYING TRIPLE ACCELERATION DIRECTLY OVER ENERGETIC MACRO REGIMES
            df.loc[next_date, "strategy_returns"] += asset_pct_change * LEVERAGE_MULTIPLIER
            
            if target_signal != active_position:
                active_position = "cash"
                df.loc[next_date, "strategy_returns"] -= fee
                
        df.loc[next_date, "position_allocation"] = 1.0 if active_position != "cash" else 0.0

    df["cumulative_market"] = (1.0 + df["market_returns"].fillna(0.0)).cumprod()
    df["cumulative_strategy"] = (1.0 + df["strategy_returns"].fillna(0.0)).cumprod()
    
    output_path = os.path.join(config.DATA_DIR, "backtest_results.csv")
    df.to_csv(output_path)
    print(f"Aggressive 3x Leveraged System Backtest compiled successfully at: {output_path}")

if __name__ == "__main__":
    process_advanced_backtest()