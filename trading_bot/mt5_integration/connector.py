import MetaTrader5 as mt5
import pandas as pd
from trading_bot.utils.logger import logger
from trading_bot import config

class MT5Connector:
    def __init__(self):
        self.connected = False

    def connect(self):
        """
        Initializes and establishes a connection to the MetaTrader 5 terminal.
        """
        try:
            # Initialize connection to the MetaTrader 5 terminal
            if not mt5.initialize(
                login=config.MT5_LOGIN,
                password=config.MT5_PASSWORD,
                server=config.MT5_SERVER
            ):
                logger.error(f"initialize() failed, error code = {mt5.last_error()}")
                return False

            logger.info("MetaTrader 5 initialized successfully.")
            self.connected = True
            return True

        except Exception as e:
            logger.error(f"An error occurred during MT5 initialization: {e}")
            return False

    def disconnect(self):
        """
        Shuts down the connection to the MetaTrader 5 terminal.
        """
        if self.connected:
            mt5.shutdown()
            logger.info("MetaTrader 5 connection shut down.")
            self.connected = False

    def get_account_info(self):
        """
        Retrieves account information.
        """
        if self.connected:
            return mt5.account_info()
        logger.warning("Not connected to MetaTrader 5.")
        return None

    def get_market_data(self, symbol, timeframe, count):
        """
        Retrieves historical market data for a given symbol.
        """
        if not self.connected:
            logger.warning("Not connected to MetaTrader 5.")
            return None

        try:
            rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, count)
            if rates is None:
                logger.error(f"Failed to get rates for {symbol}, error code = {mt5.last_error()}")
                return None

            # Convert to a pandas DataFrame
            df = pd.DataFrame(rates)
            df['time'] = pd.to_datetime(df['time'], unit='s')
            return df

        except Exception as e:
            logger.error(f"An error occurred while fetching market data: {e}")
            return None
