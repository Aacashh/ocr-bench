from loguru import logger
import os

def setup_logging(log_dir: str, run_id: str | None = None):
    os.makedirs(log_dir, exist_ok=True)
    log_path = os.path.join(log_dir, f"{run_id or 'app'}.log")
    logger.remove()
    logger.add(log_path, rotation="5 MB", retention=5, level="INFO")
    logger.add(lambda msg: print(msg, end=""))
    return logger