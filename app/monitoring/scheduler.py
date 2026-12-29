import time
import logging
from threading import Event, Thread
from app.inventory.service import ServerService
from app.monitoring.executor import Executor, Task
from app.monitoring.service import MonitoringService

logger = logging.getLogger(__name__)

class Scheduler:

    def __init__(self, server_service: ServerService, monitor: MonitoringService):
        self._server_service = server_service
        self._task_executor = Executor(5)
        self._monitor = monitor
        self._shutdown = Event()
        self._thread = Thread(target=self._initiate_collection)

    def start(self):
        self._thread.start()

    def _initiate_collection(self):
        logger.info(f"Collection cycle started")
        while True:
            if not self._shutdown.is_set():
                tasks = []
                servers = self._server_service.get_all_servers()
                for server in servers:
                    if server.ssh.enabled:
                        tasks.append(Task(self._monitor.collect_all,(server.uuid,)))
                logger.info(f"Collecting from {len(tasks)} servers")
                for task_finished in self._task_executor.execute_tasks(tasks):
                    continue
                self._shutdown.wait(60)
            else:
                break

    def shutdown(self):
        self._shutdown.set()
        if self._thread.is_alive():
            self._thread.join()
        self._task_executor.shutdown()

