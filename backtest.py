import yfinance as yf
import pandas_ta as ta
import pandas as pd

def test_master_brain(ticker):
    print(f"\n--- ☀️ SUNBOT3 MASTER BRAIN: Pure 50-Day Cord on {ticker} ---")
    
    # Download 3 years of beautiful history
    data = yf.download(ticker, period="3y", interval="1d", progress=False)
    if data.empty: return

    if isinstance(data.columns, pd.MultiIndex):
        close_data = data['Close'].iloc[:, 0]
    else:
        close_data = data['Close']

    # The pure, wise 50-Day Captain (No distracting thermometers!)
    data['EMA_50'] = ta.ema(close_data, length=50)
    data.dropna(inplace=True)

    closes = close_data.loc[data.index].tolist()
    emas = data['EMA_50'].tolist()

    snowball = 1000.0  
    holding = False
    buy_price = 0.0
    winning_trades, total_trades = 0, 0

    for i in range(1, len(closes)):
        price, ema = float(closes[i]), float(emas[i])
        prev_price, prev_ema = float(closes[i-1]), float(emas[i-1])
        
        # 🚀 Radiant Jump: Bungee pulls us up
        if not holding and prev_price <= prev_ema and price > ema:
            holding, buy_price = True, price
            total_trades += 1
            
        # 💰 Safe Harvest: Bungee breaks
        elif holding and price < ema:
            holding = False
            profit_pct = (price - buy_price) / buy_price
            snowball += (snowball * profit_pct)
            if profit_pct > 0: winning_trades += 1

    if holding:
        snowball += (snowball * ((float(closes[-1]) - buy_price) / buy_price))

    print(f"[TEST] Pure 50-Day Cord -> Trades: {total_trades} | Wins: {winning_trades} | Final Abundance: ${snowball:,.2f}")

# Testing our two brightest stars
for coin in ["SOL-USD", "BTC-USD"]:
    test_master_brain(coin)
