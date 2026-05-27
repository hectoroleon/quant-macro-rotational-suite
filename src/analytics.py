import os
import sys
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import config

def load_backtest_results() -> pd.DataFrame:
    results_path = os.path.join(config.DATA_DIR, "backtest_results.csv")
    if not os.path.exists(results_path):
        raise FileNotFoundError("Backtest output file missing. Run backtest_engine first.")
    return pd.read_csv(results_path, index_col=0, parse_dates=True)

def calculate_portfolio_metrics(df: pd.DataFrame) -> dict:
    """
    Computes advanced risk-adjusted parameters over the multi-asset rotational horizon.
    """
    strat_rets = df["strategy_returns"].fillna(0.0)
    market_rets = df["market_returns"].fillna(0.0)
    
    total_strat_return = df["cumulative_strategy"].iloc[-1] - 1.0
    total_market_return = df["cumulative_market"].iloc[-1] - 1.0
    
    # Sharpe Ratio baseline (Annualized)
    daily_mean = strat_rets.mean()
    daily_std = strat_rets.std()
    annualized_sharpe = 0.0
    if daily_std > 0:
        annualized_sharpe = (daily_mean / daily_std) * np.sqrt(252)
        
    # Maximum Drawdown tracking via rolling peaks
    running_peak = df["cumulative_strategy"].cummax()
    drawdowns = (df["cumulative_strategy"] - running_peak) / running_peak
    max_drawdown = drawdowns.min()
    
    # Updated Allocation Tracker: Referencing 'position_allocation' instead of 'position'
    # Evaluates closed trading performance adjustments
    completed_gains = strat_rets[df["position_allocation"] > 0.0]
    
    wins = completed_gains[completed_gains > 0].sum()
    losses = completed_gains[completed_gains < 0].sum()
    
    profit_factor = abs(wins / losses) if losses != 0 else float('inf')
    
    pos_trades = completed_gains > 0
    win_rate = pos_trades.mean() if len(pos_trades) > 0 else 0.0

    return {
        "strat_total_ret": total_strat_return,
        "market_total_ret": total_market_return,
        "sharpe": annualized_sharpe,
        "max_dd": max_drawdown,
        "win_rate": win_rate,
        "profit_factor": profit_factor
    }

def render_performance_charts(df: pd.DataFrame):
    plt.figure(figsize=(12, 6))
    
    plt.plot(df.index, df["cumulative_strategy"], label="Rotational Multi-Asset Strategy (ATR Engine)", color="#00E676", linewidth=2)
    plt.plot(df.index, df["cumulative_market"], label="S&P 500 Baseline Benchmark", color="#757575", linestyle="--", alpha=0.7)
    
    plt.title("Advanced Multi-Asset Rotational Strategy - Cumulative Growth", fontsize=12, fontweight="bold", pad=15)
    plt.xlabel("Timeline Horizon", fontsize=10)
    plt.ylabel("Portfolio Multiplier Factor", fontsize=10)
    
    plt.grid(True, linestyle=":", alpha=0.5)
    plt.legend(loc="upper left", frameon=True)
    plt.tight_layout()
    
    chart_output = os.path.join(config.DATA_DIR, "equity_curve.png")
    plt.savefig(chart_output, dpi=300)
    print(f"Performance data plot written successfully to: {chart_output}")

def generate_report():
    print("Ingesting historical backtest vectors...")
    df = load_backtest_results()
    
    metrics = calculate_portfolio_metrics(df)
    
    print("\n" + "="*40)
    print("      QUANTITATIVE PERFORMANCE REPORT      ")
    print("="*40)
    print(f"Strategy Total Compounded Return : {metrics['strat_total_ret'] * 100:.2f}%")
    print(f"Benchmark Index Return (Buy&Hold): {metrics['market_total_ret'] * 100:.2f}%")
    print(f"Annualized Sharpe Ratio (Rf=0)   : {metrics['sharpe']:.2f}")
    print(f"Maximum Running Drawdown         : {metrics['max_dd'] * 100:.2f}%")
    print(f"Calculated Strategy Win Rate     : {metrics['win_rate'] * 100:.2f}%")
    print(f"Calculated Gross Profit Factor   : {metrics['profit_factor']:.2f}")
    print("="*40 + "\n")
    
    render_performance_charts(df)

if __name__ == "__main__":
    generate_report()