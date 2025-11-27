from abc import ABC, abstractmethod

class BaseTrader(ABC):
    @abstractmethod
    def place_order(self, order_type, symbol, volume, sl_points, tp_points):
        """Places a trade order."""
        pass

    @abstractmethod
    def get_open_positions(self, symbol):
        """Retrieves a list of open positions for a given symbol."""
        pass
