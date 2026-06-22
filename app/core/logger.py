import logging
import os
from logging.handlers import RotatingFileHandler


def setup_logging():
    log_level = os.getenv("LOG_LEVEL", "INFO").upper()  

    logger = logging.getLogger()

    if logger.hasHandlers():
        return

    logger.setLevel(log_level)

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    file_handler = RotatingFileHandler(
        "app.log",
        maxBytes=5 * 1024 * 1024,   # 5MB
        backupCount=3, 
        encoding="utf-8"
    )
    
    file_handler.setFormatter(formatter)

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(stream_handler)


setup_logging()

logger = logging.getLogger("app")