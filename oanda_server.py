import sys
import yfinance as yf
import pandas_ta as ta
import config
import pandas as pd
import requests
import json

# The Address for the Real Global Mall!
OANDA_URL = "https://api-fxtrade.oanda.com/v3"

def get_headers():
    return {
        "Authorization": f"Bearer {config.OANDA_API_KEY}",
        "Content-Type": "application/json"
    }

def check_oanda_piggy_bank():
    print("\n--- 🏦 Knocking on OANDA's Door ---")
    url = f"{OANDA_URL}/accounts/{config.OANDA_ACCOUNT_ID}/summary"
    try:
        response = requests.get(url, headers=get_headers())
        data = response.json()
        if response.status_code == 200:
            balance = data['account']['balance']
            currency = data['account']['currency']
            print(f"[SUCCESS] Keys accepted! Your OANDA Abundance: {balance} {currency}")
            return True
        else:
            print(f"[NOTE] OANDA said: {data.get('errorMessage', 'Resting.')}")
            return False
    except Exception:
        return False

def check_position(instrument):
    # Checking our backpack to see if we already own this item
    url = f"{OANDA_URL}/accounts/{config.OANDA_ACCOUNT_ID}/positions/{instrument}"
    try:
        response = requests.get(url, headers=get_headers())
        data = response.json()
        if response.status_code == 200:
            long_units = int(float(data['position']['long']['units']))
            return long_units > 0
        return False
    except:
        return False

def trade_oanda(instrument, units):
    # The Safety Check: Are we in Paper Trading Mode?
    if getattr(config, 'PAPER_TRADING', True):
        print(f"📄 [PAPER TRADING ON] The bot practiced ordering {units} unit(s) of {instrument}.")
        return

    # If Paper Trading is OFF, we gently place the real order!
    url = f"{OANDA_URL}/accounts/{config.OANDA_ACCOUNT_ID}/orders"
    order_data = {
        "order": {
            "units": str(units),
            "instrument": instrument,
            "timeInForce": "FOK",
            "type": "MARKET",
            "positionFill": "DEFAULT"
        }
    }
    
    try:
        response = requests.post(url, headers=get_headers(), data=json.dumps(order_data))
        if response.status_code == 201:
            print(f"🌟 [REAL SUCCESS] Beautiful! The bot traded {units} unit(s) of {instrument}.")
        else:
            error_msg = response.json().get('errorMessage', 'Market is resting.')
            print(f"📝 [NOTE] Order politely skipped. OANDA says: {error_msg}")
    except Exception as e:
        print(f"[NOTE] Could not complete order. {e}")

def run_oanda_analysis(asset_name, yf_ticker, oanda_instrument):
    print(f"\n--- 🌍 Sunbot3 Global Brain: Analyzing {asset_name} ---")
    
    data = yf.download(yf_ticker, period="100d", interval="1d", progress=False)
    if data.empty: return

    close_data = data['Close'].iloc[:, 0] if isinstance(data.columns, pd.MultiIndex) else data['Close']
    current_price = float(close_data.iloc[-1])
    print(f"[RADIANT] Current {asset_name} Price: ${current_price:,.2f}")

    ema_series = ta.ema(close_data, length=50)
    ema_series.dropna(inplace=True)
    if ema_series.empty: return
    ema_50 = float(ema_series.iloc[-1])

    print(f"[WATCHING] The Wise Bungee for {asset_name} is at ${ema_50:,.2f}")
    
    # 1. Look in the backpack
    we_own_it = check_position(oanda_instrument)
    
    # 2. Make the wise choice
    if we_own_it:
        if current_price < ema_50:
            print(f"💰 SIGNAL: Bungee cord pulled! Harvesting {asset_name} safely.")
            trade_oanda(oanda_instrument, -1) # Send -1 to sell 1 unit
        else:
            print(f"☀️ Holding {asset_name}. Riding the rocket upward!")
    else:
        if current_price > ema_50:
            print(f"🚀 SIGNAL: Perfect Master Alignment! The {asset_name} rocket is flying!")
            trade_oanda(oanda_instrument, 1) # Buy 1 safe unit
        else:
            print(f"🌙 SIGNAL: The Wise Captain says we wait peacefully.")
            
    print(f"--- ✅ {asset_name} analysis complete. ---")

if __name__ == "__main__":
    keys_work = check_oanda_piggy_bank()
    if keys_work:
        global_assets = [
            ("Gold", "GC=F", "XAU_USD"),
            ("S&P 500", "^GSPC", "SPX500_USD"),
            ("Euro/US Dollar", "EURUSD=X", "EUR_USD")
        ]
        for name, yf_tick, oanda_tick in global_assets:
            run_oanda_analysis(name, yf_tick, oanda_tick)
