import yfinance as yf
import pandas_ta as ta
import pandas as pd

def run_3_year_options_backtest():
    print("\n--- 🧪 SUNBOT4 LABORATORY: 3-Year SPY Options Confluence Backtest ---")
    
    # Gathering 3 years (approx 750 trading days) of Daily SPY data
    data = yf.download("SPY", period="3y", interval="1d", progress=False)
    if data.empty:
        print("Market data is resting.")
        return

    close_data = data['Close'].iloc[:, 0] if isinstance(data.columns, pd.MultiIndex) else data['Close']
    df = pd.DataFrame({
        'Close': close_data,
        'High': data['High'].iloc[:, 0] if isinstance(data.columns, pd.MultiIndex) else data['High'],
        'Low': data['Low'].iloc[:, 0] if isinstance(data.columns, pd.MultiIndex) else data['Low'],
        'Open': data['Open'].iloc[:, 0] if isinstance(data.columns, pd.MultiIndex) else data['Open'],
        'Volume': data['Volume'].iloc[:, 0] if isinstance(data.columns, pd.MultiIndex) else data['Volume']
    })

    # The 6 Locks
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
    
    # Starting with a very realistic $5,000 Options Account
    snowball = 5000.0 
    
    # 7-10 Day Options give roughly 10x leverage on the underlying stock move
    OPTIONS_LEVERAGE = 10.0 
    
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

        # ENTRY: LONG CALL (All Green)
        if not holding_call and not holding_put and lock1_long and lock2_long and lock3_long and lock4_long and lock5_long and lock6_long:
            holding_call = True
            entry_price = price
            total_trades += 1

        # ENTRY: LONG PUT (All Red)
        elif not holding_call and not holding_put and lock1_short and lock2_short and lock3_short and lock4_short and lock5_short and lock6_short:
            holding_put = True
            entry_price = price
            total_trades += 1

        # EXIT LONG CALL: Momentum drops (RSI < 100)
        elif holding_call and float(total_rsis[i]) < 100:
            holding_call = False
            stock_move_pct = (price - entry_price) / entry_price
            option_profit_pct = stock_move_pct * OPTIONS_LEVERAGE
            # Max loss on an option is -100% (you can't lose more than you put in)
            option_profit_pct = max(option_profit_pct, -1.0) 
            snowball += (snowball * option_profit_pct)
            if option_profit_pct > 0: wins += 1

        # EXIT LONG PUT: Momentum rises (RSI > 100)
        elif holding_put and float(total_rsis[i]) > 100:
            holding_put = False
            # Puts make money when the stock goes DOWN
            stock_move_pct = (entry_price - price) / entry_price 
            option_profit_pct = stock_move_pct * OPTIONS_LEVERAGE
            option_profit_pct = max(option_profit_pct, -1.0)
            snowball += (snowball * option_profit_pct)
            if option_profit_pct > 0: wins += 1

    print(f"[RESULTS] Total Trades Taken (over 3 Years): {total_trades}")
    if total_trades > 0:
        print(f"[RESULTS] True Win Rate: {(wins/total_trades)*100:.1f}%")
    print(f"[RESULTS] Starting Capital: $5,000.00")
    print(f"[RESULTS] Final Options Snowball: ${snowball:,.2f}")

run_3_year_options_backtest()
