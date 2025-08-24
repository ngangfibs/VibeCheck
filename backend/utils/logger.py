import logging
import os
from logging.handlers import RotatingFileHandler


def get_logger():
    os.makedirs("backend/logs", exist_ok=True)
    logger = logging.getLogger("app")
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        handler = RotatingFileHandler("backend/logs/app.log", maxBytes=1_000_000, backupCount=3)
        formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    return logger
