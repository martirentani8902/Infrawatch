from app.monitoring.domain.metrics import MemoryMetrics

METRIC_MAP = {"MemTotal": "memory_total_bytes",
       "MemAvailable": "memory_available_bytes",
       "SwapTotal": "swap_total_bytes",
       "SwapFree": "swap_free_bytes"}

class ProcMemInfoCollector():

    command = "cat /proc/meminfo"

    def parse(self, data: str) -> MemoryMetrics:
        memory_data = {}
        for line in data.splitlines():
            words = line.split()
            if len(words) < 2:
                continue
            metric = words[0].rstrip(":")
            if metric in METRIC_MAP:
                memory_data[METRIC_MAP[metric]] = int(words[1]) * 1024

        return MemoryMetrics(**memory_data)

    