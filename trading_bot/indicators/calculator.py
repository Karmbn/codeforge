import pandas_ta as ta

class IndicatorCalculator:
    @staticmethod
    def add_rsi(df, period=14):
        """
        Calculates the Relative Strength Index (RSI) and adds it to the DataFrame.
        """
        df.ta.rsi(length=period, append=True)
        return df

    @staticmethod
    def add_macd(df, fast=12, slow=26, signal=9):
        """
        Calculates the Moving Average Convergence Divergence (MACD) and adds it to the DataFrame.
        """
        df.ta.macd(fast=fast, slow=slow, signal=signal, append=True)
        return df

    @staticmethod
    def add_ichimoku(df, tenkan=9, kijun=26, senkou=52):
        """
        Calculates the Ichimoku Cloud indicator and adds its components to the DataFrame.
        """
        df.ta.ichimoku(tenkan=tenkan, kijun=kijun, senkou=senkou, append=True)
        return df
