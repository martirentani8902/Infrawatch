from app.monitoring.domain.metrics import LoadMetrics

class ProcLoadAvgCollector():

    command = "cat /proc/loadavg"

    def parse(self, data: str) -> LoadMetrics:
        numbers = data.split()
        return LoadMetrics(float(numbers[0]), float(numbers[1]), float(numbers[2]))