from flask import Flask, render_template, jsonify
import threading
from trading_bot import main as bot_main
from trading_bot import config

app = Flask(__name__)

bot_thread = None

def get_bot_status():
    return "Running" if bot_thread and bot_thread.is_alive() else "Stopped"

@app.route('/')
def index():
    """Renders the main control panel page, fetching live data."""
    account_info = None
    open_positions = []
    status = get_bot_status()

    # Only fetch live data if the bot is running to avoid unnecessary connections
    if status == "Running":
        try:
            connector, trader = bot_main.get_platform_components()
            if connector.connect():
                # Fetch account info based on platform
                if config.PLATFORM == 'mt5':
                    acc_info_raw = connector.get_account_info()
                    if acc_info_raw:
                        account_info = {'balance': acc_info_raw.balance, 'equity': acc_info_raw.equity}
                elif config.PLATPLATFORM == 'mt4':
                    # This now calls the real implementation in the connector
                    account_info = connector.get_account_info()
                elif config.PLATFORM == 'binance':
                    quote_asset = connector.client.get_symbol_info(config.SYMBOL)['quoteAsset']
                    balance_raw = connector.client.get_asset_balance(asset=quote_asset)
                    if balance_raw:
                        account_info = {'balance': float(balance_raw['free']), 'equity': float(balance_raw['free'])}

                # Fetch and normalize open positions
                positions_raw = trader.get_open_positions(config.SYMBOL)
                for pos in positions_raw:
                    if config.PLATFORM in ['mt5', 'mt4']:
                        open_positions.append({
                            'symbol': pos.get('symbol', 'N/A'),
                            'type': pos.get('type', -1), # 0=Buy, 1=Sell
                            'volume': pos.get('volume', 0.0),
                            'profit': pos.get('profit', 0.0)
                        })
                    elif config.PLATFORM == 'binance':
                        open_positions.append({
                            'symbol': pos['symbol'],
                            'type': 0, # Spot balance is always a 'buy' position
                            'volume': pos['volume'],
                            'profit': 0.0 # Profit is not calculated for simple balance check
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
    global bot_thread
    if not (bot_thread and bot_thread.is_alive()):
        bot_thread = threading.Thread(target=bot_main.run_bot, name="TradingBot")
        bot_thread.start()
        return jsonify({"status": "Bot started successfully!"})
    return jsonify({"status": "Bot is already running."})

@app.route('/stop', methods=['POST'])
def stop_bot_route():
    global bot_thread
    if bot_thread and bot_thread.is_alive():
        bot_main.stop_bot()
        bot_thread.join(timeout=10)
        bot_thread = None
        return jsonify({"status": "Bot stopped successfully."})
    return jsonify({"status": "Bot is not running."})

def run_app():
    app.run(host='0.0.0.0', port=5001, debug=False)

if __name__ == '__main__':
    run_app()
