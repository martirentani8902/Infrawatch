import os
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.environ["DB_HOST"]
DB_PORT = int(os.environ["DB_PORT"])
DB_NAME = os.environ["DB_NAME"]
DB_USER = os.environ["DB_USER"]
DB_PASSWORD = os.environ["DB_PASSWORD"]
SSH_PRIVATE_KEY_PATH = os.environ["SSH_PRIVATE_KEY_PATH"]
SSH_KNOWN_HOSTS_PATH = os.environ["SSH_KNOWN_HOSTS_PATH"]