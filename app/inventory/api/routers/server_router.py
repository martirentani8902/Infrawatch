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

@router.post("/servers", status_code=201)
def add_servers(servers: list[ServerPost], inventory: Annotated[ServerService, Depends(get_inventory)]):
    server_list = [Server(hostname = server.hostname,
                          ip_address = server.ip_address,
                          role = server.role,
                          status = server.status,
                          ssh_config = (SSHConfig(**server.ssh.model_dump()) if server.ssh is not None else None)
                        ) for server in servers   
                ]
    try:
        inventory.add_servers(server_list)
    except exceptions.DuplicateHostnameError as e:
        raise HTTPException (
            status_code=409,
            detail="Hostname already exist"
        ) from e
    except exceptions.DuplicateIPError as e:
        raise HTTPException (
            status_code=409,
            detail="IP address is already assigned"
        )
    else:
        return {"message": "Servers added successfully"}

@router.delete("/servers", status_code=204)
def delete_servers(uuid_list: list[UUID], inventory: Annotated[ServerService, Depends(get_inventory)], all: bool = False):
    if all:
        inventory.delete_all_servers()
    else:
        try:
            inventory.delete_servers(uuid_list)
        except exceptions.ServerNotFound as e:
            raise HTTPException (
                status_code=404,
                detail={
                    "message": str(e),
                    "server_ids": [str(uid) for uid in e.server_ids]
                }
            ) from e
        else:
            return {"message" : "All servers deleted successfully"}

@router.put("/servers", status_code=204)
def update_servers(servers: list[ServerPut], inventory: Annotated[ServerService, Depends(get_inventory)]):
    updates = {
        server.uuid: server.model_dump(
            exclude={"uuid"}
        )
        for server in servers
    }
    try:
        inventory.update_servers(updates)
    except exceptions.ServerNotFound as error:
        raise HTTPException (
            status_code=404,
            detail={
                "message": str(error),
                "server_ids": [str(uid) for uid in error.server_ids]
            }
        ) from error
    except exceptions.DuplicateHostnameError as e:
        raise HTTPException (
            status_code=409,
            detail="Hostname already exists"
        ) from e
    except exceptions.DuplicateIPError as e:
        raise HTTPException (
            status_code=409,
            detail="IP address is already designated"
        ) from e


@router.patch("/servers", status_code=204)
def patch_servers(servers: list[ServerPatch], inventory: Annotated[ServerService, Depends(get_inventory)]):
    updates = {
        server.uuid: server.model_dump(
            exclude_unset=True,
            exclude={"uuid"}
        )
        for server in servers
    }
    try:
        inventory.update_servers(updates)
    except exceptions.ServerNotFound as e:
        raise HTTPException (
            status_code=404,
            detail={
                "message": str(e),
                "servers_ids": [str(uid) for uid in e.server_ids]
            }
        ) from e
    except exceptions.DuplicateHostnameError as e:
        raise HTTPException (
            status_code=409,
            detail="Hostname already exists"
        ) from e
    except exceptions.DuplicateIPError as e:
        raise HTTPException (
            status_code=409,
            detail="IP address is already designated"
        ) from e




