import os

# --- General Bot Configuration ---
# Select the trading platform: 'mt5', 'mt4', or 'binance'
PLATFORM = os.getenv("PLATFORM", "mt4").lower()

# Select the trading strategy: 'trend_follower' or 'ichimoku'
STRATEGY = os.getenv("STRATEGY", "ichimoku").lower()

# --- MetaTrader 5 Connection Details ---
# Required only if PLATFORM is 'mt5'
MT5_LOGIN = int(os.getenv("MT5_LOGIN", "123456"))
MT5_PASSWORD = os.getenv("MT5_PASSWORD", "YOUR_PASSWORD")
MT5_SERVER = os.getenv("MT5_SERVER", "YOUR_SERVER")

# --- MetaTrader 4 Connection Details ---
# These are the ports the MQL4 EA Bridge will listen on.
# Make sure they match the EA's input parameters.
MT4_REP_PORT = "5555"
MT4_PUB_PORT = "5556"

# --- Binance Connection Details ---
# Required only if PLATFORM is 'binance'
BINANCE_API_KEY = os.getenv("BINANCE_API_KEY", "YOUR_API_KEY")
BINANCE_API_SECRET = os.getenv("BINANCE_API_SECRET", "YOUR_API_SECRET")
BINANCE_TESTNET = os.getenv("BINANCE_TESTNET", "True").lower() in ('true', '1', 't')

# --- Trading Parameters ---
# These parameters are adjusted based on the selected platform.
if PLATFORM == 'binance':
    SYMBOL = "BTCUSDT"
    VOLUME = 0.001
    SL_PERCENTAGE = 1.0
    TP_PERCENTAGE = 2.0
elif PLATFORM in ['mt5', 'mt4']:
    SYMBOL = "EURUSD"
    VOLUME = 0.01 # Adjusted default for MT4/5
    SL_POINTS = 100
    TP_POINTS = 200

# Platform-agnostic timeframe
TIMEFRAME = "1H"
