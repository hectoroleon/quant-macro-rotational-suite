import os
import sys
import requests
import pandas as pd
import yfinance as yf

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import config

def fetch_fred_series(series_id: str) -> pd.DataFrame:
    url = "https://api.stlouisfed.org/fred/series/observations"
    params = {
        "series_id": series_id,
        "api_key": config.FRED_API_KEY,
        "file_type": "json"
    }
    response = requests.get(url, params=params)
    if response.status_code != 200:
        return pd.DataFrame()
    data = response.json().get("observations", [])
    if not data:
        return pd.DataFrame()
    df = pd.DataFrame(data)
    df["date"] = pd.to_datetime(df["date"])
    df[series_id] = pd.to_numeric(df["value"], errors="coerce")
    return df[["date", series_id]].set_index("date")

def aggregate_macro_data() -> pd.DataFrame:
    series_frames = []
    for _, s_id in config.FRED_SERIES.items():
        frame = fetch_fred_series(s_id)
        if not frame.empty:
            series_frames.append(frame)
    if not series_frames:
        raise RuntimeError("Macro data download failed.")
    macro_df = pd.concat(series_frames, axis=1)
    macro_df.ffill(inplace=True)
    return macro_df

def fetch_multi_market_data() -> pd.DataFrame:
    all_tickers_df = []
    for ticker_symbol in config.TARGET_TICKERS:
        ticker = yf.Ticker(ticker_symbol)
        df = ticker.history(start=config.START_DATE, interval="1d")
        if df.empty:
            continue
        df.index = pd.to_datetime(df.index.date)
        df = df[["Open", "High", "Low", "Close", "Volume"]]
        df.columns = [f"{ticker_symbol.lower()}_{col.lower()}" for col in df.columns]
        all_tickers_df.append(df)
    
    return pd.concat(all_tickers_df, axis=1).ffill()

def run_data_pipeline():
    try:
        print("Extracting central macro metrics...")
        macro_data = aggregate_macro_data()
        print("Extracting structural multi-asset historical datasets...")
        market_data = fetch_multi_market_data()
        
        macro_data.to_csv(os.path.join(config.DATA_DIR, "raw_macro.csv"))
        market_data.to_csv(os.path.join(config.DATA_DIR, "raw_market.csv"))
        print("Data extraction synchronized successfully.")
    except Exception as e:
        print(f"Data engine compilation halted: {str(e)}")

if __name__ == "__main__":
    run_data_pipeline()