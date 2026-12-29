import logging
from app.core.logging_config import configure_logging
from fastapi import FastAPI
from threading import Thread
from contextlib import asynccontextmanager
from app.core.config import DB_HOST, DB_PORT, DB_USER, DB_NAME, DB_PASSWORD, SSH_PRIVATE_KEY_PATH, SSH_KNOWN_HOSTS_PATH
from app.core.database import Database
from app.inventory import ServerService, server_router, ServerPostgresRepository
from app.monitoring import MonitoringService, metrics_router, Scheduler, MetricsPostgresRepository

configure_logging()

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting app")
    database = None
    scheduler = None
    try:
        database = Database(DB_HOST, DB_NAME, DB_USER, DB_PASSWORD, DB_PORT)
        database.open_pool()
        servers_repository = ServerPostgresRepository(database)
        metrics_repository = MetricsPostgresRepository(database)
        servers_service = ServerService(servers_repository)
        app.state.servers_service = servers_service
        monitoring_service = MonitoringService(metrics_repository, servers_service, SSH_PRIVATE_KEY_PATH, SSH_KNOWN_HOSTS_PATH)
        app.state.monitoring_service = monitoring_service
        scheduler = Scheduler(servers_service, monitoring_service)
        scheduler.start()
        yield
    except Exception:
        logger.exception("Application lifecycle failed")
        raise
    finally:
        logger.info("Shutting down app")
        try:
            if scheduler is not None:
                scheduler.shutdown()
        except Exception:
            logger.exception("Failed to shutdown monitoring scheduler")
        finally:
            if database is not None:
                database.close_pool()


app = FastAPI(lifespan=lifespan)

app.include_router(server_router.router, prefix="/api/v1", tags=["Inventory"])
app.include_router(metrics_router.router, prefix="/api/v1", tags=["Monitoring"])
