import MetaTrader5 as mt5
from trading_bot.utils.logger import logger

class MT5Trader:
    def place_order(self, order_type, symbol, volume, sl_points, tp_points):
        """
        Places a trade order on the MetaTrader 5 terminal.
        """
        try:
            point = mt5.symbol_info(symbol).point
            price = mt5.symbol_info_tick(symbol).ask if order_type == mt5.ORDER_TYPE_BUY else mt5.symbol_info_tick(symbol).bid

            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": symbol,
                "volume": volume,
                "type": order_type,
                "price": price,
                "sl": price - sl_points * point if order_type == mt5.ORDER_TYPE_BUY else price + sl_points * point,
                "tp": price + tp_points * point if order_type == mt5.ORDER_TYPE_BUY else price - tp_points * point,
                "deviation": 20,
                "magic": 234000,
                "comment": "Python Script Open",
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_IOC,
            }

            result = mt5.order_send(request)
            if result.retcode != mt5.TRADE_RETCODE_DONE:
                logger.error(f"order_send failed, retcode={result.retcode}")
                return None

            logger.info(f"Order sent successfully: {result}")
            return result

        except Exception as e:
            logger.error(f"An error occurred while placing an order: {e}")
            return None
