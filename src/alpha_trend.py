import os
import sys
import pandas as pd
import numpy as np

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import config

def load_local_datasets() -> tuple:
    macro = pd.read_csv(os.path.join(config.DATA_DIR, "raw_macro.csv"), index_col=0, parse_dates=True)
    market = pd.read_csv(os.path.join(config.DATA_DIR, "raw_market.csv"), index_col=0, parse_dates=True)
    return macro, market

def process_signals_engine() -> pd.DataFrame:
    macro, market = load_local_datasets()
    
    # Core Liquidity Matrix
    fed = macro[config.FRED_SERIES["fed_balance"]]
    tga = macro[config.FRED_SERIES["tga"]]
    rrp = macro[config.FRED_SERIES["rrp"]]
    macro["net_liquidity"] = fed - (tga + rrp)
    macro["liq_sma"] = macro["net_liquidity"].rolling(window=config.LIQUIDITY_SMA_WINDOW).mean()
    macro["liq_supportive"] = (macro["net_liquidity"] > macro["liq_sma"]).astype(int)
    
    merged = pd.merge(market, macro, left_index=True, right_index=True, how="left").ffill()
    
    merged["signal_ticker"] = "cash"
    merged["selected_roc"] = -999.0
    
    # Process assets to calculate raw momentum velocity
    for tk in config.TARGET_TICKERS:
        t = tk.lower()
        merged[f"{t}_sma_200"] = merged[f"{t}_close"].rolling(window=config.TREND_FILTER_WINDOW).mean()
        merged[f"{t}_roc"] = merged[f"{t}_close"].pct_change(periods=config.MOMENTUM_LOOKBACK)
    
    # Cross-sectional relative strength rotation loop
    for i in range(len(merged)):
        if merged["liq_supportive"].iloc[i] == 0:
            continue
            
        best_ticker = "cash"
        best_roc = -999.0
        
        for tk in config.TARGET_TICKERS:
            t = tk.lower()
            close_p = merged[f"{t}_close"].iloc[i]
            sma_p = merged[f"{t}_sma_200"].iloc[i]
            roc_p = merged[f"{t}_roc"].iloc[i]
            
            if close_p > sma_p and roc_p > 0:
                if roc_p > best_roc:
                    best_roc = roc_p
                    best_ticker = tk
                    
        merged.iloc[i, merged.columns.get_loc("signal_ticker")] = best_ticker
        merged.iloc[i, merged.columns.get_loc("selected_roc")] = best_roc

    output_path = os.path.join(config.DATA_DIR, "processed_signals.csv")
    merged.to_csv(output_path)
    print(f"Cross-sectional rotation matrix written to: {output_path}")
    return merged

if __name__ == "__main__":
    process_signals_engine()