from dataclasses import dataclass
from datetime import datetime
from uuid import UUID
from enum import StrEnum

class MetricType(StrEnum):
    MEMORY = "memory"
    LOAD = "load"
    CPU = "cpu"

@dataclass(frozen=True)
class MemoryMetrics:
    memory_total_bytes: int | None = None
    memory_available_bytes: int | None = None
    swap_total_bytes: int | None = None
    swap_free_bytes: int | None = None

@dataclass(frozen=True)
class LoadMetrics():
    load_average_1min: float | None = None
    load_average_5min: float | None = None
    load_average_15min: float | None = None

@dataclass(frozen=True)
class CPUCounters:
    user: int
    nice: int
    system: int
    idle: int
    iowait: int
    irq: int
    softirq: int
    steal: int

    @property
    def total_ticks(self) -> int:
        return self.user + self.nice + self.system + self.idle + self.iowait + self.irq + self.softirq + self.steal

@dataclass(frozen=True)
class CPUMetrics:
    utilization_percent: float | None = None
    user_percent: float | None = None
    system_percent: float | None = None
    idle_percent: float | None = None
    iowait_percent: float | None = None
    irq_percent: float | None = None
    softirq_percent: float | None = None
    steal_percent: float | None = None

    @classmethod
    def from_counters(cls, 
                      previous: CPUCounters,
                      current: CPUCounters
                      ) -> CPUMetrics:
        delta_user = current.user - previous.user
        delta_nice = current.nice - previous.nice
        delta_system = current.system - previous.system
        delta_idle = current.idle - previous.idle
        delta_iowait = current.iowait - previous.iowait
        delta_irq = current.irq - previous.irq
        delta_softirq = current.softirq - previous.softirq
        delta_steal = current.steal - previous.steal
        delta_total = current.total_ticks - previous.total_ticks
        utilization_percent = (delta_total - delta_idle - delta_iowait) / delta_total * 100
        user_percent = delta_user / delta_total * 100
        system_percent = delta_system / delta_total * 100
        idle_percent = delta_idle / delta_total * 100
        iowait_percent = delta_iowait / delta_total * 100
        irq_percent = delta_irq / delta_total * 100
        softirq_percent = delta_softirq / delta_total * 100
        steal_percent = delta_steal / delta_total * 100
        return cls(utilization_percent,
                    user_percent,
                    system_percent,
                    idle_percent,
                    iowait_percent,
                    irq_percent,
                    softirq_percent,
                    steal_percent
                    )


@dataclass(frozen=True)
class MetricSample[T: (MemoryMetrics, LoadMetrics, CPUMetrics)]:
    server_id: UUID
    collected_at: datetime
    metric: T