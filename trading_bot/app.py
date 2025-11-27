from flask import Flask, render_template, jsonify
import threading
from trading_bot import main as bot_main
from trading_bot import config

app = Flask(__name__)

# --- State Management ---
bot_thread = None

def get_bot_status():
    if bot_thread and bot_thread.is_alive():
        return "Running"
    return "Stopped"

@app.route('/')
def index():
    """Renders the main control panel page, fetching live data."""
    account_info = None
    open_positions = []

    # Attempt to fetch live data if the bot is running
    # Note: This is a simplified approach. For production, a shared data cache or message queue
    # between the bot and the web app would be more robust.
    status = get_bot_status()
    if status == "Running":
        try:
            # Create a temporary connector to fetch data for the dashboard
            connector, trader = bot_main.get_platform_components()
            if connector.connect():
                if config.PLATFORM == 'mt5':
                    # MT5 provides balance and equity directly
                    acc_info_raw = connector.get_account_info()
                    if acc_info_raw:
                         account_info = {'balance': acc_info_raw.balance, 'equity': acc_info_raw.equity}
                elif config.PLATFORM == 'binance':
                    # For Binance, we can get the balance of the quote asset (e.g., USDT)
                    quote_asset = connector.client.get_symbol_info(config.SYMBOL)['quoteAsset']
                    balance_raw = connector.client.get_asset_balance(asset=quote_asset)
                    if balance_raw:
                        account_info = {'balance': float(balance_raw['free']), 'equity': float(balance_raw['free'])}

                positions_raw = trader.get_open_positions(config.SYMBOL)
                # Normalize position data for the template
                for pos in positions_raw:
                    if config.PLATFORM == 'mt5':
                        open_positions.append({
                            'symbol': pos.symbol,
                            'type': pos.type, # 0 for Buy, 1 for Sell
                            'volume': pos.volume,
                            'profit': pos.profit
                        })
                    elif config.PLATFORM == 'binance': # From our mocked-up position in BinanceTrader
                         open_positions.append({
                            'symbol': pos['symbol'],
                            'type': 0, # Always Buy for spot balance
                            'volume': pos['volume'],
                            'profit': 0.0 # Profit calculation is complex for spot and not included here
                        })
                connector.disconnect()
        except Exception as e:
            print(f"Error fetching live data for dashboard: {e}")

    return render_template(
        'index.html',
        bot_status=status,
        platform=config.PLATFORM,
        strategy=config.STRATEGY,
        symbol=config.SYMBOL,
        account_info=account_info,
        open_positions=open_positions
    )

@app.route('/start', methods=['POST'])
def start_bot_route():
    """Starts the trading bot in a background thread."""
    global bot_thread
    if not (bot_thread and bot_thread.is_alive()):
        bot_thread = threading.Thread(target=bot_main.run_bot, name="TradingBot")
        bot_thread.start()
        return jsonify({"status": "Bot started successfully!"})
    return jsonify({"status": "Bot is already running."})

@app.route('/stop', methods=['POST'])
def stop_bot_route():
    """Signals the bot to stop."""
    global bot_thread
    if bot_thread and bot_thread.is_alive():
        bot_main.stop_bot()
        bot_thread.join(timeout=10) # Wait for the thread to finish
        bot_thread = None
        return jsonify({"status": "Bot stopped successfully."})
    return jsonify({"status": "Bot is not running."})

def run_app():
    app.run(host='0.0.0.0', port=5001, debug=False)

if __name__ == '__main__':
    run_app()
