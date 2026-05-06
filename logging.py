import logging

logging.basicConfig(
    filename="scraper.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def log_result(url, status, length=None, error=None):
    if error:
        logging.error(f"url={url} status={status} error={error}")
    else:
        logging.info(f"url={url} status={status} length={length}")