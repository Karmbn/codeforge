import logging
import sys

def setup_logger():
    """
    Configures and returns a logger.
    """
    logger = logging.getLogger("TradingBot")
    logger.setLevel(logging.INFO)

    # Create handlers
    stream_handler = logging.StreamHandler(sys.stdout)
    file_handler = logging.FileHandler("trading_bot.log")

    # Create formatters and add them to handlers
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    stream_handler.setFormatter(formatter)
    file_handler.setFormatter(formatter)

    # Add handlers to the logger
    logger.addHandler(stream_handler)
    logger.addHandler(file_handler)

    return logger

logger = setup_logger()
