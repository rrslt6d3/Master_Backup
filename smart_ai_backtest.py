import yfinance as yf
import pandas_ta as ta
import pandas as pd
import pytz

def run_smart_ai_backtest():
    print("\n--- 🧪 SUNBOT4 LABORATORY: Proactive AI 4-Hour Backtest ---")
    print("🛡️ Booting up Time Zone Shield and ATR Fear Shield...")
    
    # Gathering 2 years of Hourly data
    data_1h = yf.download("SPY", period="730d", interval="1h", progress=False)
    if data_1h.empty:
        print("Market data is resting.")
        return

    # Convert the time machine to exact Wall Street (New York) time!
    data_1h.index = data_1h.index.tz_convert('America/New_York')

    close_data = data_1h['Close'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['Close']
    high_data = data_1h['High'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['High']
    low_data = data_1h['Low'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['Low']
    open_data = data_1h['Open'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['Open']
    vol_data = data_1h['Volume'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['Volume']

    df = pd.DataFrame()
    df['Open'] = open_data.resample('4h').first()
    df['High'] = high_data.resample('4h').max()
    df['Low'] = low_data.resample('4h').min()
    df['Close'] = close_data.resample('4h').last()
    df['Volume'] = vol_data.resample('4h').sum()
    df.dropna(inplace=True)

    # The 6 Standard Locks
    df['EMA_50'] = ta.ema(df['Close'], length=50)
    ha = ta.ha(df['Open'], df['High'], df['Low'], df['Close'])
    df['HA_Close'] = ha['HA_close']
    df['HA_Open'] = ha['HA_open']
    df['SMA_High'] = ta.sma(df['High'], length=10)
    df['SMA_Low'] = ta.sma(df['Low'], length=10)
    df['CMO'] = ta.cmo(df['Close'], length=10)
    df['Total_RSI'] = ta.rsi(df['Close'], length=5) + ta.rsi(df['Close'], length=13)
    df['CMF'] = ta.cmf(df['High'], df['Low'], df['Close'], df['Volume'], length=20)

    # 🛡️ THE NEW AI FEAR SHIELD (Average True Range)
    df['ATR'] = ta.atr(df['High'], df['Low'], df['Close'], length=14)
    # Calculate the average fear over the last 50 periods. 
    # If current fear is 50% higher than average, the market is panicking!
    df['Average_Fear'] = ta.sma(df['ATR'], length=50) 
    
    df.dropna(inplace=True)

    closes = df['Close'].tolist()
    emas = df['EMA_50'].tolist()
    ha_c = df['HA_Close'].tolist()
    ha_o = df['HA_Open'].tolist()
    sma_h = df['SMA_High'].tolist()
    sma_l = df['SMA_Low'].tolist()
    cmos = df['CMO'].tolist()
    total_rsis = df['Total_RSI'].tolist()
    cmfs = df['CMF'].tolist()
    atrs = df['ATR'].tolist()
    avg_fears = df['Average_Fear'].tolist()
    timestamps = df.index.tolist()
    
    holding_call = False
    holding_put = False
    entry_price = 0.0
    
    snowball = 5000.0 
    OPTIONS_LEVERAGE = 10.0 
    
    wins = 0
    total_trades = 0
    trades_blocked_by_fear = 0
    trades_blocked_by_time = 0

    for i in range(1, len(closes)):
        price = float(closes[i])
        hour = timestamps[i].hour
        
        lock1_long = price > float(emas[i])
        lock2_long = float(ha_c[i]) > float(ha_o[i])
        lock3_long = float(sma_h[i]) > float(sma_l[i])
        lock4_long = float(cmos[i]) > 0
        lock5_long = float(total_rsis[i]) > 100
        lock6_long = float(cmfs[i]) > 0

        # AI SHIELDS
        is_safe_time = (10 <= hour <= 15)
        market_is_panicking = float(atrs[i]) > (float(avg_fears[i]) * 1.5)

        # ENTRY: LONG CALL
        if not holding_call and not holding_put and lock1_long and lock2_long and lock3_long and lock4_long and lock5_long and lock6_long:
            if not is_safe_time:
                trades_blocked_by_time += 1
            elif market_is_panicking:
                trades_blocked_by_fear += 1
            else:
                holding_call = True
                entry_price = price
                total_trades += 1

        # EXIT LONG CALL: Momentum drops
        elif holding_call and float(total_rsis[i]) < 100:
            holding_call = False
            profit = max(((price - entry_price) / entry_price) * OPTIONS_LEVERAGE, -1.0)
            snowball += snowball * profit
            if profit > 0: wins += 1

    print(f"\n[RESULTS] Total Smart Trades Taken: {total_trades}")
    print(f"🛡️ Trades Blocked by Time Shield: {trades_blocked_by_time}")
    print(f"📰 Trades Blocked by Fear/News Shield: {trades_blocked_by_fear}")
    
    if total_trades > 0:
        print(f"[RESULTS] True Win Rate: {(wins/total_trades)*100:.1f}%")
    print(f"[RESULTS] Starting Capital: $5,000.00")
    print(f"[RESULTS] Final Smart AI Snowball: ${snowball:,.2f}")

run_smart_ai_backtest()
