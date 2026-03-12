import logging
import sys
import json
from colorlog import ColoredFormatter
from logging.handlers import RotatingFileHandler

def setup_logger(name: str = "etl"):
    root_logger = logging.getLogger()

    if root_logger.handlers:
        return logging.getLogger(name)

    logger = logging.getLogger(name)  # ✅ thêm lại dòng này
    logger.setLevel(logging.DEBUG)

    LOG_COLORS = {
        'DEBUG': 'cyan',
        'INFO': 'white',
        'WARNING': 'yellow',
        'ERROR': 'red',
        'CRITICAL': 'bold_red',
    }

    color_formatter = ColoredFormatter(
        fmt="%(log_color)s[%(asctime)s.%(msecs)03d] [%(levelname)-7s] [%(module)s] [%(funcName)s:%(lineno)d] - %(message)s",
        datefmt="%H:%M:%S",
        log_colors=LOG_COLORS
    )

    formatter = logging.Formatter(
        fmt="[%(asctime)s.%(msecs)03d] [%(levelname)-7s] [%(module)s] [%(funcName)s:%(lineno)d] - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG)
    console_handler.setFormatter(formatter)
    console_handler.setFormatter(color_formatter)

    file_handler = logging.FileHandler("etl.log", encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)

    return logger

if __name__ == "__main__":
    logger = setup_logger()
    logger.info("Pipeline started")
    logger.warning("This is a warning")
    logger.error("This is an error")

