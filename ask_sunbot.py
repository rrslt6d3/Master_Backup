import yfinance as yf
import pandas_ta as ta
import numpy as np
from stable_baselines3 import PPO

print("Waking up the Genius Sunbot3...")

# 1. We load the brilliant Masterclass brain!
model = PPO.load("sunbot3_brain")

# 2. We ask the internet for the last 60 days of data. 
# (We need at least 50 days just to calculate the 50-Day Moving Average!)
bitcoin = yf.Ticker('BTC-USD')
df = bitcoin.history(period='60d')
df['close'] = df['Close']

# 3. We calculate the exact same Genius Math the bot learned in training
df.ta.rsi(length=14, append=True)
df.ta.sma(length=50, append=True)
df.ta.atr(length=14, append=True)

# 4. We isolate the VERY LAST ROW (Today's actual live data)
latest_data = df.iloc[-1]

current_price = latest_data['close']
current_rsi = latest_data['RSI_14']
current_sma = latest_data['SMA_50']
current_atr = latest_data['ATRr_14']

# 5. We show the bot what is happening [Price, RSI, SMA, ATR, Balance, Crypto]
obs = np.array([current_price, current_rsi, current_sma, current_atr, 10000.0, 0.0], dtype=np.float32)

# 6. We ask the bot for its highly trained expert advice!
action, _ = model.predict(obs)

print("--------------------------------------------------")
print(f"Current Bitcoin Price Today: ${current_price:,.2f}")
print(f"Current RSI (Momentum): {current_rsi:.2f}")
print(f"50-Day Trend (SMA): ${current_sma:,.2f}")
print("--------------------------------------------------")

# 7. Sunbot3 gives us its answer based on 10 years of experience!
if action == 1:
    print("🤖 Sunbot3 says: BUY! The momentum and trend look safe.")
elif action == 2:
    print("🤖 Sunbot3 says: SELL! It is time to protect our capital from the fees.")
else:
    print("🤖 Sunbot3 says: HOLD! The market is too risky or sideways. Be patient.")
print("--------------------------------------------------")