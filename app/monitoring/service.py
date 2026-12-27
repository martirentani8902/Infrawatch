from uuid import UUID
from enum import StrEnum
from time import sleep
from datetime import datetime, timezone
from app.common.validators import validate_type
from app.inventory.service import ServerService
from app.monitoring.infrastructure.ssh_transport import SSHTransport
from app.monitoring.domain.collectors import (ProcStatCollector, ProcLoadAvgCollector, ProcMemInfoCollector)
from app.monitoring.domain.metrics import MemoryMetrics, LoadMetrics, CPUMetrics, CPUCounters, MetricType, MetricSample
from app.monitoring.domain.repository import MetricsRepository
from app.monitoring.exceptions import CollectionError, SSHDisabled, InvalidTimeRange

COLLECTORS = {MetricType.MEMORY: ProcMemInfoCollector(),
              MetricType.LOAD: ProcLoadAvgCollector(),
              MetricType.CPU: ProcStatCollector()
}

class MonitoringService:

    def __init__(self,
                 repository: MetricsRepository,
                 server_service: ServerService,
                 private_key_path: str,
                 known_hosts_path: str):
        self._repository = repository
        self._server_service = server_service
        self._private_key_path = private_key_path
        self._known_hosts_path = known_hosts_path

    def collect_metric(self, server_id: UUID, metric_type: MetricType):
        validate_type(server_id, UUID, "server_id")
        validate_type(metric_type, MetricType, "metric_type")
        transport = self._create_transport(server_id)
        if transport is None:
            raise SSHDisabled
        try:
            transport.connect()
            metrics = self._collect(transport, metric_type)
            sample = MetricSample(server_id=server_id,
                                collected_at=datetime.now(timezone.utc),
                                metric=metrics)
            self._repository.save_metric(sample)
        finally:
            transport.close()

    def collect_all(self, 
                    server_id: UUID
                    ) -> dict[MetricType, str]:
        validate_type(server_id, UUID, "server_id")
        transport = self._create_transport(server_id)
        if transport is None:
            raise SSHDisabled
        failed = {}
        try:
            transport.connect()
            for metric in MetricType:
                try:
                    metrics = self._collect(transport, metric)
                except CollectionError as e:
                    failed[metric] = str(e)
                    continue
                sample = MetricSample(server_id=server_id,
                                      collected_at=datetime.now(timezone.utc),
                                      metric=metrics)
                self._repository.save_metric(sample)
        finally:
            transport.close()
        return failed

    def _collect(self, transport: SSHTransport, 
                metric_type: MetricType) -> MemoryMetrics | LoadMetrics | CPUMetrics:
        collector = COLLECTORS[metric_type]
        result = transport.execute_command(collector.command)
        if result["exit_status"] != 0:
            raise CollectionError(result["stderr"])
        if isinstance(collector, ProcStatCollector):
            previous = collector.parse(result["stdout"])
            sleep(1)
            result2 = transport.execute_command(collector.command)
            if result2["exit_status"] != 0:
                raise CollectionError(result2["stderr"])
            current = collector.parse(result2["stdout"])
            return CPUMetrics.from_counters(previous, current)
        else:
            return collector.parse(result["stdout"])

    def get_latest_metric(self, 
                          server_id: UUID, 
                          metric_type: MetricType
                          ) -> MetricSample | None:
        validate_type(server_id, UUID, "server_id")
        validate_type(metric_type, MetricType, "metric_type")
        return self._repository.get_latest_metric(server_id, metric_type)

    def get_metric_history(self,
                           server_id: UUID,
                           metric_type: MetricType,
                           start: datetime,
                           end: datetime
                           ) -> list[MetricSample] | None:
        validate_type(server_id, UUID, "server_id")
        validate_type(metric_type, MetricType, "metric_type")
        validate_type(start, datetime, "start")
        validate_type(end, datetime, "end")
        if start > end:
            raise InvalidTimeRange
        return self._repository.get_metric_history(server_id, metric_type, start, end)

    def _create_transport(self, server_id: UUID) -> SSHTransport | None:
        server = self._server_service.get_server_by_uuid(server_id)
        if server.ssh.enabled:
            return SSHTransport(server.ip_address, 
                                server.ssh.port, 
                                server.ssh.user,
                                self._private_key_path,
                                self._known_hosts_path)
        else:
            return None