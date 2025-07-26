import logging
import os
from p4_src.p4_src_config.p4_src_config_loader import CONFIG

def setup_logger(file_name: str):
    """
    Sets up a logger for a specific file with a unique log file.

    Args:
        file_name: Name of the file for which a logger is being set up.
    
    Returns:
        logger: Logger object.
    """
    log_file = os.path.join(CONFIG["paths"]["p4_logs_dir"], f"{file_name}_logs.log")

    logger = logging.getLogger(file_name)
    logger.setLevel(logging.INFO)

    if not logger.hasHandlers():
        file_handler = logging.FileHandler(log_file)
        formatter = logging.Formatter("%(asctime)s:%(levelname)s:%(message)s")
        file_handler.setFormatter(formatter)

        logger.addHandler(file_handler)
    
    return logger