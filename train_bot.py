import pandas as pd
import yfinance as yf
import pandas_ta as ta
from stable_baselines3 import PPO
from happy_environment import CustomTradingEnv

print("Fetching 10 years of real history books for Sunbot3...")

# 1. We download the maximum available Bitcoin data (approx. 10 years back to 2014)
bitcoin = yf.Ticker('BTC-USD')
df = bitcoin.history(period='max')
df['close'] = df['Close']

print("Calculating Genius-Level Math...")

# 2. THE SMARTER EYES (Real Technical Analysis)
df.ta.rsi(length=14, append=True)
df.ta.sma(length=50, append=True)
df.ta.atr(length=14, append=True)

# 3. Clean up the data so the math works perfectly
df = df.dropna()

# 4. Set up the strict, realistic playground
env = CustomTradingEnv(df)

# We use the smart learning brain
model = PPO("MlpPolicy", env, verbose=1)

print("Starting the 500,000-step Masterclass practice session.")
print("Grab a coffee, this will take a few minutes!")

# 5. We let it practice for 500,000 steps to master the strict rules!
model.learn(total_timesteps=500000)

# 6. Save the genius brain
model.save("sunbot3_brain")
print("Masterclass finished! The Genius brain has been saved perfectly!")