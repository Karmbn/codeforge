import os

# MetaTrader 5 Connection Details
# It is recommended to use environment variables for sensitive data.
# Set these variables in your operating system:
# export MT5_LOGIN="your_login"
# export MT5_PASSWORD="your_password"
# export MT5_SERVER="your_server"

MT5_LOGIN = int(os.getenv("MT5_LOGIN", "123456"))  # Replace with your account number or set env var
MT5_PASSWORD = os.getenv("MT5_PASSWORD", "YOUR_PASSWORD")  # Replace with your password or set env var
MT5_SERVER = os.getenv("MT5_SERVER", "YOUR_SERVER")  # Replace with your server name or set env var

# Trading Parameters
SYMBOL = "EURUSD"
TIMEFRAME = "H1"  # 1-hour timeframe (Note: This is set in main.py using mt5 constants)
VOLUME = 0.1  # Trading volume in lots
SL_POINTS = 100  # Stop Loss in points
TP_POINTS = 200  # Take Profit in points
