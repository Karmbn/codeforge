import MetaTrader5 as mt5
from trading_bot.platforms.base_trader import BaseTrader
from trading_bot.utils.logger import logger

class MT5Trader(BaseTrader):
    def place_order(self, order_type, symbol, volume, sl_points, tp_points):
        """
        Places a trade order on the MetaTrader 5 terminal.
        `order_type` should be a string: "buy" or "sell".
        """
        try:
            # Translate platform-agnostic order type to MT5-specific constant
            if order_type.lower() == "buy":
                mt5_order_type = mt5.ORDER_TYPE_BUY
                price = mt5.symbol_info_tick(symbol).ask
            elif order_type.lower() == "sell":
                mt5_order_type = mt5.ORDER_TYPE_SELL
                price = mt5.symbol_info_tick(symbol).bid
            else:
                logger.error(f"Unsupported order type: {order_type}")
                return None

            point = mt5.symbol_info(symbol).point

            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": symbol,
                "volume": volume,
                "type": mt5_order_type,
                "price": price,
                "sl": price - sl_points * point if mt5_order_type == mt5.ORDER_TYPE_BUY else price + sl_points * point,
                "tp": price + tp_points * point if mt5_order_type == mt5.ORDER_TYPE_BUY else price - tp_points * point,
                "deviation": 20,
                "magic": 234000,
                "comment": "Python Bot Order",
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

    def get_open_positions(self, symbol):
        """
        Retrieves a list of open positions for a given symbol.
        """
        try:
            positions = mt5.positions_get(symbol=symbol)
            return positions if positions is not None else []
        except Exception as e:
            logger.error(f"An error occurred while fetching open positions: {e}")
            return []
