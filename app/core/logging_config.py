import logging


def configure_logging():
    logging.basicConfig(level=logging.INFO)
    logging.getLogger("paramiko").setLevel(logging.WARNING)
    logging.getLogger("psycopg").setLevel(logging.WARNING)

configure_logging()
