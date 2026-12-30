import app.inventory.exceptions as exceptions
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from typing import Annotated
from app.inventory.api.dependencies import get_inventory
from app.inventory.api.schemas.server_schemas import ServerPost, ServerResponse, ServerPatch, ServerChanges, ServerPut
from app.inventory.service import ServerService
from app.inventory.domain.server import Server, ServerRole, ServerStatus, ServerData
from app.inventory.domain.ssh_config import SSHConfig
from app.inventory.domain.repository import ServerRepository

router = APIRouter(prefix="/inventory", tags=["Inventory"])

@router.get("/servers", response_model=list[ServerResponse])
def get_servers(inventory: Annotated[ServerService, Depends(get_inventory)], 
                role: ServerRole | None = None,
                status: ServerStatus | None = None,
                order_by: ServerData | None = None):
    return inventory.get_all_servers(role, status, order_by)

@router.get("/servers/{server_id}", response_model=ServerResponse)
def get_server(server_id: UUID, inventory: Annotated[ServerService, Depends(get_inventory)]):
    try: 
        server = inventory.get_server_by_uuid(server_id)
    except exceptions.ServerNotFound:
        raise HTTPException (
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Server not found"
        )
    return server

@router.post("/servers")
def add_servers(servers: list[ServerPost], inventory: Annotated[ServerService, Depends(get_inventory)]):
    try:
        server_list = [Server(hostname = server.hostname,
                            ip_address = server.ip_address,
                            role = server.role,
                            status = server.status,
                            ssh_config = (SSHConfig(**server.ssh.model_dump()) if server.ssh is not None else None)
                            ) for server in servers   
                    ]
    except (ValueError, TypeError) as e:
        raise HTTPException (
            status_code=422,
            detail= str(e)
        ) from e
    result = inventory.add_servers(server_list)
    if len(result.created) == len(server_list):
        status = "success"
    elif len(result.failed) == len(server_list):
        status = "failed"
    else:
        status = "partial success"
    failed = []
    for fail in result.failed:
        json = {}
        json["hostname"] = fail.server.hostname
        json["error"] = str(fail.exception)
        failed.append(json)
    return {
        "status": status,
        "total": len(server_list),
        "created_count": len(result.created),
        "failed_count": len(result.failed),
        "created": result.created,
        "failed": failed
    }

@router.delete("/servers")
def delete_servers(uuid_list: list[UUID], inventory: Annotated[ServerService, Depends(get_inventory)], all: bool = False):
    if all:
        inventory.delete_all_servers()
    else:
        result = inventory.delete_servers(uuid_list)
        if len(result.deleted) == len(uuid_list):
            status = "success"
        elif len(result.failed) == len(uuid_list):
            status = "failed"
        else:
            status = "partial success"
        not_found = []
        for uuid in result.not_found:
            not_found.append(uuid)
        return {
            "status": status,
            "total": len(uuid_list),
            "deleted_count": len(result.deleted),
            "not_found_count": len(result.not_found),
            "deleted": result.deleted,
            "not_found": result.not_found
        }

@router.put("/servers")
def update_servers(servers: list[ServerPut], inventory: Annotated[ServerService, Depends(get_inventory)]):
    updates = {
        server.uuid: server.model_dump(
            exclude={"uuid"}
        )
        for server in servers
    }
    try:
        result = inventory.update_servers(updates)
    except (ValueError, TypeError) as e:
        raise HTTPException(
            status_code=422,
            detail= str(e)
        ) from e
    else:
        if len(result.updated) == len(servers):
            status = "success"
        if (len(result.failed) + len(result.not_found)) == len(servers):
            status = "failed"
        else:
            status = "partial success"
        failed = []
        for fail in result.failed:
            json = {}
            json["hostname"] = fail.server.hostname
            json["error"] = str(fail.exception)
            failed.append(json)
        not_found = []
        for uuid in result.not_found:
            not_found.append(uuid)
        return{
            "status": status,
            "total": len(servers),
            "updated_count": len(result.updated),
            "failed_count": len(result.failed),
            "not_found_count": len(result.not_found),
            "updated": result.updated,
            "failed": failed,
            "not_found": not_found
        }


@router.patch("/servers")
def patch_servers(servers: list[ServerPatch], inventory: Annotated[ServerService, Depends(get_inventory)]):
    updates = {
        server.uuid: server.model_dump(
            exclude_unset=True,
            exclude={"uuid"}
        )
        for server in servers
    }
    try:
        result = inventory.update_servers(updates)
    except (ValueError, TypeError) as e:
        raise HTTPException(
            status_code=422,
            detail= str(e)
        ) from e
    else:
        if len(result.updated) == len(servers):
            status = "success"
        if (len(result.failed) + len(result.not_found)) == len(servers):
            status = "failed"
        else:
            status = "partial success"
        failed = []
        for fail in result.failed:
            json = {}
            json["hostname"] = fail.server.hostname
            json["error"] = str(fail.exception)
            failed.append(json)
        not_found = []
        for uuid in result.not_found:
            not_found.append(uuid)
        return{
            "status": status,
            "total": len(servers),
            "updated_count": len(result.updated),
            "failed_count": len(result.failed),
            "not_found_count": len(result.not_found),
            "updated": result.updated,
            "failed": failed,
            "not_found": not_found
        }





