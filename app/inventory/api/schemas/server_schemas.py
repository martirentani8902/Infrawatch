from pydantic import BaseModel, ConfigDict, Field
from uuid import UUID
from dataclasses import dataclass
from enum import StrEnum
from app.inventory.domain.server import ServerRole, ServerStatus
from app.inventory.api.schemas.ssh_config_schemas import SSHConfigSchema, SSHConfigResponse

class ServerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uuid: UUID
    hostname: str
    ip_address: str
    role: ServerRole
    status: ServerStatus
    ssh: SSHConfigResponse

class ServerPost(BaseModel):
    hostname: str
    ip_address: str
    role: ServerRole = ServerRole.UNDEFINED
    status: ServerStatus = ServerStatus.UNKNOWN
    ssh: SSHConfigSchema | None = None

class ServerPut(BaseModel):
    uuid: UUID
    hostname: str
    ip_address: str
    role: ServerRole
    status: ServerStatus
    ssh: SSHConfigSchema

class ServerPatch(BaseModel):
    uuid: UUID
    hostname: str | None = None
    ip_address: str | None = None
    role: ServerRole | None = None
    status: ServerStatus | None = None
    ssh: SSHConfigSchema | None = None

@dataclass
class ServerChanges:
    id: UUID
    changes: dict

