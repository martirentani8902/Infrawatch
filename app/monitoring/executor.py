import logging
from concurrent.futures import ThreadPoolExecutor, as_completed, CancelledError
from dataclasses import dataclass, field
from collections.abc import Callable
from typing import Any

logger = logging.getLogger(__name__)

@dataclass
class Task:
    fn: Callable
    args: tuple = ()
    kwargs: dict = field(default_factory=dict)


@dataclass
class TaskResult:
    task: Task
    result: Any = None
    exception: Exception | None = None


class Executor:

    def __init__(self, workers: int):
        self._executor = ThreadPoolExecutor(max_workers=workers)

    def execute_tasks(self, tasks: list[Task]):
        futures = {}
        for task in tasks:
            logger.debug(f"Executing task: {task.fn.__name__}")
            futures[self._executor.submit(task.fn, *task.args, **task.kwargs)] = task
        for future in as_completed(futures):
            try:
                result = future.result()
            except Exception as exc:
                logger.debug(f"Returning Exception {type(exc).__name__}: {str(exc)}")
                yield TaskResult(futures[future], None, exc)
            else:
                logger.debug("Returning result")
                yield TaskResult(futures[future], result, None)

    def shutdown(self):
        self._executor.shutdown()