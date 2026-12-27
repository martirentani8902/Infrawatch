import psycopg
from uuid import UUID
from datetime import datetime
from app.core.database import Database
from app.inventory import exceptions
from app.monitoring.domain.repository import MetricsRepository
from app.monitoring.domain.metrics import MetricSample, MetricType, MemoryMetrics, LoadMetrics, CPUMetrics

class MetricsPostgresRepository(MetricsRepository):

    def __init__(self, database: Database):
        self._database = database

    def save_metric(self, sample: MetricSample) -> None:
        try:
            match sample.metric:
                case MemoryMetrics():
                    self._save_memory_metric(sample)
                
                case LoadMetrics():
                    self._save_load_metric(sample)

                case CPUMetrics():
                    self._save_cpu_metric(sample)

                case _:
                    raise TypeError(f"Unsupported metric type: "
                                    f"{type(sample.metric).__name__}")
        except psycopg.errors.ForeignKeyViolation as e:
            raise exceptions.ServerNotFound([sample.server_id]) from e


    def _save_memory_metric(self, sample: MetricSample) -> None:
        query = """INSERT INTO memory_metrics (
        memory_total_bytes,
        memory_available_bytes, 
        swap_total_bytes, 
        swap_free_bytes, 
        server_id, 
        collected_at
        )
        VALUES (%s, %s, %s, %s, %s, %s)"""
        params = (sample.metric.memory_total_bytes, 
                  sample.metric.memory_available_bytes,
                  sample.metric.swap_total_bytes,
                  sample.metric.swap_free_bytes,
                  sample.server_id,
                  sample.collected_at)
        self._database.execute(query, params)


    def _save_load_metric(self, sample: MetricSample) -> None:
        query = """INSERT INTO load_metrics (
        load_average_1min,
        load_average_5min,
        load_average_15min,
        server_id,
        collected_at
        )
        VALUES (%s, %s, %s, %s, %s)"""
        params = (sample.metric.load_average_1min,
                  sample.metric.load_average_5min,
                  sample.metric.load_average_15min,
                  sample.server_id,
                  sample.collected_at)
        self._database.execute(query, params)


    def _save_cpu_metric(self, sample: MetricSample) -> None:
        query = """INSERT INTO cpu_metrics (
        utilization_percent,
        user_percent,
        system_percent,
        idle_percent,
        iowait_percent,
        irq_percent,
        softirq_percent,
        steal_percent,
        server_id,
        collected_at
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""
        params = (sample.metric.utilization_percent,
                  sample.metric.user_percent,
                  sample.metric.system_percent,
                  sample.metric.idle_percent,
                  sample.metric.iowait_percent,
                  sample.metric.irq_percent,
                  sample.metric.softirq_percent,
                  sample.metric.steal_percent,
                  sample.server_id,
                  sample.collected_at)
        self._database.execute(query, params)


    def get_latest_metric(self, server_id: UUID, metric_type: MetricType) -> MetricSample | None:
        getters = {
            MetricType.MEMORY: self._get_latest_memory_metric,
            MetricType.LOAD: self._get_latest_load_metric,
            MetricType.CPU: self._get_latest_cpu_metric
        }
        return getters[metric_type](server_id)


    def _get_latest_memory_metric(self, server_id: UUID) -> MetricSample | None:
        query = """SELECT 
        collected_at,
        memory_total_bytes,
        memory_available_bytes,
        swap_total_bytes,
        swap_free_bytes
        FROM memory_metrics
        WHERE server_id = %s
        ORDER BY collected_at DESC, id DESC
        LIMIT 1"""
        params = (server_id,)
        row = self._database.fetchone(query, params)
        if row is None:
            return None
        return MetricSample(
            server_id=server_id,
            collected_at=row[0],
            metric=MemoryMetrics(*row[1:])
        )

    def _get_latest_load_metric(self, server_id: UUID) -> MetricSample | None:
        query = """
        SELECT
        collected_at,
        load_average_1min,
        load_average_5min,
        load_average_15min
        FROM load_metrics
        WHERE server_id = %s
        ORDER BY collected_at DESC, id DESC
        LIMIT 1
        """
        params = (server_id,)
        row = self._database.fetchone(query, params)
        if row is None:
            return None
        return MetricSample(
            server_id=server_id,
            collected_at=row[0],
            metric=LoadMetrics(*row[1:])
        )

    def _get_latest_cpu_metric(self, server_id: UUID) -> MetricSample | None:
        query = """
        SELECT
        collected_at,
        utilization_percent,
        user_percent,
        system_percent,
        idle_percent,
        iowait_percent,
        irq_percent,
        softirq_percent,
        steal_percent
        FROM cpu_metrics
        WHERE server_id = %s
        ORDER BY collected_at DESC, id DESC
        LIMIT 1
        """
        params = (server_id,)
        row = self._database.fetchone(query, params)
        if row is None:
            return None
        return MetricSample(
            server_id=server_id,
            collected_at=row[0],
            metric=CPUMetrics(*row[1:])
        )


    def get_metric_history(self, 
                           server_id: UUID, 
                           metric_type: MetricType,
                           start: datetime,
                           end: datetime
                           ) -> MetricSample | None:
        getters = {
            MetricType.MEMORY: self._get_memory_history,
            MetricType.LOAD: self._get_load_history,
            MetricType.CPU: self._get_cpu_history
        }
        return getters[metric_type](server_id, start, end)


    def _get_memory_history(self, 
                            server_id: UUID, 
                            start: datetime, 
                            end: datetime
                            ) -> list[MetricSample] | None:
        query = """ 
        SELECT
        collected_at,
        memory_total_bytes,
        memory_available_bytes,
        swap_total_bytes,
        swap_free_bytes
        FROM memory_metrics
        WHERE server_id = %s
        AND collected_at >= %s
        AND collected_at <= %s
        ORDER BY collected_at ASC
        """
        params = (server_id, start, end)
        rows = self._database.fetchall(query, params)
        if rows is None:
            return None
        metrics = []
        for row in rows:
            metrics.append(MetricSample(server_id=server_id,
                                        collected_at=row[0],
                                        metric=MemoryMetrics(*row[1:])
                                        )
                            )
        return metrics

    def _get_load_history(self,
                          server_id: UUID,
                          start: datetime,
                          end: datetime
                          ) -> list[MetricSample] | None:
        query = """ 
        SELECT
        collected_at,
        load_average_1min,
        load_average_5min,
        load_average_15min
        FROM load_metrics
        WHERE server_id = %s
        AND collected_at >= %s
        AND collected_at <= %s
        ORDER BY collected_at ASC
        """
        params = (server_id, start, end)
        rows = self._database.fetchall(query, params)
        if rows is None:
            return None
        metrics = []
        for row in rows:
            metrics.append(MetricSample(server_id=server_id,
                                        collected_at=row[0],
                                        metric=LoadMetrics(*row[1:])
                                        )
                            )
        return metrics

    def _get_cpu_history(self,
                         server_id: UUID,
                         start: datetime,
                         end: datetime
                         ) -> list[MetricSample] | None:
        query = """ 
        SELECT
        collected_at,
        utilization_percent,
        user_percent,
        system_percent,
        idle_percent,
        iowait_percent,
        irq_percent,
        softirq_percent,
        steal_percent
        FROM cpu_metrics
        WHERE server_id = %s
        AND collected_at >= %s
        AND collected_at <= %s
        ORDER BY collected_at ASC
        """
        params = (server_id, start, end)
        rows = self._database.fetchall(query, params)
        if rows is None:
            return None
        metrics = []
        for row in rows:
            metrics.append(MetricSample(server_id=server_id,
                                        collected_at=row[0],
                                        metric=CPUMetrics(*row[1:])
                                    )
                            )
        return metrics