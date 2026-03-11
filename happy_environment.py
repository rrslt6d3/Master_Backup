import gymnasium as gym
from gymnasium import spaces
import numpy as np
import pandas as pd

class CustomTradingEnv(gym.Env):
    """A Custom Trading Environment for Reinforcement Learning with Real Fees"""
    metadata = {'render_modes': ['human']}

    def __init__(self, df, initial_balance=10000.0):
        super(CustomTradingEnv, self).__init__()
        self.df = df
        self.initial_balance = initial_balance
        
        # Binance and Oanda have small fees to trade. We will use 0.1% for safety.
        self.trading_fee = 0.001 
        
        # Actions: 0 = Hold, 1 = Buy, 2 = Sell
        self.action_space = spaces.Discrete(3)
        
        # What the bot sees: [Price, RSI_14, SMA_50, ATRr_14, Balance, Crypto Held]
        self.observation_space = spaces.Box(
            low=-np.inf, 
            high=np.inf, 
            shape=(6,),
            dtype=np.float32
        )

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        self.balance = self.initial_balance
        self.net_worth = self.initial_balance
        self.highest_net_worth = self.initial_balance # New memory to track the best days!
        self.crypto_held = 0.0
        self.current_step = 0
        return self._next_observation(), {}

    def _next_observation(self):
        current_data = self.df.iloc[self.current_step]
        obs = np.array([
            current_data['close'],
            current_data['RSI_14'],  
            current_data['SMA_50'],  
            current_data['ATRr_14'], 
            self.balance,
            self.crypto_held
        ], dtype=np.float32)
        return obs

    def step(self, action):
        current_price = self.df.iloc[self.current_step]['close']
        
        # 1. Execute the Bot's Action with Real Fees!
        if action == 1: # BUY
            amount_to_invest = self.balance * 0.10
            if amount_to_invest > 0:
                # We subtract the small fee so the bot learns it isn't free to trade
                fee = amount_to_invest * self.trading_fee
                actual_investment = amount_to_invest - fee
                
                self.crypto_held += actual_investment / current_price
                self.balance -= amount_to_invest
                
        elif action == 2: # SELL
            if self.crypto_held > 0:
                sale_value = self.crypto_held * current_price
                # We subtract the fee when selling too!
                fee = sale_value * self.trading_fee
                actual_cash = sale_value - fee
                
                self.balance += actual_cash
                self.crypto_held = 0.0

        # 2. Calculate New Net Worth
        self.net_worth = self.balance + (self.crypto_held * current_price)
        self.current_step += 1
        
        # 3. The Strict Teacher: Our Advanced Safety Reward Function
        # We track the highest wealth. If the bot loses money from its peak, it is a Drawdown.
        if self.net_worth > self.highest_net_worth:
            self.highest_net_worth = self.net_worth
            
        drawdown = self.highest_net_worth - self.net_worth
        profit = self.net_worth - self.initial_balance
        
        if profit > 0 and drawdown == 0:
            # Big treat for making money and keeping it safe!
            reward = profit * 1.5 
        elif drawdown > 0:
            # A gentle but firm penalty for losing ground. It learns to be careful!
            reward = -drawdown * 2.0 
        else:
            reward = 0.0 
            
        # 4. Check if practice is over
        terminated = self.net_worth <= 0 or self.current_step >= len(self.df) - 1
        truncated = False
        
        return self._next_observation(), reward, terminated, truncated, {'net_worth': self.net_worth}