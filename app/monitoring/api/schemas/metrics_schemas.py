from pydantic import BaseModel, ConfigDict, Field
from uuid import UUID
from datetime import datetime
from app.monitoring.domain.metrics import MemoryMetrics, LoadMetrics, CPUMetrics

class MetricSampleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    server_id: UUID
    collected_at: datetime
    metric: MemoryMetrics | LoadMetrics | CPUMetrics
