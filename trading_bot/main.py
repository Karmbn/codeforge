import time
import MetaTrader5 as mt5
from trading_bot.mt5_integration.connector import MT5Connector
from trading_bot.mt5_integration.trader import MT5Trader
from trading_bot.indicators.calculator import IndicatorCalculator
from trading_bot.strategies.trend_follower import TrendFollowerStrategy
from trading_bot.utils.logger import logger
from trading_bot import config

def main():
    """
    The main function to run the trading bot.
    """
    connector = MT5Connector()
    trader = MT5Trader()
    strategy = TrendFollowerStrategy()

    if not connector.connect():
        logger.error("Failed to connect to MetaTrader 5. Exiting.")
        return

    try:
        while True:
            # Check for open positions for the symbol
            positions = mt5.positions_get(symbol=config.SYMBOL)
            is_position_open = len(positions) > 0

            # Fetch market data
            market_data = connector.get_market_data(
                config.SYMBOL,
                mt5.TIMEFRAME_H1,  # Using MT5 constant for timeframe
                100  # Fetch 100 candles
            )

            if market_data is None or market_data.empty:
                logger.warning("Could not fetch market data. Retrying in 60 seconds.")
                time.sleep(60)
                continue

            # Calculate indicators
            data_with_indicators = IndicatorCalculator.add_rsi(market_data)
            data_with_indicators = IndicatorCalculator.add_macd(data_with_indicators)

            # Get trading signal
            signal = strategy.get_signal(data_with_indicators)

            # Execute trade based on signal, only if no position is currently open
            if not is_position_open:
                if signal == "buy":
                    trader.place_order(
                        order_type=mt5.ORDER_TYPE_BUY,
                        symbol=config.SYMBOL,
                        volume=config.VOLUME,
                        sl_points=config.SL_POINTS,
                        tp_points=config.TP_POINTS
                    )
                elif signal == "sell":
                    trader.place_order(
                        order_type=mt5.ORDER_TYPE_SELL,
                        symbol=config.SYMBOL,
                        volume=config.VOLUME,
                        sl_points=config.SL_POINTS,
                        tp_points=config.TP_POINTS
                    )
            else:
                logger.info(f"A position is already open for {config.SYMBOL}. Holding.")

            # Wait for the next candle
            logger.info("Waiting for the next candle...")
            time.sleep(3600)  # Wait for 1 hour

    except KeyboardInterrupt:
        logger.info("Bot stopped by user.")
    finally:
        connector.disconnect()
        logger.info("Bot shutdown complete.")

if __name__ == "__main__":
    main()
