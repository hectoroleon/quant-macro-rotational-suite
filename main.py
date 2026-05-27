from src.data_engine import run_data_pipeline
from src.alpha_trend import process_signals_engine
from src.backtest_engine import process_advanced_backtest
from src.analytics import generate_report

def main():
    print("=== INITIALIZING MULTI-ASSET QUANT SUITE ===")
    run_data_pipeline()
    
    print("\n=== RUNNING ROTATIONAL ALPHA ENGINES ===")
    process_signals_engine()
    
    print("\n=== EXECUTING SIMULATION SYSTEM (ATR ENGINE) ===")
    process_advanced_backtest()
    
    print("\n=== GENERATING QUANT PERFORMANCE SUMMARY ===")
    generate_report()

if __name__ == "__main__":
    main()