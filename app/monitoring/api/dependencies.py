from app.core.config import DB_HOST, DB_NAME, DB_USER, DB_PASSWORD, DB_PORT, SSH_PRIVATE_KEY_PATH, SSH_KNOWN_HOSTS_PATH
from app.core.database import Database
from app.inventory.infraestructure.postgres_repository import ServerPostgresRepository
from app.monitoring.infraestructure.postgres_repository import MetricsPostgresRepository
from app.monitoring.service import MonitoringService
from app.inventory.service import ServerService

database = Database(DB_HOST, DB_NAME, DB_USER, DB_PASSWORD, DB_PORT)
repository_inventory = ServerPostgresRepository(database)
repository_monitor = MetricsPostgresRepository(database)
inventory = ServerService(repository_inventory)
monitor = MonitoringService(repository_monitor, inventory, SSH_PRIVATE_KEY_PATH, SSH_KNOWN_HOSTS_PATH)

def get_monitor() -> MonitoringService:
    return monitor