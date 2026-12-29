from tests.core.config import DB_HOST, DB_NAME, DB_USER, DB_PASSWORD, DB_PORT, SSH_PRIVATE_KEY_PATH, SSH_KNOWN_HOSTS_PATH 
from app.core.database import Database
from app.monitoring import Scheduler, MonitoringService, MetricsPostgresRepository
from app.inventory import ServerService, ServerPostgresRepository
from app.core.logging_config import configure_logging

configure_logging()

database = Database(DB_HOST, DB_NAME, DB_USER, DB_PASSWORD, DB_PORT)
repository_inventory = ServerPostgresRepository(database)
repository_monitor = MetricsPostgresRepository(database)
inventory = ServerService(repository_inventory)
monitor = MonitoringService(repository_monitor, inventory, SSH_PRIVATE_KEY_PATH, SSH_KNOWN_HOSTS_PATH)
scheduler = Scheduler(inventory, monitor)

if __name__ == "__main__":
    database.open_pool()
    scheduler.initiate_collection()
    database.close_pool()


