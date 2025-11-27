from abc import ABC, abstractmethod
import pandas as pd

class BaseStrategy(ABC):
    @abstractmethod
    def get_signal(self, df: pd.DataFrame):
        """
        Analyzes the DataFrame and returns a trading signal ('buy', 'sell', 'hold').
        """
        pass
