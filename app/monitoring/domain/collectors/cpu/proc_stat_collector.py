from app.monitoring.domain.metrics import CPUCounters

class ProcStatCollector():

    command = "cat /proc/stat"

    def parse(self, data: str) -> CPUCounters:
        lines = data.splitlines()
        line = lines[0]
        words = line.split()
        counters = words[1:9]
        return CPUCounters(*[int(counter) for counter in counters])
