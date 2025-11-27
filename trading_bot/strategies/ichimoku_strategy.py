from trading_bot.utils.logger import logger
from trading_bot.strategies.base_strategy import BaseStrategy
import pandas as pd

class IchimokuStrategy(BaseStrategy):
    def __init__(self, tenkan=9, kijun=26, senkou=52):
        # Define column names based on parameters
        self.tenkan_col = f'ITS_{tenkan}'
        self.kijun_col = f'IKS_{kijun}'
        self.senkou_a_col = f'ISA_{tenkan}_{kijun}_{senkou}'
        self.senkou_b_col = f'ISB_{kijun}' # pandas-ta uses kijun period for Senkou B

    def get_signal(self, df: pd.DataFrame):
        """
        Generates a trading signal based on the Ichimoku Cloud indicator.
        """
        if df.shape[0] < 2:
            logger.warning("DataFrame too small for Ichimoku crossover signal.")
            return "hold"

        try:
            latest = df.iloc[-1]
            previous = df.iloc[-2]

            # --- Bullish (Buy) Conditions ---
            # 1. Price is above the cloud
            price_above_cloud = latest['close'] > latest[self.senkou_a_col] and latest['close'] > latest[self.senkou_b_col]
            # 2. Bullish Crossover: Tenkan crosses above Kijun
            bullish_crossover = latest[self.tenkan_col] > latest[self.kijun_col] and previous[self.tenkan_col] <= previous[self.kijun_col]

            if price_above_cloud and bullish_crossover:
                logger.info("Ichimoku Buy signal generated.")
                return "buy"

            # --- Bearish (Sell) Conditions ---
            # 1. Price is below the cloud
            price_below_cloud = latest['close'] < latest[self.senkou_a_col] and latest['close'] < latest[self.senkou_b_col]
            # 2. Bearish Crossover: Tenkan crosses below Kijun
            bearish_crossover = latest[self.tenkan_col] < latest[self.kijun_col] and previous[self.tenkan_col] >= previous[self.kijun_col]

            if price_below_cloud and bearish_crossover:
                logger.info("Ichimoku Sell signal generated.")
                return "sell"

            logger.info("Ichimoku Hold signal generated.")
            return "hold"

        except KeyError as e:
            logger.error(f"Missing required Ichimoku column in DataFrame: {e}. Ensure add_ichimoku was called.")
            return "hold"
        except Exception as e:
            logger.error(f"An error occurred while generating Ichimoku signal: {e}")
            return "hold"
