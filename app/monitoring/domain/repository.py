from abc import ABC, abstractmethod
from uuid import UUID
from datetime import datetime
from app.monitoring.domain.metrics import MetricSample, MetricType

class MetricsRepository(ABC):

    @abstractmethod
    def save_metric(self, sample: MetricSample) -> None:
        pass

    @abstractmethod
    def get_latest_metric(self, server_id: UUID, 
                          metric_type: MetricType
                          ) -> MetricSample | None:
        pass

    @abstractmethod
    def get_metric_history(self, server_id: UUID,
                           metric_type: MetricType,
                           start: datetime,
                           end: datetime
                           ) -> list[MetricSample]:
        pass

    
