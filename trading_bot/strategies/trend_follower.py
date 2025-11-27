from trading_bot.utils.logger import logger

class TrendFollowerStrategy:
    def get_signal(self, df):
        """
        Generates a trading signal based on the latest data in the DataFrame.
        """
        try:
            latest_data = df.iloc[-1]

            # Define strategy conditions
            macd_line = latest_data['MACD_12_26_9']
            macd_signal = latest_data['MACDs_12_26_9']
            rsi = latest_data['RSI_14']

            # Buy condition: MACD crossover and RSI above 50
            if macd_line > macd_signal and rsi > 50:
                logger.info("Buy signal generated.")
                return "buy"

            # Sell condition: MACD crossunder and RSI below 50
            elif macd_line < macd_signal and rsi < 50:
                logger.info("Sell signal generated.")
                return "sell"

            else:
                logger.info("Hold signal generated.")
                return "hold"

        except Exception as e:
            logger.error(f"An error occurred while generating a signal: {e}")
            return "hold"
