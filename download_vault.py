import yfinance as yf
import pandas_ta as ta
import pandas as pd

print("Opening the 25-Year Vault for all assets...")

# These are the exact, professional ticker symbols for your empire
assets = {
    'SP500': '^GSPC',
    'Gold': 'GC=F',
    'Forex_EURUSD': 'EURUSD=X',
    'Bitcoin': 'BTC-USD'
}

for name, ticker in assets.items():
    print(f"Downloading maximum historical data for {name} ({ticker})...")
    
    # We use 'max' to pull every single year available!
    data = yf.Ticker(ticker)
    df = data.history(period='max')
    
    # Make sure the close column is perfectly named for Sunbot3
    df['close'] = df['Close']
    
    print(f"Calculating Genius Math for {name}...")
    # Calculate RSI, Moving Average, and Volatility
    df.ta.rsi(length=14, append=True)
    df.ta.sma(length=50, append=True)
    df.ta.atr(length=14, append=True)
    
    # Clean up any empty rows so the bot is perfectly safe
    df = df.dropna()
    
    # Save it to a permanent CSV file!
    filename = f"{name}_data.csv"
    df.to_csv(filename)
    print(f"Perfectly saved {len(df)} days of data into {filename}!\n")

print("--------------------------------------------------")
print("All massive history books are perfectly downloaded and saved!")
print("--------------------------------------------------")