from abc import ABC, abstractmethod

class BaseConnector(ABC):
    @abstractmethod
    def connect(self):
        """Establishes a connection to the trading platform."""
        pass

    @abstractmethod
    def disconnect(self):
        """Closes the connection to the trading platform."""
        pass

    @abstractmethod
    def get_market_data(self, symbol, timeframe, count):
        """Fetches historical market data."""
        pass
