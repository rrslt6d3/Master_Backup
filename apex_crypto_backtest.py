import yfinance as yf
import pandas_ta as ta
import pandas as pd

def run_apex_time_machine(ticker):
    print(f"\n--- 🕰️ APEX TIME MACHINE: Testing {ticker} over 2 Years ---")
    
    # We download 730 days (2 years) of 1-Hour history books
    data_1h = yf.download(ticker, period="730d", interval="1h", progress=False)
    if data_1h.empty: 
        print("History book is resting.")
        return
        
    # Safely unpack the data
    open_d = data_1h['Open'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['Open']
    high_d = data_1h['High'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['High']
    low_d = data_1h['Low'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['Low']
    close_d = data_1h['Close'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['Close']
    vol_d = data_1h['Volume'].iloc[:, 0] if isinstance(data_1h.columns, pd.MultiIndex) else data_1h['Volume']

    # We will test the 1-Hour, 4-Hour, and 1-Day lenses perfectly
    timeframes = {'1-Hour': '1h', '4-Hour': '4h', '1-Day': '1d'}
    
    for tf_name, rule in timeframes.items():
        df = pd.DataFrame()
        # Resampling the math perfectly to simulate the different timeframes
        df['Open'] = open_d.resample(rule).first()
        df['High'] = high_d.resample(rule).max()
        df['Low'] = low_d.resample(rule).min()
        df['Close'] = close_d.resample(rule).last()
        df['Volume'] = vol_d.resample(rule).sum()
        df.dropna(inplace=True)
        
        # 🧠 The Apex Brain Math
        df['EMA_50'] = ta.ema(df['Close'], length=50) 
        ha = ta.ha(df['Open'], df['High'], df['Low'], df['Close'])
        df['HA_Close'], df['HA_Open'] = ha['HA_close'], ha['HA_open']
        df['SMA_High'] = ta.sma(df['High'], length=10) 
        df['SMA_Low'] = ta.sma(df['Low'], length=10)
        df['CMO'] = ta.cmo(df['Close'], length=10) 
        df['Total_RSI'] = ta.rsi(df['Close'], length=5) + ta.rsi(df['Close'], length=13)
        df['CMF'] = ta.cmf(df['High'], df['Low'], df['Close'], df['Volume'], length=20) 
        
        # The Smooth Highway Detector
        adx = ta.adx(df['High'], df['Low'], df['Close'], length=14)
        df['ADX'] = adx.iloc[:, 0] if adx is not None else 0
        df.dropna(inplace=True)
        
        # Extracting clean lists for super-fast time travel
        closes = df['Close'].tolist()
        emas = df['EMA_50'].tolist()
        ha_cs, ha_os = df['HA_Close'].tolist(), df['HA_Open'].tolist()
        sma_hs, sma_ls = df['SMA_High'].tolist(), df['SMA_Low'].tolist()
        cmos, total_rsis, cmfs = df['CMO'].tolist(), df['Total_RSI'].tolist(), df['CMF'].tolist()
        adxs = df['ADX'].tolist()
        
        snowball = 1000.0  
        holding = False
        buy_price = 0.0
        highest_peak = 0.0
        winning_trades, total_trades = 0, 0
        
        # Time Traveling day by day (or hour by hour!)
        for i in range(1, len(closes)):
            price = float(closes[i])
            
            if holding:
                if price > highest_peak: highest_peak = price
                # 🛡️ The 4% Trailing Profit Preserver
                if price < highest_peak * 0.96:
                    holding = False
                    profit_pct = (price - buy_price) / buy_price
                    snowball += (snowball * profit_pct)
                    if profit_pct > 0: winning_trades += 1
            else:
                # 🌟 The 6 Green Locks & Smooth Highway Check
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
                    total_trades += 1
                    
        # Add any ongoing trades to the final tally
        if holding:
            profit_pct = (float(closes[-1]) - buy_price) / buy_price
            snowball += (snowball * profit_pct)
            
        print(f"[{tf_name} Lens] Trades: {total_trades} | Wins: {winning_trades} | Final Abundance: ${snowball:,.2f}")

# Testing your magnificent stars
for coin in ["SOL-USD", "BTC-USD"]:
    run_apex_time_machine(coin)
