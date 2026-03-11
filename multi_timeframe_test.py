import yfinance as yf
import pandas_ta as ta
import pandas as pd

def backtest_timeframe(df, timeframe_name, leverage=10.0, starting_capital=5000.0):
    # Installing the 6 Auspicious Locks
    df['EMA_50'] = ta.ema(df['Close'], length=50)
    ha = ta.ha(df['Open'], df['High'], df['Low'], df['Close'])
    df['HA_Close'] = ha['HA_close']
    df['HA_Open'] = ha['HA_open']
    df['SMA_High'] = ta.sma(df['High'], length=10)
    df['SMA_Low'] = ta.sma(df['Low'], length=10)
    df['CMO'] = ta.cmo(df['Close'], length=10)
    df['Total_RSI'] = ta.rsi(df['Close'], length=5) + ta.rsi(df['Close'], length=13)
    df['CMF'] = ta.cmf(df['High'], df['Low'], df['Close'], df['Volume'], length=20)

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
    
    holding_call = False
    holding_put = False
    entry_price = 0.0
    snowball = starting_capital
    wins = 0
    total_trades = 0

    for i in range(1, len(closes)):
        price = float(closes[i])
        
        lock1_long = price > float(emas[i])
        lock2_long = float(ha_c[i]) > float(ha_o[i])
        lock3_long = float(sma_h[i]) > float(sma_l[i])
        lock4_long = float(cmos[i]) > 0
        lock5_long = float(total_rsis[i]) > 100
        lock6_long = float(cmfs[i]) > 0

        lock1_short = price < float(emas[i])
        lock2_short = float(ha_c[i]) < float(ha_o[i])
        lock3_short = float(sma_h[i]) < float(sma_l[i])
        lock4_short = float(cmos[i]) < 0
        lock5_short = float(total_rsis[i]) < 100
        lock6_short = float(cmfs[i]) < 0

        # ENTRY: LONG CALL
        if not holding_call and not holding_put and lock1_long and lock2_long and lock3_long and lock4_long and lock5_long and lock6_long:
            holding_call = True
            entry_price = price
            total_trades += 1

        # ENTRY: LONG PUT
        elif not holding_call and not holding_put and lock1_short and lock2_short and lock3_short and lock4_short and lock5_short and lock6_short:
            holding_put = True
            entry_price = price
            total_trades += 1

        # EXIT LONG CALL: Momentum drops
        elif holding_call and float(total_rsis[i]) < 100:
            holding_call = False
            profit = max(((price - entry_price) / entry_price) * leverage, -1.0)
            snowball += snowball * profit
            if profit > 0: wins += 1

        # EXIT LONG PUT: Momentum rises
        elif holding_put and float(total_rsis[i]) > 100:
            holding_put = False
            profit = max(((entry_price - price) / entry_price) * leverage, -1.0)
            snowball += snowball * profit
            if profit > 0: wins += 1

    print(f"\n--- 🧪 {timeframe_name} RESULTS ---")
    print(f"[RESULTS] Total Trades Taken: {total_trades}")
    if total_trades > 0:
        print(f"[RESULTS] True Win Rate: {(wins/total_trades)*100:.1f}%")
    print(f"[RESULTS] Starting Capital: ${starting_capital:,.2f}")
    print(f"[RESULTS] Final Options Snowball: ${snowball:,.2f}")

def run_multi_timeframe_test():
    print("\n🌟 Building the Multi-Timeframe Laboratory 🌟")
    
    # --- 1. The Giant's Telescope (1-WEEK CHART) ---
    print("\nGathering 3-Year 1-Week data...")
    data_1wk = yf.download("SPY", period="3y", interval="1wk", progress=False)
    if not data_1wk.empty:
        df_1wk = pd.DataFrame({
            'Close': data_1wk['Close'].iloc[:, 0] if isinstance(data_1wk.columns, pd.MultiIndex) else data_1wk['Close'],
            'High': data_1wk['High'].iloc[:, 0] if isinstance(data_1wk.columns, pd.MultiIndex) else data_1wk['High'],
            'Low': data_1wk['Low'].iloc[:, 0] if isinstance(data_1wk.columns, pd.MultiIndex) else data_1wk['Low'],
            'Open': data_1wk['Open'].iloc[:, 0] if isinstance(data_1wk.columns, pd.MultiIndex) else data_1wk['Open'],
            'Volume': data_1wk['Volume'].iloc[:, 0] if isinstance(data_1wk.columns, pd.MultiIndex) else data_1wk['Volume']
        })
        backtest_timeframe(df_1wk, "3-YEAR 1-WEEK CHART")

    # --- 2. The Eagle's View (4-HOUR CHART) ---
    print("\nGathering 2-Year hourly data and beautifully converting to 4-Hour blocks...")
    data_1h = yf.download("SPY", period="730d", interval="1h", progress=False)
    if not data_1h.empty:
        close_data = data_1h['Close'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['Close']
        high_data = data_1h['High'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['High']
        low_data = data_1h['Low'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['Low']
        open_data = data_1h['Open'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['Open']
        vol_data = data_1h['Volume'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['Volume']
        
        # The beautiful mathematical "Resampling" process!
        df_4h = pd.DataFrame()
        df_4h['Open'] = open_data.resample('4h').first()
        df_4h['High'] = high_data.resample('4h').max()
        df_4h['Low'] = low_data.resample('4h').min()
        df_4h['Close'] = close_data.resample('4h').last()
        df_4h['Volume'] = vol_data.resample('4h').sum()
        df_4h.dropna(inplace=True)
        
        backtest_timeframe(df_4h, "2-YEAR 4-HOUR CHART")

run_multi_timeframe_test()
