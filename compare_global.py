import yfinance as yf
import pandas_ta as ta
import pandas as pd

def test_original_50day(ticker, name):
    print(f"\n--- 🧘 THE ZEN MASTER (Original 1-Day 50-EMA) on {name} ---")
    data = yf.download(ticker, period="2y", interval="1d", progress=False)
    if data.empty: return
    close_data = data['Close'].iloc[:, 0] if isinstance(data.columns, pd.MultiIndex) else data['Close']
    data['EMA_50'] = ta.ema(close_data, length=50)
    data.dropna(inplace=True)
    
    closes = close_data.loc[data.index].tolist()
    emas = data['EMA_50'].tolist()
    
    snowball = 1000.0  
    holding = False
    buy_price = 0.0
    wins, trades = 0, 0
    
    for i in range(1, len(closes)):
        price, ema = float(closes[i]), float(emas[i])
        prev_price, prev_ema = float(closes[i-1]), float(emas[i-1])
        
        if not holding and prev_price <= prev_ema and price > ema:
            holding, buy_price, trades = True, price, trades + 1
        elif holding and price < ema:
            holding = False
            profit = (price - buy_price) / buy_price
            snowball += snowball * profit
            if profit > 0: wins += 1
            
    if holding: snowball += snowball * ((float(closes[-1]) - buy_price) / buy_price)
    print(f"[RESULTS] Trades: {trades} | Wins: {wins} | Final Abundance: ${snowball:,.2f}")

def test_apex_4hour(ticker, name):
    print(f"--- 🧠 THE APEX AI (4-Hour 6-Locks & ADX) on {name} ---")
    data_1h = yf.download(ticker, period="730d", interval="1h", progress=False)
    if data_1h.empty: return
    
    df = pd.DataFrame()
    open_d = data_1h['Open'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['Open']
    high_d = data_1h['High'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['High']
    low_d = data_1h['Low'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['Low']
    close_d = data_1h['Close'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['Close']
    vol_d = data_1h['Volume'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['Volume']

    # Convert 1-Hour data to perfectly smooth 4-Hour blocks
    df['Open'] = open_d.resample('4h').first()
    df['High'] = high_d.resample('4h').max()
    df['Low'] = low_d.resample('4h').min()
    df['Close'] = close_d.resample('4h').last()
    df['Volume'] = vol_d.resample('4h').sum()
    df.dropna(inplace=True)
    
    df['EMA_50'] = ta.ema(df['Close'], length=50) 
    ha = ta.ha(df['Open'], df['High'], df['Low'], df['Close'])
    df['HA_Close'], df['HA_Open'] = ha['HA_close'], ha['HA_open']
    df['SMA_High'] = ta.sma(df['High'], length=10) 
    df['SMA_Low'] = ta.sma(df['Low'], length=10)
    df['CMO'] = ta.cmo(df['Close'], length=10) 
    df['Total_RSI'] = ta.rsi(df['Close'], length=5) + ta.rsi(df['Close'], length=13)
    df['CMF'] = ta.cmf(df['High'], df['Low'], df['Close'], df['Volume'], length=20) 
    
    adx = ta.adx(df['High'], df['Low'], df['Close'], length=14)
    df['ADX'] = adx.iloc[:, 0] if adx is not None else 0
    df.dropna(inplace=True)
    
    closes = df['Close'].tolist()
    emas, ha_cs, ha_os = df['EMA_50'].tolist(), df['HA_Close'].tolist(), df['HA_Open'].tolist()
    sma_hs, sma_ls = df['SMA_High'].tolist(), df['SMA_Low'].tolist()
    cmos, total_rsis, cmfs, adxs = df['CMO'].tolist(), df['Total_RSI'].tolist(), df['CMF'].tolist(), df['ADX'].tolist()
    
    snowball = 1000.0  
    holding = False
    buy_price = 0.0
    highest_peak = 0.0
    wins, trades = 0, 0
    
    for i in range(1, len(closes)):
        price = float(closes[i])
        if holding:
            if price > highest_peak: highest_peak = price
            # 2% Trailing Net for traditional assets
            if price < highest_peak * 0.98: 
                holding = False
                profit = (price - buy_price) / buy_price
                snowball += snowball * profit
                if profit > 0: wins += 1
        else:
            lock1 = price > float(emas[i])
            lock2 = float(ha_cs[i]) > float(ha_os[i])
            lock3 = float(sma_hs[i]) > float(sma_ls[i])
            lock4 = float(cmos[i]) > 0
            lock5 = float(total_rsis[i]) > 100
            lock6 = float(cmfs[i]) > 0
            smooth_road = float(adxs[i]) >= 25.0
            
            if smooth_road and lock1 and lock2 and lock3 and lock4 and lock5 and lock6:
                holding = True
                buy_price = price
                highest_peak = price
                trades += 1
                
    if holding: snowball += snowball * ((float(closes[-1]) - buy_price) / buy_price)
    print(f"[RESULTS] Trades: {trades} | Wins: {wins} | Final Abundance: ${snowball:,.2f}\n")

# Run the Grand Comparison!
assets = [("Gold", "GC=F"), ("Forex (EUR/USD)", "EURUSD=X")]
for name, ticker in assets:
    test_original_50day(ticker, name)
    test_apex_4hour(ticker, name)
