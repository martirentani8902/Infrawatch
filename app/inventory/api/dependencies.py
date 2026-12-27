from app.core.config import DB_HOST, DB_NAME, DB_USER, DB_PASSWORD, DB_PORT
from app.core.database import Database
from app.inventory.infraestructure.postgres_repository import ServerPostgresRepository
from app.inventory.service import ServerService

database = Database(DB_HOST, DB_NAME, DB_USER, DB_PASSWORD, DB_PORT)
repository = ServerPostgresRepository(database)
inventory = ServerService(repository)

def get_inventory() -> ServerService:
    return inventory
