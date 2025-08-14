import logging
import sys

def setup_logger(name=None, level=logging.INFO):
    """
    Sets up a logger with a default format and stream handler.
    If name is None, configures the root logger.
    """
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            '%(levelname)s %(name)s: %(message)s'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    logger.setLevel(level)
    return logger

# Set up the root logger on import
setup_logger()