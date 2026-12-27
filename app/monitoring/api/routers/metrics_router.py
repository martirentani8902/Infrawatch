from fastapi import APIRouter, Depends, HTTPException, status
from uuid import UUID
from typing import Annotated
from datetime import datetime
from pydantic import AwareDatetime
from app.inventory.exceptions import ServerNotFound
from app.monitoring.exceptions import SSHDisabled, SSHTimeout, SSHAuthenticationError, InvalidTimeRange
from app.monitoring.api.schemas.metrics_schemas import MetricSampleResponse
from app.monitoring.domain.metrics import MetricType
from app.monitoring.api.dependencies import get_monitor
from app.monitoring.service import MonitoringService

MonitoringDep = Annotated[
    MonitoringService,
    Depends(get_monitor)
]

router = APIRouter(prefix="/monitoring", tags=["Monitoring"])

@router.get("/servers/{server_id}/metrics/{metric_type}", response_model=MetricSampleResponse)
def get_latest_metric(server_id: UUID, metric_type: MetricType, monitor: MonitoringDep):
    sample = monitor.get_latest_metric(server_id, metric_type)
    if sample is None:
        raise HTTPException(
            status_code=404,
            detail={
                "message": str(ServerNotFound([server_id]))
            }
        )
    return sample

@router.get("/servers/{server_id}/metrics/{metric_type}/history", response_model=list[MetricSampleResponse])
def get_metric_history(server_id: UUID, 
                       metric_type: MetricType, 
                       start: AwareDatetime, 
                       end: AwareDatetime,
                       monitor: MonitoringDep):
    try:
        samples = monitor.get_metric_history(server_id, metric_type, start, end)
    except InvalidTimeRange as e:
        raise HTTPException(
            status_code=422,
            detail= str(e)
        ) from e
    if samples is None:
        raise HTTPException(
            status_code=404,
            detail={
                "message": str(ServerNotFound([server_id]))
            }
        )
    return samples

@router.post("/servers/{server_id}/collect/all", status_code=200)
def collect_all_metrics(server_id: UUID, monitor: MonitoringDep):
    try:
        failed = monitor.collect_all(server_id)
    except ServerNotFound as e:
        raise HTTPException(
            status_code=404,
            detail={
                "message": str(e)
            }
        ) from e
    except SSHDisabled as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail= str(e)
        ) from e
    except SSHTimeout as e:
        raise HTTPException(
            status_code=504,
            detail= str(e)
        ) from e 
    except SSHAuthenticationError as e:
        raise HTTPException(
            status_code=502,
            detail= str(e)
        ) from e 
    if failed:
        collected = [metric.value for metric in MetricType if metric not in failed]
        return {
            "status": "partial_success",
            "collected": collected,
            "failed": failed 
        }
    else:
        return {
            "status": "success"
        }

@router.post("/servers/{server_id}/collect/{metric_type}", status_code=200)
def collect_metric(server_id: UUID, 
                   metric_type: MetricType, 
                   monitor: MonitoringDep):
    try:
        monitor.collect_metric(server_id, metric_type)
    except ServerNotFound as e:
        raise HTTPException(
            status_code=404,
            detail={
                "message": str(e)
            }
        ) from e
    except SSHDisabled as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail= str(e)
        ) from e
    except SSHTimeout as e:
        raise HTTPException(
            status_code=504,
            detail= str(e)
        ) from e 
    except SSHAuthenticationError as e:
        raise HTTPException(
            status_code=502,
            detail= str(e)
        ) from e 
    return {
        "status": "success"
    }



