import yfinance as yf
import pandas_ta as ta
import pandas as pd
import time
import ccxt
import config 
from datetime import datetime

# ==========================================
# 🪙 SUNBOT 4: CRYPTO APEX PREDATOR (BINANCE)
# ==========================================
exchange = ccxt.binance({
    'apiKey': config.BINANCE_API_KEY,
    'secret': config.BINANCE_SECRET_KEY,
    'options': {'defaultType': 'spot'} 
})

CRYPTO_ASSETS = ["BTC-USD", "ETH-USD", "SOL-USD", "XRP-USD"]
bot_states = {
    sym: {"in_trade": False, "entry_price": 0.0, "highest_peak": 0.0, "amount_owned": 0.0, "scale_level": 0} 
    for sym in CRYPTO_ASSETS
}

def get_usdt_balance():
    if getattr(config, 'PAPER_TRADING', True): return 5000.0
    try:
        balance = exchange.fetch_balance()
        usdt = float(balance.get('USDT', {}).get('free', 0))
        print(f"[BINANCE DESK] 🌟 Current USDT Abundance: ${usdt:,.2f}")
        return usdt
    except Exception as e:
        print(f"[BINANCE DESK] A gentle pause reading balance. ({e})")
        return 0.0

def execute_binance_trade(symbol, side, amount):
    trade_symbol = symbol.replace('-USD', '/USDT')
    if getattr(config, 'PAPER_TRADING', True):
        print(f"📄 [PAPER TRADING] Practiced {side} order for {amount} of {trade_symbol}.")
        return True
        
    print(f"[BINANCE DESK] 🕊️ Sending {side} order for {amount} of {trade_symbol}...")
    try:
        if side == "BUY": exchange.create_market_buy_order(trade_symbol, amount)
        elif side == "SELL": exchange.create_market_sell_order(trade_symbol, amount)
        print(f"[BINANCE DESK] 🌟 SUCCESS! Trade executed beautifully.")
        return True
    except Exception as e:
        print(f"[BINANCE DESK] Could not reach Binance: {e}")
        return False

def check_crypto_news(ticker):
    try:
        news = yf.Ticker(ticker).news
        turbulence_words = ["hack", "sec", "lawsuit", "ban", "scam", "ftx", "plunge", "emergency"]
        for article in news[:5]: 
            title = str(article.get('title', '')).lower()
            if any(word in title for word in turbulence_words): 
                print(f"[NEWS SHIELD] 🛡️ Turbulence detected for {ticker}. Raising Shield.")
                return False
        return True
    except: return True

def check_macro_shield():
    print("[MACRO SHIELD] 🏦 Scanning the US Treasury Market for systemic fear...")
    try:
        tnx = yf.download("^TNX", period="5d", interval="1d", progress=False)
        if tnx.empty: return True
        close_data = tnx['Close'].iloc[:, 0] if isinstance(tnx.columns, pd.MultiIndex) else tnx['Close']
        latest_yield = float(close_data.iloc[-1])
        past_yield = float(close_data.iloc[0])
        
        yield_spike = (latest_yield - past_yield) / past_yield
        if yield_spike > 0.05:
            print(f"[MACRO SHIELD] 🛑 Violent Yield Spike detected. Capital protection active.")
            return False
        return True
    except: return True

def manage_open_crypto_trade(ticker, current_price):
    state = bot_states[ticker]
    
    # 🌟 The Golden Staircase (Pyramiding)
    if state["scale_level"] < 4 and current_price >= state["entry_price"] * 1.02:
        print(f"[{ticker} STAIRCASE] 🌟 Wave confirmed! Adding next Tranche...")
        usdt_balance = get_usdt_balance()
        buying_power = usdt_balance * 0.25 # Use 25% of available stablecoins
        amount_to_buy = buying_power / current_price
        
        if amount_to_buy > 0 and execute_binance_trade(ticker, "BUY", amount_to_buy):
            state["amount_owned"] += amount_to_buy
            state["scale_level"] += 1
            state["entry_price"] = current_price

    # 🌟 The Profit Preserver (Wider 4% Trailing Net for Crypto Volatility)
    trailing_net = 0.04 
    if current_price > state["highest_peak"]: state["highest_peak"] = current_price
    if current_price < state["highest_peak"] * (1.0 - trailing_net):
        print(f"[{ticker}] 🌟 Price touched the protection net. Harvesting all profits to USDT!")
        if execute_binance_trade(ticker, "SELL", state["amount_owned"]): 
            state["in_trade"] = False
            state["amount_owned"] = 0.0
            state["scale_level"] = 0

def check_four_hour_crypto_locks(ticker):
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] 🔍 Scanning the 4-Hour Crypto Ocean for {ticker}...")
    data_1h = yf.download(ticker, period="60d", interval="1h", progress=False)
    if data_1h.empty: return
        
    df = pd.DataFrame()
    open_d = data_1h['Open'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['Open']
    high_d = data_1h['High'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['High']
    low_d = data_1h['Low'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['Low']
    close_d = data_1h['Close'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['Close']
    vol_d = data_1h['Volume'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['Volume']

    df['Open'] = open_d.resample('4h').first()
    df['High'] = high_d.resample('4h').max()
    df['Low'] = low_d.resample('4h').min()
    df['Close'] = close_d.resample('4h').last()
    df['Volume'] = vol_d.resample('4h').sum()
    df.dropna(inplace=True)
    
    df['EMA_50'] = ta.ema(df['Close'], length=50) 
    ha = ta.ha(df['Open'], df['High'], df['Low'], df['Close'])
    df['HA_Close'] = ha['HA_close'] 
    df['HA_Open'] = ha['HA_open']
    df['SMA_High'] = ta.sma(df['High'], length=10) 
    df['SMA_Low'] = ta.sma(df['Low'], length=10)
    df['CMO'] = ta.cmo(df['Close'], length=10) 
    df['Total_RSI'] = ta.rsi(df['Close'], length=5) + ta.rsi(df['Close'], length=13)
    df['CMF'] = ta.cmf(df['High'], df['Low'], df['Close'], df['Volume'], length=20) 
    
    # Regime Detection (ADX)
    adx = ta.adx(df['High'], df['Low'], df['Close'], length=14)
    df['ADX'] = adx.iloc[:, 0] 
    df.dropna(inplace=True)
    
    latest = df.iloc[-1]
    current_price = float(latest['Close'])
    state = bot_states[ticker]
    
    if state["in_trade"]:
        manage_open_crypto_trade(ticker, current_price)
        return

    current_adx = float(latest['ADX'])
    if current_adx < 25.0:
        print(f"[{ticker} AI] 🛑 Market is in a Choppy Regime. Refusing to trade.")
        return

    lock1 = latest['Close'] > latest['EMA_50']
    lock2 = latest['HA_Close'] > latest['HA_Open']
    lock3 = latest['SMA_High'] > latest['SMA_Low']
    lock4 = latest['CMO'] > 0
    lock5 = latest['Total_RSI'] > 100
    lock6 = latest['CMF'] > 0
    
    if lock1 and lock2 and lock3 and lock4 and lock5 and lock6:
        print(f"[{ticker}] 🌟 ALL 6 LOCKS GREEN & TRENDING! Auspicious Alignment!")
        if check_crypto_news(ticker):
            usdt_balance = get_usdt_balance()
            
            # Half-Kelly Criterion for Crypto (Highly conservative)
            buying_power = usdt_balance * 0.20 
            amount_to_buy = (buying_power * 0.25) / current_price # Tranche 1
            
            if amount_to_buy > 0 and execute_binance_trade(ticker, "BUY", amount_to_buy):
                state.update({"in_trade": True, "entry_price": current_price, "highest_peak": current_price, "amount_owned": amount_to_buy, "scale_level": 1})

    elif not any([lock1, lock2, lock3, lock4, lock5, lock6]):
        print(f"[{ticker}] 🔻 ALL 6 LOCKS RED! Market is cooling down.")

def run_crypto_apex_empire():
    print("🏰 Starting the Crypto Apex Predator AI! (Press Ctrl+C to stop)")
    while True:
        try:
            if check_macro_shield():
                for ticker in CRYPTO_ASSETS:
                    check_four_hour_crypto_locks(ticker)
                    time.sleep(5)
            else:
                print("🛡️ Maintaining serene posture due to macro turbulence.")
            
            print("\nBot is resting... will wake up and scan the 24/7 crypto oceans again in 1 hour.")
            time.sleep(3600) 
        except Exception as e:
            print(f"A gentle pause occurred: {e}. Resuming gracefully in 5 minutes.")
            time.sleep(300)

if __name__ == "__main__":
    run_crypto_apex_empire()
