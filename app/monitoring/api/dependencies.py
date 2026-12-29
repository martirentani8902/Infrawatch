from fastapi import Request
from app.monitoring.service import MonitoringService

def get_monitor(request: Request) -> MonitoringService:
    return request.app.state.monitoring_service