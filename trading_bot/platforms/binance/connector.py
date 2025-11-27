from binance.client import Client
from binance.exceptions import BinanceAPIException
import pandas as pd
from trading_bot.platforms.base_connector import BaseConnector
from trading_bot.utils.logger import logger
from trading_bot import config

class BinanceConnector(BaseConnector):
    def __init__(self):
        self.client = None
        self.connected = False

    def connect(self):
        """Establishes a connection to the Binance API."""
        try:
            self.client = Client(
                config.BINANCE_API_KEY,
                config.BINANCE_API_SECRET,
                testnet=config.BINANCE_TESTNET
            )
            # Test the connection by pinging the server
            self.client.ping()
            logger.info("Binance connection successful.")
            self.connected = True
            return True
        except BinanceAPIException as e:
            logger.error(f"Binance API Error: {e}")
            return False
        except Exception as e:
            logger.error(f"An error occurred during Binance connection: {e}")
            return False

    def disconnect(self):
        """Binance doesn't require an explicit disconnect, so we just log."""
        logger.info("Binance connection closed.")
        self.connected = False
        self.client = None

    def get_market_data(self, symbol, timeframe, count):
        """
        Fetches historical klines from Binance.
        `timeframe` should be a string like '1h', '15m', '1d'.
        """
        if not self.connected:
            logger.warning("Not connected to Binance.")
            return None

        # Translate our standard timeframe format to Binance's format (e.g., '1H' -> '1h')
        binance_timeframe = self._translate_timeframe(timeframe)

        try:
            # Fetch klines
            klines = self.client.get_historical_klines(symbol, binance_timeframe, limit=count)

            # Create a DataFrame
            df = pd.DataFrame(klines, columns=[
                'time', 'open', 'high', 'low', 'close', 'volume',
                'close_time', 'quote_asset_volume', 'number_of_trades',
                'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
            ])

            # Convert timestamp to datetime and select relevant columns
            df['time'] = pd.to_datetime(df['time'], unit='ms')
            df = df[['time', 'open', 'high', 'low', 'close', 'volume']].astype(float)

            return df
        except BinanceAPIException as e:
            logger.error(f"Failed to get klines for {symbol}: {e}")
            return None
        except Exception as e:
            logger.error(f"An error occurred while fetching market data from Binance: {e}")
            return None

    @staticmethod
    def _translate_timeframe(timeframe):
        """Translates a standard timeframe string to Binance's format."""
        timeframe = timeframe.upper()
        # Example translations
        mapping = {
            '1M': '1m', '5M': '5m', '15M': '15m', '30M': '30m',
            '1H': '1h', '2H': '2h', '4H': '4h', '1D': '1d', '1W': '1w'
        }
        return mapping.get(timeframe, timeframe) # Return original if not in mapping
