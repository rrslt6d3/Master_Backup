import yfinance as yf
import pandas_ta as ta
import pandas as pd
import time
import requests
import json
from datetime import datetime
import pytz

# ==========================================
# 🌟 YOUR SAFE OANDA PAPER TRADING KEYS 🌟
# ==========================================
OANDA_TOKEN = "YOUR_OANDA_BEARER_TOKEN"
OANDA_ACCOUNT_ID = "YOUR_OANDA_ACCOUNT_ID"
OANDA_URL = f"https://api-fxpractice.oanda.com/v3/accounts/{OANDA_ACCOUNT_ID}/orders"
SUMMARY_URL = f"https://api-fxpractice.oanda.com/v3/accounts/{OANDA_ACCOUNT_ID}/summary"

SYMBOLS = {"SPY": "SPX500_USD", "QQQ": "NAS100_USD", "GLD": "XAU_USD"}
bot_states = {sym: {"in_trade": False, "trade_side": None, "entry_price": 0.0, "highest_peak": 0.0, "lowest_valley": float('inf'), "current_units": 0, "scale_level": 0} for sym in SYMBOLS}

def get_oanda_balance():
    if OANDA_TOKEN == "YOUR_OANDA_BEARER_TOKEN": return 5000.0
    try:
        res = requests.get(SUMMARY_URL, headers={"Authorization": f"Bearer {OANDA_TOKEN}"})
        return float(res.json()['account']['balance'])
    except: return 5000.0

def execute_oanda_trade(instrument, units, order_type="MARKET", price=0.0):
    print(f"[OANDA DESK] 🕊️ Sending {order_type} order for {units} units of {instrument}...")
    if OANDA_TOKEN == "YOUR_OANDA_BEARER_TOKEN": return True
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {OANDA_TOKEN}"}
    
    if order_type == "LIMIT":
        order_data = {"units": str(units), "instrument": instrument, "timeInForce": "GTC", "type": "LIMIT", "price": str(round(price, 2)), "positionFill": "DEFAULT"}
    else:
        order_data = {"units": str(units), "instrument": instrument, "timeInForce": "FOK", "type": "MARKET", "positionFill": "DEFAULT"}

    try:
        res = requests.post(OANDA_URL, headers=headers, data=json.dumps({"order": order_data}))
        return res.status_code == 201
    except: return False

def is_safe_trading_time():
    ny_time = datetime.now(pytz.timezone('America/New_York'))
    if ny_time.weekday() > 4: return False
    return ny_time.replace(hour=10, minute=0, second=0) <= ny_time <= ny_time.replace(hour=15, minute=30, second=0)

def check_news_sentiment():
    try:
        news = yf.Ticker("SPY").news
        turbulence_words = ["crash", "recession", "war", "emergency", "crisis", "panic", "plunge", "hike"]
        for article in news[:5]: 
            title = str(article.get('title', '')).lower()
            if any(word in title for word in turbulence_words): return False
        return True
    except: return True

def check_macro_shield():
    print("[MACRO AI] 🏦 Scanning the US Treasury Market for systemic fear...")
    try:
        # We read the 10-Year Treasury Yield (^TNX)
        tnx = yf.download("^TNX", period="5d", interval="1d", progress=False)
        if tnx.empty: return True
        
        close_data = tnx['Close'].iloc[:, 0] if isinstance(tnx.columns, pd.MultiIndex) else tnx['Close']
        latest_yield = float(close_data.iloc[-1])
        past_yield = float(close_data.iloc[0])
        
        # If bond yields spike more than 5% in a week, the macro environment is panicking
        yield_spike = (latest_yield - past_yield) / past_yield
        if yield_spike > 0.05:
            print(f"[MACRO AI] 🛑 Violent Yield Spike detected (+{yield_spike*100:.1f}%). Raising Macro Shield!")
            return False
        
        print("[MACRO AI] ☀️ Macro environment is stable.")
        return True
    except Exception as e:
        print(f"[MACRO AI] Hiccup reading bonds. Assuming safe. ({e})")
        return True

def manage_open_trade(ticker, current_price):
    state = bot_states[ticker]
    instrument = SYMBOLS[ticker]
    
    if state["scale_level"] < 4:
        if state["trade_side"] == "LONG" and current_price >= state["entry_price"] * 1.01:
            units = state["current_units"] // state["scale_level"]
            if execute_oanda_trade(instrument, units, "LIMIT", current_price):
                state["current_units"] += units
                state["scale_level"] += 1
                state["entry_price"] = current_price
        elif state["trade_side"] == "SHORT" and current_price <= state["entry_price"] * 0.99:
            units = abs(state["current_units"]) // state["scale_level"]
            if execute_oanda_trade(instrument, -units, "LIMIT", current_price):
                state["current_units"] -= units
                state["scale_level"] += 1
                state["entry_price"] = current_price

    trailing_net = 0.02 
    if state["trade_side"] == "LONG":
        if current_price > state["highest_peak"]: state["highest_peak"] = current_price
        if current_price < state["highest_peak"] * (1.0 - trailing_net):
            print(f"[{ticker}] 🌟 Trailing net hit. Harvesting!")
            if execute_oanda_trade(instrument, -state["current_units"], "MARKET"): state["in_trade"] = False
    elif state["trade_side"] == "SHORT":
        if current_price < state["lowest_valley"]: state["lowest_valley"] = current_price
        if current_price > state["lowest_valley"] * (1.0 + trailing_net):
            print(f"[{ticker}] 🌟 Trailing net hit. Harvesting!")
            if execute_oanda_trade(instrument, abs(state["current_units"]), "MARKET"): state["in_trade"] = False

def check_four_hour_locks(ticker):
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] 🔍 Scanning the 4-Hour Ocean for {ticker}...")
    data_1h = yf.download(ticker, period="60d", interval="1h", progress=False)
    if data_1h.empty: return
        
    df = pd.DataFrame()
    df['Open'] = (data_1h['Open'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['Open']).resample('4h').first()
    df['High'] = (data_1h['High'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['High']).resample('4h').max()
    df['Low'] = (data_1h['Low'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['Low']).resample('4h').min()
    df['Close'] = (data_1h['Close'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['Close']).resample('4h').last()
    df['Volume'] = (data_1h['Volume'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['Volume']).resample('4h').sum()
    df.dropna(inplace=True)
    
    # Standard 6 Locks
    df['EMA_50'] = ta.ema(df['Close'], length=50) 
    ha = ta.ha(df['Open'], df['High'], df['Low'], df['Close'])
    df['HA_Close'] = ha['HA_close'] 
    df['HA_Open'] = ha['HA_open']
    df['SMA_High'] = ta.sma(df['High'], length=10) 
    df['SMA_Low'] = ta.sma(df['Low'], length=10)
    df['CMO'] = ta.cmo(df['Close'], length=10) 
    df['Total_RSI'] = ta.rsi(df['Close'], length=5) + ta.rsi(df['Close'], length=13)
    df['CMF'] = ta.cmf(df['High'], df['Low'], df['Close'], df['Volume'], length=20) 
    
    # 🌟 REGIME DETECTION AI: ADX
    adx = ta.adx(df['High'], df['Low'], df['Close'], length=14)
    df['ADX'] = adx.iloc[:, 0] # Extract the main ADX line
    
    df.dropna(inplace=True)
    latest = df.iloc[-1]
    current_price = latest['Close']
    instrument = SYMBOLS[ticker]
    state = bot_states[ticker]
    
    if state["in_trade"]:
        manage_open_trade(ticker, current_price)
        return

    # Check Regime (Is the market chopping sideways?)
    current_adx = float(latest['ADX'])
    if current_adx < 25.0:
        print(f"[{ticker} AI] 🛑 Market is in a Choppy Regime (ADX: {current_adx:.1f}). Refusing to trade until trend returns.")
        return

    lock1 = latest['Close'] > latest['EMA_50']
    lock2 = latest['HA_Close'] > latest['HA_Open']
    lock3 = latest['SMA_High'] > latest['SMA_Low']
    lock4 = latest['CMO'] > 0
    lock5 = latest['Total_RSI'] > 100
    lock6 = latest['CMF'] > 0
    
    # 🌟 The Conservative Kelly Criterion Sizing (Half-Kelly)
    # Using our backtested True Win Rate (48%) and a 1.5 Reward/Risk ratio
    win_prob = 0.48
    loss_prob = 0.52
    profit_ratio = 1.5
    kelly_pct = max(0, (win_prob - (loss_prob / profit_ratio)))
    half_kelly = kelly_pct / 2.0 # Hedge funds halve the Kelly for safety
    
    if lock1 and lock2 and lock3 and lock4 and lock5 and lock6:
        print(f"[{ticker}] 🌟 ALL 6 LOCKS GREEN & TRENDING! Auspicious Alignment!")
        balance = get_oanda_balance()
        buying_power = balance * half_kelly * 20.0 
        units_to_buy = int((buying_power * 0.25) / current_price) # Tranche 1
        
        if units_to_buy > 0 and execute_oanda_trade(instrument, units_to_buy, "LIMIT", current_price):
            state.update({"in_trade": True, "trade_side": "LONG", "entry_price": current_price, "highest_peak": current_price, "current_units": units_to_buy, "scale_level": 1})

def run_apex_empire():
    print("🏰 Starting the Apex Predator AI Empire! (Press Ctrl+C to stop)")
    while True:
        try:
            if is_safe_trading_time():
                if check_news_sentiment() and check_macro_shield():
                    for ticker in SYMBOLS:
                        check_four_hour_locks(ticker)
                else:
                    print("🛡️ Maintaining serene posture due to turbulence.")
            
            print("\nBot is resting... will wake up and scan the oceans again in 1 hour.")
            time.sleep(3600) 
        except Exception as e:
            print(f"A gentle pause occurred: {e}. Resuming gracefully in an hour.")
            time.sleep(3600)

if __name__ == "__main__":
    run_apex_empire()
