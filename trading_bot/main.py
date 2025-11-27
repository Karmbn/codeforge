import time
import threading
from trading_bot import config
from trading_bot.utils.logger import logger

# --- Dynamic Imports for Strategies ---
from trading_bot.indicators.calculator import IndicatorCalculator
from trading_bot.strategies.trend_follower import TrendFollowerStrategy
from trading_bot.strategies.ichimoku_strategy import IchimokuStrategy

# --- Bot State ---
stop_event = threading.Event()

def get_platform_components():
    """Factory function to dynamically import and get platform components."""
    if config.PLATFORM == 'mt5':
        from trading_bot.platforms.mt5.connector import MT5Connector
        from trading_bot.platforms.mt5.trader import MT5Trader
        return MT5Connector(), MT5Trader()
    elif config.PLATFORM == 'mt4':
        from trading_bot.platforms.mt4.connector import MT4Connector
        from trading_bot.platforms.mt4.trader import MT4Trader
        connector = MT4Connector(rep_port=config.MT4_REP_PORT, pub_port=config.MT4_PUB_PORT)
        trader = MT4Trader(connector=connector)
        return connector, trader
    elif config.PLATFORM == 'binance':
        from trading_bot.platforms.binance.connector import BinanceConnector
        from trading_bot.platforms.binance.trader import BinanceTrader
        connector = BinanceConnector()
        connector.connect()
        trader = BinanceTrader(client=connector.client)
        return connector, trader
    else:
        raise ValueError(f"Unsupported platform: {config.PLATFORM}")

def get_strategy():
    """Factory function to get the selected strategy instance."""
    if config.STRATEGY == 'trend_follower':
        return TrendFollowerStrategy()
    elif config.STRATEGY == 'ichimoku':
        return IchimokuStrategy()
    else:
        raise ValueError(f"Unsupported strategy: {config.STRATEGY}")

def run_bot():
    """The main function to run the trading bot logic."""
    logger.info(f"Starting bot for platform: {config.PLATFORM}, strategy: {config.STRATEGY}")
    stop_event.clear()

    try:
        connector, trader = get_platform_components()
        strategy = get_strategy()
    except (ValueError, ImportError, Exception) as e:
        logger.error(f"Failed to initialize bot components: {e}")
        return

    # Connection is now handled within get_platform_components for Binance,
    # so we only need to connect if it's not already connected (like for MT5).
    if not connector.connected and not connector.connect():
        logger.error("Failed to connect to the platform. Exiting bot thread.")
        return

    try:
        while not stop_event.is_set():
            logger.info(f"Fetching market data for {config.SYMBOL}...")
            market_data = connector.get_market_data(
                config.SYMBOL, config.TIMEFRAME, 100
            )

            if market_data is None or market_data.empty:
                logger.warning("Could not fetch market data. Retrying in 60 seconds.")
                time.sleep(60)
                continue

            if config.STRATEGY == 'trend_follower':
                data_with_indicators = IndicatorCalculator.add_rsi(market_data)
                data_with_indicators = IndicatorCalculator.add_macd(data_with_indicators)
            elif config.STRATEGY == 'ichimoku':
                data_with_indicators = IndicatorCalculator.add_ichimoku(market_data)

            signal = strategy.get_signal(data_with_indicators)
            open_positions = trader.get_open_positions(config.SYMBOL)

            if not open_positions:
                if signal in ["buy", "sell"]:
                    logger.info(f"Signal '{signal}' received. Placing order.")
                    if config.PLATFORM == 'binance':
                        trader.place_order(signal, config.SYMBOL, config.VOLUME, config.SL_PERCENTAGE, config.TP_PERCENTAGE)
                    else: # MT5
                        trader.place_order(signal, config.SYMBOL, config.VOLUME, config.SL_POINTS, config.TP_POINTS)
                else:
                    logger.info("Hold signal. No new positions will be opened.")
            else:
                logger.info(f"Position already open for {config.SYMBOL}. Holding.")

            logger.info("Waiting for the next candle...")
            stop_event.wait(3600)

    except Exception as e:
        logger.error(f"An unexpected error occurred in the bot loop: {e}", exc_info=True)
    finally:
        connector.disconnect()
        logger.info("Bot has stopped.")

def stop_bot():
    """Signals the bot to stop."""
    logger.info("Stop signal received. The bot will shut down after the current cycle.")
    stop_event.set()

if __name__ == '__main__':
    run_bot_thread = threading.Thread(target=run_bot, name="TradingBot")
    run_bot_thread.start()
    try:
        while run_bot_thread.is_alive():
            run_bot_thread.join(1)
    except KeyboardInterrupt:
        stop_bot()
        run_bot_thread.join()
    logger.info("Main thread exiting.")
