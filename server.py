import sys
import yfinance as yf
import pandas_ta as ta
import ccxt
import config 
import os
import pandas as pd

def run_analysis(ticker):
    print(f"--- 🧠 Sunbot3 Brain: Analyzing {ticker} ---")
    
    # 1. Connect to the Exchange
    exchange = ccxt.binance({
        'apiKey': config.BINANCE_API_KEY,
        'secret': config.BINANCE_SECRET_KEY,
        'options': {'defaultType': 'spot'} 
    })
    symbol = ticker.replace('-USD', '')

    try:
        balance = exchange.fetch_balance()
        amount_owned = balance.get(symbol, {}).get('free', 0)
        usdt_available = balance.get('USDT', {}).get('free', 0)
    except Exception:
        amount_owned, usdt_available = 0, 0 
        
    # 2. Download the History Book (100 Days)
    data = yf.download(ticker, period="100d", interval="1d", progress=False)
    if data.empty: 
        print(f"[NOTE] The history book is resting. Skipping {ticker}.")
        return

    # Safely reading the prices
    if isinstance(data.columns, pd.MultiIndex):
        close_data = data['Close'].iloc[:, 0]
    else:
        close_data = data['Close']

    current_price = float(close_data.iloc[-1])
    print(f"[RADIANT] Current Price: ${current_price:,.2f}")

    # 3. Create the 50-Day Wise Captain (Bungee Cord)
    ema_series = ta.ema(close_data, length=50)
    
    # 🛡️ THE MAGIC ERASER: Safely remove any blank pages!
    ema_series.dropna(inplace=True)
    
    if ema_series.empty:
        print(f"[NOTE] Not enough history for the Bungee Cord yet. Skipping {ticker}.")
        return

    ema_50 = float(ema_series.iloc[-1])

    # --- 4. THE PERFECTED LOGIC ---
    if amount_owned * current_price > 5.0: 
        print(f"[WATCHING] We own {ticker}. The Wise Bungee is at ${ema_50:,.2f}")
        
        # Safe Landing: Bungee breaks!
        if current_price < ema_50:
            print(f"💰 PAPER SIGNAL: Bungee cord pulled! Harvesting safely.")
        else:
            print(f"☀️ Holding {ticker}. Riding the rocket upward!")

    else:
        # Radiant Jump: Price crosses above the 50-Day Cord!
        if current_price > ema_50:
            
            use_snowball = getattr(config, 'USE_COMPOUNDING', False)
            base_amount = getattr(config, 'BASE_TRADE_AMOUNT', 18.0)
            
            if use_snowball and usdt_available > 10:
                trade_dollars = usdt_available * 0.98 
            else:
                trade_dollars = base_amount
                
            print(f"🚀 PAPER SIGNAL: Perfect Master Alignment! Preparing a ${trade_dollars:.2f} Snowball.")
        else:
            print(f"🌙 SIGNAL: The Wise Captain says we wait peacefully.")

    print(f"--- ✅ {ticker} analysis complete. ---")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        run_analysis(sys.argv[1])
        sys.exit(0)
