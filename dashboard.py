import streamlit as st
import yfinance as yf
import pandas_ta as ta
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import ccxt
import config
import os
import datetime

# ==========================================
# 🎨 Part 1: Magnificent Theme & CSS
# ==========================================
st.set_page_config(page_title="Sunbot3 Command Center", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
    .stApp { background-color: #020B16; color: #E6F1FF; }
    h1, h2, h3 { color: #00FFFF; font-family: 'Montserrat', sans-serif; text-shadow: 0 0 10px #00FFFF, 0 0 20px #00FFFF; }
    div[data-testid="stMetric"] { background-color: #06152B; border: 1px solid #102A43; border-radius: 10px; padding: 15px !important; color: #64FFDA; box-shadow: 0 4px 15px rgba(0,255,255,0.05); }
    div[data-testid="stMetricValue"] { color: #00FF88 !important; } 
    div[data-testid="stMetricDelta"] > div { color: #E6F1FF !important; }
    div[data-testid="stDataFrame"] { background-color: #06152B; border-radius: 10px; border: 1px solid #102A43; }
    
    /* Sleek table styling to match the ULTRA look */
    .dataframe { font-family: 'Montserrat', sans-serif !important; }
</style>
""", unsafe_allow_html=True)

st.title("☀️ Sunbot3 Master Command Center")
st.write("Welcome to your ultra-professional, completely safe glass window into your Dual Markets (1-Day View).")

# ==========================================
# 🧠 Part 2: Advanced Strategy & Math Engine
# ==========================================
@st.cache_data
def analyze_asset_complete(ticker, name):
    data = yf.download(ticker, period="3y", interval="1d", progress=False)
    if data.empty: return None, pd.DataFrame(), {}, [], []
    
    close_data = data['Close'].iloc[:, 0] if isinstance(data.columns, pd.MultiIndex) else data['Close']
    df = pd.DataFrame({'Close': close_data})
    
    df['EMA_50'] = ta.ema(df['Close'], length=50)
    df.dropna(inplace=True)

    closes, emas, dates = df['Close'].tolist(), df['EMA_50'].tolist(), df.index.tolist()
    holding, buy_price, buy_date, trades, buy_markers, sell_markers = False, 0.0, None, [], [], []
    snowball = 1000.0 
    
    for i in range(1, len(closes)):
        price, ema, date = float(closes[i]), float(emas[i]), dates[i]
        prev_price, prev_ema = float(closes[i-1]), float(emas[i-1])
        
        if not holding and prev_price <= prev_ema and price > ema:
            holding, buy_price, buy_date = True, price, date
            buy_markers.append({"date": date, "price": price})
            
        elif holding and price < ema:
            holding = False
            profit_pct = (price - buy_price) / buy_price
            snowball += (snowball * profit_pct)
            trades.append({
                "Entry Date": buy_date.strftime('%Y-%m-%d'), 
                "Exit Date": date.strftime('%Y-%m-%d'),
                "Entry Price": f"${buy_price:,.2f}", 
                "Exit Price": f"${price:,.2f}",
                "Profit % raw": profit_pct, 
                "Profit %": f"{profit_pct * 100:.2f}%"
            })
            sell_markers.append({"date": date, "price": price})

    df['Signal'] = np.where(df['Close'] > df['EMA_50'], 1, 0)
    df['Signal'] = df['Signal'].shift(1)
    df['Returns'] = df['Close'].pct_change()
    df['StrategyReturns'] = df['Returns'] * df['Signal']
    
    daily_sharpe = df['StrategyReturns'].mean() / df['StrategyReturns'].std()
    annualized_sharpe = daily_sharpe * np.sqrt(252)

    trades_df = pd.DataFrame(trades)
    stats = {}
    if not trades_df.empty:
        stats['Total 3Y Profit'] = f"{((snowball - 1000) / 1000) * 100:.2f}%"
        wins_df = trades_df[trades_df['Profit % raw'] > 0]
        stats['Win Rate'] = f"{(len(wins_df) / len(trades_df)) * 100:.1f}%"
        stats['Sharpe Ratio'] = f"{annualized_sharpe:.2f}"
        gross_profit = wins_df['Profit % raw'].sum()
        gross_loss = abs(trades_df[trades_df['Profit % raw'] < 0]['Profit % raw'].sum())
        stats['Profit Factor'] = f"{gross_profit / gross_loss:.2f}" if gross_loss > 0 else "99.9"
        stats['Total Trades'] = len(trades_df)
    
    return df, trades_df, stats, buy_markers, sell_markers

# ==========================================
# 🌟 Part 3: Data Gathering & Global Abundance
# ==========================================
@st.cache_data(ttl=60) 
def fetch_live_usdt_balance():
    try:
        exchange = ccxt.binance({'apiKey': config.BINANCE_API_KEY, 'secret': config.BINANCE_SECRET_KEY, 'options': {'defaultType': 'spot'}})
        return f"${exchange.fetch_balance().get('USDT', {}).get('free', 0):,.2f}"
    except Exception:
        return "RESTING..."

st.markdown("## 📊 Global Abundance Overview")
total_pl_col, global_status_col = st.columns(2)
total_pl_col.metric("LIVE CRYPTO USDT BALANCE", fetch_live_usdt_balance())
global_status_col.markdown("### 🟢 BOTH BOTS ONLINE | PAPER TRADING")
st.markdown("---")

crypto_assets = {"BTC-USD": "Bitcoin", "ETH-USD": "Ethereum", "SOL-USD": "Solana", "XRP-USD": "XRP"}
global_assets = {"GC=F": "Gold", "^GSPC": "S&P 500", "EURUSD=X": "Euro/US Dollar"}
all_assets = {**crypto_assets, **global_assets}

master_stats = []
master_trades_list = []
chart_data = {}

# Quietly gather all the wisdom first
for ticker, name in all_assets.items():
    df, trades_df, stats, buys, sells = analyze_asset_complete(ticker, name)
    chart_data[name] = {"df": df, "buys": buys, "sells": sells, "trades": trades_df}
    
    if stats:
        stats['Asset'] = name
        master_stats.append(stats)
    
    if not trades_df.empty:
        tdf = trades_df.copy()
        tdf['Asset'] = name
        master_trades_list.append(tdf)

# ==========================================
# 📖 Part 4: The Master Ledgers (Tables)
# ==========================================
st.markdown("<h2 style='color: #64FFDA;'>📋 Master Asset Portfolio</h2>", unsafe_allow_html=True)
if master_stats:
    stats_df = pd.DataFrame(master_stats)
    # Arrange the columns perfectly
    stats_df = stats_df[['Asset', 'Total 3Y Profit', 'Win Rate', 'Profit Factor', 'Sharpe Ratio', 'Total Trades']]
    st.dataframe(stats_df, hide_index=True, use_container_width=True)

st.markdown("<h2 style='color: #64FFDA; margin-top: 30px;'>⚡ LIVE FEED (Master Trade Book)</h2>", unsafe_allow_html=True)
if master_trades_list:
    combined_trades = pd.concat(master_trades_list, ignore_index=True)
    # Sort so the newest trades are always at the top
    combined_trades = combined_trades.sort_values(by='Exit Date', ascending=False)
    
    # Format to look exactly like your ULTRA V19 screenshot
    feed_df = combined_trades[['Exit Date', 'Asset', 'Entry Date', 'Entry Price', 'Exit Price', 'Profit %']]
    feed_df.columns = ['TIME (EXIT)', 'SYM', 'TIME (ENTRY)', 'ENTRY PRICE', 'EXIT PRICE', 'P&L']
    
    st.dataframe(feed_df, hide_index=True, use_container_width=True)
else:
    st.info("The Master Book is perfectly clean. Waiting for the first harvest.")

st.markdown("---")

# ==========================================
# 🌱 Part 5: The Inner Sanctums (Charts)
# ==========================================
st.markdown("<h1 style='color: #FFD700; text-align: center; margin-top: 40px;'>🌱 The Crypto Garden</h1>", unsafe_allow_html=True)
for ticker, name in crypto_assets.items():
    data = chart_data[name]
    df, buys, sells = data['df'], data['buys'], data['sells']
    
    if df is not None:
        st.markdown(f"### 🚀 {name} ({ticker})")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=df.index, y=df['Close'], mode='lines', name='Price', line=dict(color='#00E0FF', width=2)))
        fig.add_trace(go.Scatter(x=df.index, y=df['EMA_50'], mode='lines', name='50-Day Wise Captain', line=dict(color='#00FF88', dash='dash')))
        
        buy_df, sell_df = pd.DataFrame(buys), pd.DataFrame(sells)
        if not buy_df.empty: fig.add_trace(go.Scatter(x=buy_df['date'], y=buy_df['price'], mode='markers', name='RADIANT JUMP (Buy)', marker=dict(color='#FFD700', size=10, symbol='triangle-up', line=dict(color='#E6F1FF', width=1))))
        if not sell_df.empty: fig.add_trace(go.Scatter(x=sell_df['date'], y=sell_df['price'], mode='markers', name='SAFE HARVEST (Sell)', marker=dict(color='#FF1744', size=10, symbol='triangle-down', line=dict(color='#E6F1FF', width=1))))
            
        fig.update_layout(plot_bgcolor='#020B16', paper_bgcolor='#020B16', font=dict(color='#E6F1FF'), xaxis=dict(gridcolor='#102A43'), yaxis=dict(gridcolor='#102A43'), margin=dict(l=20, r=20, t=20, b=20), height=400)
        st.plotly_chart(fig, use_container_width=True)

st.markdown("---")
st.markdown("<h1 style='color: #00FF88; text-align: center; margin-top: 40px;'>🌍 The Global Garden</h1>", unsafe_allow_html=True)
for ticker, name in global_assets.items():
    data = chart_data[name]
    df, buys, sells = data['df'], data['buys'], data['sells']
    
    if df is not None:
        st.markdown(f"### 🚀 {name} ({ticker})")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=df.index, y=df['Close'], mode='lines', name='Price', line=dict(color='#00E0FF', width=2)))
        fig.add_trace(go.Scatter(x=df.index, y=df['EMA_50'], mode='lines', name='50-Day Wise Captain', line=dict(color='#00FF88', dash='dash')))
        
        buy_df, sell_df = pd.DataFrame(buys), pd.DataFrame(sells)
        if not buy_df.empty: fig.add_trace(go.Scatter(x=buy_df['date'], y=buy_df['price'], mode='markers', name='RADIANT JUMP (Buy)', marker=dict(color='#FFD700', size=10, symbol='triangle-up', line=dict(color='#E6F1FF', width=1))))
        if not sell_df.empty: fig.add_trace(go.Scatter(x=sell_df['date'], y=sell_df['price'], mode='markers', name='SAFE HARVEST (Sell)', marker=dict(color='#FF1744', size=10, symbol='triangle-down', line=dict(color='#E6F1FF', width=1))))
            
        fig.update_layout(plot_bgcolor='#020B16', paper_bgcolor='#020B16', font=dict(color='#E6F1FF'), xaxis=dict(gridcolor='#102A43'), yaxis=dict(gridcolor='#102A43'), margin=dict(l=20, r=20, t=20, b=20), height=400)
        st.plotly_chart(fig, use_container_width=True)

# ==========================================
# 📖 Part 6: Today's Radiant Actions
# ==========================================
st.markdown("---")
st.markdown("## 📖 Today's Radiant Actions (Both Gardens)")
st.write("Your dashboard is filtering both diaries to only show actual harvests and jumps from today.")

today_date = datetime.datetime.now().strftime("%Y-%m-%d")
action_words = ["PAPER SIGNAL", "Harvesting", "Snowball", "Bungee", "SIGNAL:", "ordering", "practiced"]
todays_actions = []

if os.path.exists("Sunbot_Trade_Log.txt"):
    with open("Sunbot_Trade_Log.txt", "r") as file:
        todays_actions.extend([line for line in file.readlines() if today_date in line and any(word in line for word in action_words)])

if os.path.exists("Oanda_Trade_Log.txt"):
    with open("Oanda_Trade_Log.txt", "r") as file:
        todays_actions.extend([line for line in file.readlines() if today_date in line and any(word in line for word in action_words)])

if todays_actions:
    st.code("".join(todays_actions), language="text")
else:
    st.info("🌱 Both gardens are resting peacefully today. No harvests or jumps were required.")
