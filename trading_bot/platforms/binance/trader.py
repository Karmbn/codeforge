from binance.client import Client
from binance.enums import *
from binance.exceptions import BinanceAPIException
from trading_bot.platforms.base_trader import BaseTrader
from trading_bot.utils.logger import logger
from trading_bot import config

class BinanceTrader(BaseTrader):
    def __init__(self, client: Client):
        self.client = client

    def place_order(self, order_type, symbol, volume, sl_percentage=None, tp_percentage=None):
        """
        Places a market order on Binance.
        `order_type` should be "buy" or "sell".
        `volume` is the quantity of the base asset (e.g., BTC).
        `sl_percentage` and `tp_percentage` are floats (e.g., 1.0 for 1%).
        """
        try:
            side = SIDE_BUY if order_type.lower() == "buy" else SIDE_SELL

            logger.info(f"Attempting to place a {order_type} order for {volume} {symbol}.")

            # --- IMPORTANT NOTE on Binance SL/TP ---
            # Placing Stop-Loss (SL) and Take-Profit (TP) orders for spot trades on Binance
            # is not as straightforward as with MT5. You cannot attach SL/TP directly to a market order.
            # The standard professional approach is to:
            # 1. Place the initial market order to enter the position.
            # 2. Immediately place a new OCO (One-Cancels-the-Other) order.
            #    - The "stop loss" part of the OCO order is a STOP_LOSS_LIMIT order.
            #    - The "take profit" part is a LIMIT_MAKER order.
            # This is an advanced implementation requiring careful price calculation and state management.
            # For this version, we are keeping it simple by only executing the initial market order.

            order = self.client.create_order(
                symbol=symbol,
                side=side,
                type=ORDER_TYPE_MARKET,
                quantity=volume
            )

            logger.info(f"Market order placed successfully: {order}")

            # Here you would add the logic for SL/TP if needed, e.g.,
            # self.create_stop_loss_take_profit_orders(symbol, volume, order['price'], sl_percentage, tp_percentage, side)

            return order

        except BinanceAPIException as e:
            logger.error(f"Binance API Error placing order: {e}")
            return None
        except Exception as e:
            logger.error(f"An error occurred while placing a Binance order: {e}")
            return None

    def get_open_positions(self, symbol):
        """
        Checks for open positions for a given symbol.
        In spot trading, a 'position' is just your asset balance.
        This method will check if we have a balance of the base asset greater than a minimum threshold.
        """
        try:
            # Extract base asset from the symbol (e.g., 'BTC' from 'BTCUSDT')
            base_asset = self.client.get_symbol_info(symbol)['baseAsset']

            # Get the balance for the base asset
            balance = self.client.get_asset_balance(asset=base_asset)

            if balance and float(balance['free']) > 0.00001: # Check against a small threshold
                # Return in a format similar to MT5's positions for consistency
                position = {
                    'symbol': symbol,
                    'volume': float(balance['free']),
                    'type': 'buy' # In spot, owning the asset is like a buy position
                }
                return [position]
            return []

        except BinanceAPIException as e:
            logger.error(f"Binance API Error fetching positions: {e}")
            return []
        except Exception as e:
            logger.error(f"An error occurred while fetching Binance positions: {e}")
            return []
