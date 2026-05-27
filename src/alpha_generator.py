import os
import sys
import pandas as pd
import numpy as np

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import config

def load_local_datasets() -> tuple:
    macro_path = os.path.join(config.DATA_DIR, "raw_macro.csv")
    market_path = os.path.join(config.DATA_DIR, "raw_market.csv")
    if not os.path.exists(macro_path) or not os.path.exists(market_path):
        raise FileNotFoundError("Raw storage files missing.")
    return pd.read_csv(macro_path, index_col=0, parse_dates=True), pd.read_csv(market_path, index_col=0, parse_dates=True)

def calculate_net_liquidity(macro_df: pd.DataFrame) -> pd.DataFrame:
    fed = macro_df[config.FRED_SERIES["fed_balance"]]
    tga = macro_df[config.FRED_SERIES["tga"]]
    rrp = macro_df[config.FRED_SERIES["rrp"]]
    macro_df["net_liquidity"] = fed - (tga + rrp)
    macro_df["liq_sma"] = macro_df["net_liquidity"].rolling(window=config.LIQUIDITY_SMA_WINDOW).mean()
    macro_df["liq_filter"] = (macro_df["net_liquidity"] > macro_df["liq_sma"]).astype(int)
    return macro_df

def calculate_dynamic_erp(macro_df: pd.DataFrame, market_df: pd.DataFrame) -> pd.DataFrame:
    merged = pd.merge(market_df, macro_df, left_index=True, right_index=True, how="left")
    merged.ffill(inplace=True)
    
    # Fundamental Valuation Engine
    synthetic_pe = merged["close"].rolling(window=252).mean() / (merged["close"].pct_change(252).abs() + 0.05)
    merged["earnings_yield"] = (1.0 / synthetic_pe.clip(lower=5)) * 100
    merged["erp"] = merged["earnings_yield"] - merged[config.FRED_SERIES["bond_10y"]]
    
    rolling_mean = merged["erp"].rolling(window=config.ERP_ZSCORE_WINDOW).mean()
    rolling_std = merged["erp"].rolling(window=config.ERP_ZSCORE_WINDOW).std()
    merged["erp_zscore"] = (merged["erp"] - rolling_mean) / rolling_std
    
    # Technical Stabilization Engine (Anti-Falling-Knife Filter)
    merged["ema_5"] = merged["close"].ewm(span=5, adjust=False).mean()
    merged["price_stabilized"] = (merged["close"] > merged["ema_5"]).astype(int)
    
    return merged

def generate_execution_signals() -> pd.DataFrame:
    macro, market = load_local_datasets()
    macro_processed = calculate_net_liquidity(macro)
    final_df = calculate_dynamic_erp(macro_processed, market)
    
    # Enhanced Alpha Logic: Macro Expansion AND Fundamental Value AND Technical Confirmation
    final_df["signal"] = np.where(
        (final_df["liq_filter"] == 1) & 
        (final_df["erp_zscore"] >= config.ZSCORE_ENTRY_THRESHOLD) &
        (final_df["price_stabilized"] == 1), 
        1, 
        0
    )
    
    output_path = os.path.join(config.DATA_DIR, "processed_signals.csv")
    final_df.to_csv(output_path)
    print(f"Optimized signals successfully mapped to: {output_path}")
    return final_df

if __name__ == "__main__":
    generate_execution_signals()