import zmq
import pandas as pd
from io import StringIO
from trading_bot.platforms.base_connector import BaseConnector
from trading_bot.utils.logger import logger
from trading_bot import config

# Mapping for MT4 timeframe constants
TIMEFRAME_MAP = {
    '1M': 1, '5M': 5, '15M': 15, '30M': 30,
    '1H': 60, '4H': 240, '1D': 1440, '1W': 10080, '1MN': 43200
}

class MT4Connector(BaseConnector):
    def __init__(self, rep_port="5555", pub_port="5556"):
        self.context = zmq.Context()
        self.req_socket = self.context.socket(zmq.REQ)
        self.sub_socket = self.context.socket(zmq.SUB)
        self.connected = False
        self.rep_addr = f"tcp://localhost:{rep_port}"
        self.pub_addr = f"tcp://localhost:{pub_port}"

    def connect(self):
        try:
            self.req_socket.connect(self.rep_addr)
            self.sub_socket.connect(self.pub_addr)
            self.sub_socket.setsockopt_string(zmq.SUBSCRIBE, "")
            self.connected = True
            logger.info(f"Connected to MT4 ZMQ Bridge (REP: {self.rep_addr}, SUB: {self.pub_addr}).")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to MT4 ZMQ Bridge: {e}")
            return False

    def disconnect(self):
        if self.connected:
            self.req_socket.close()
            self.sub_socket.close()
            self.context.term()
            self.connected = False
            logger.info("Disconnected from MT4 ZMQ Bridge.")

    def _send_request(self, command, timeout=5000):
        if not self.connected:
            logger.warning("Not connected to MT4.")
            return None
        try:
            # Poll for readiness to avoid blocking indefinitely
            if self.req_socket.poll(timeout, zmq.POLLOUT):
                self.req_socket.send_string(command)
                if self.req_socket.poll(timeout, zmq.POLLIN):
                    response = self.req_socket.recv_string()
                    return response.split('|')
                else:
                    logger.error(f"MT4 Bridge did not respond to command '{command}' within {timeout}ms.")
                    return None
            else:
                logger.error(f"MT4 Bridge request socket not ready for command '{command}'.")
                return None
        except zmq.ZMQError as e:
            logger.error(f"ZMQ Error during request '{command}': {e}")
            return None

    def get_account_info(self):
        """Retrieves account info from the MT4 EA."""
        response = self._send_request("GET_ACCOUNT_INFO")
        if response and response[0] == "SUCCESS":
            return {'balance': float(response[1]), 'equity': float(response[2])}

        error_msg = response[1] if response and len(response) > 1 else "Unknown error"
        logger.error(f"Failed to get account info from MT4: {error_msg}")
        return None

    def get_market_data(self, symbol, timeframe, count):
        """Fetches historical data from the MT4 EA."""
        tf_code = TIMEFRAME_MAP.get(timeframe.upper())
        if tf_code is None:
            logger.error(f"Unsupported timeframe for MT4: {timeframe}")
            return pd.DataFrame()

        command = f"GET_HISTORICAL_DATA|{symbol}|{tf_code}|{count}"
        response = self._send_request(command, timeout=15000) # Use a longer timeout for historical data

        if response and response[0] == "SUCCESS":
            csv_data = response[1]
            # Use StringIO to read the CSV string directly into pandas
            df = pd.read_csv(StringIO(csv_data))
            # Convert 'time' column to datetime objects
            df['time'] = pd.to_datetime(df['time'])
            # Reverse the DataFrame because MT4 provides data from present to past
            df = df.iloc[::-1].reset_index(drop=True)
            logger.info(f"Successfully fetched {len(df)} bars of historical data for {symbol}.")
            return df
        else:
            error_message = response[1] if response and len(response) > 1 else "Unknown error"
            logger.error(f"Failed to get historical data from MT4: {error_message}")
            return pd.DataFrame()
