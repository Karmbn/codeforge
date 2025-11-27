from trading_bot.utils.logger import logger
from trading_bot.strategies.base_strategy import BaseStrategy
import pandas as pd

class TrendFollowerStrategy(BaseStrategy):
    def get_signal(self, df: pd.DataFrame):
        """
        Generates a trading signal based on the latest data in the DataFrame.
        """
        if df.shape[0] < 1:
            return "hold"

        try:
            latest_data = df.iloc[-1]

            # Define strategy conditions
            macd_line = latest_data['MACD_12_26_9']
            macd_signal = latest_data['MACDs_12_26_9']
            rsi = latest_data['RSI_14']

            # Buy condition: MACD crossover and RSI above 50
            if macd_line > macd_signal and rsi > 50:
                logger.info("Trend Follower Buy signal generated.")
                return "buy"

            # Sell condition: MACD crossunder and RSI below 50
            elif macd_line < macd_signal and rsi < 50:
                logger.info("Trend Follower Sell signal generated.")
                return "sell"

            else:
                logger.info("Trend Follower Hold signal generated.")
                return "hold"

        except KeyError as e:
            logger.error(f"Missing required indicator column in DataFrame: {e}. Ensure indicators were added.")
            return "hold"
        except Exception as e:
            logger.error(f"An error occurred while generating a signal: {e}")
            return "hold"
