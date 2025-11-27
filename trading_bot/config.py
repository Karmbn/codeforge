import os

# --- General Bot Configuration ---
# Select the trading platform: 'mt5' or 'binance'
PLATFORM = os.getenv("PLATFORM", "binance").lower()

# Select the trading strategy: 'trend_follower' or 'ichimoku'
STRATEGY = os.getenv("STRATEGY", "ichimoku").lower()

# --- MetaTrader 5 Connection Details ---
# Required only if PLATFORM is 'mt5'
# export MT5_LOGIN="your_login"
# export MT5_PASSWORD="your_password"
# export MT5_SERVER="your_server"
MT5_LOGIN = int(os.getenv("MT5_LOGIN", "123456"))
MT5_PASSWORD = os.getenv("MT5_PASSWORD", "YOUR_PASSWORD")
MT5_SERVER = os.getenv("MT5_SERVER", "YOUR_SERVER")

# --- Binance Connection Details ---
# Required only if PLATFORM is 'binance'
# export BINANCE_API_KEY="your_api_key"
# export BINANCE_API_SECRET="your_api_secret"
BINANCE_API_KEY = os.getenv("BINANCE_API_KEY", "YOUR_API_KEY")
BINANCE_API_SECRET = os.getenv("BINANCE_API_SECRET", "YOUR_API_SECRET")
# Use Binance Testnet (True) or Live (False) by setting the env var. Defaults to True.
BINANCE_TESTNET = os.getenv("BINANCE_TESTNET", "True").lower() in ('true', '1', 't')

# --- Trading Parameters ---
# These parameters are adjusted based on the selected platform.
if PLATFORM == 'binance':
    SYMBOL = "BTCUSDT"
    VOLUME = 0.001  # Example: 0.001 BTC
    # For Binance, we'll use percentages for SL/TP
    SL_PERCENTAGE = 1.0  # Stop Loss as a 1.0% drop from entry price
    TP_PERCENTAGE = 2.0   # Take Profit as a 2.0% rise from entry price
else: # Default to MT5 settings
    SYMBOL = "EURUSD"
    VOLUME = 0.1  # 0.1 lots
    # For MT5, we use points
    SL_POINTS = 100
    TP_POINTS = 200

# Platform-agnostic timeframe (e.g., '1M', '5M', '1H', '4H', '1D')
TIMEFRAME = "1H"
