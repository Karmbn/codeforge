from io import StringIO
import pandas as pd
from trading_bot.platforms.base_trader import BaseTrader
from trading_bot.platforms.mt4.connector import MT4Connector
from trading_bot.utils.logger import logger

class MT4Trader(BaseTrader):
    def __init__(self, connector: MT4Connector):
        self.connector = connector

    def place_order(self, order_type, symbol, volume, sl_points, tp_points):
        """Builds and sends a trade command to the MT4 ZMQ bridge."""
        if not self.connector.connected:
            logger.warning("Cannot place order, not connected to MT4.")
            return None

        command = f"PLACE_ORDER|{order_type.lower()}|{symbol}|{volume}|{sl_points}|{tp_points}"
        logger.info(f"Sending trade command to MT4: {command}")

        response = self.connector._send_request(command)

        if response and response[0] == "SUCCESS":
            ticket = int(response[1])
            logger.info(f"Order placed successfully with ticket #{ticket}.")
            return {"ticket": ticket}
        else:
            error_msg = response[1] if response and len(response) > 1 else "Unknown error"
            logger.error(f"Failed to place order. MT4 Error: {error_msg}")
            return None

    def get_open_positions(self, symbol):
        """Retrieves a list of open positions for a given symbol from the MT4 EA."""
        command = f"GET_OPEN_POSITIONS|{symbol}"
        response = self.connector._send_request(command)

        if not (response and response[0] == "SUCCESS"):
            error_msg = response[1] if response and len(response) > 1 else "Unknown error"
            logger.error(f"Failed to get open positions from MT4: {error_msg}")
            return []

        num_positions = int(response[1])
        if num_positions == 0:
            logger.info(f"No open positions found for {symbol}.")
            return []

        csv_data = response[2]
        try:
            positions_df = pd.read_csv(StringIO(csv_data))
            # Convert DataFrame to a list of dictionaries for consistency
            positions_list = positions_df.to_dict('records')
            logger.info(f"Found {len(positions_list)} open position(s) for {symbol}.")
            return positions_list
        except Exception as e:
            logger.error(f"Error parsing open positions CSV from MT4: {e}")
            return []
