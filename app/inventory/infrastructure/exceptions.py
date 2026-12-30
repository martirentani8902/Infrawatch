from dataclasses import dataclass, field
from uuid import UUID
from app.inventory.domain.server import Server

class RepositoryError(Exception):
    pass

class DuplicateHostnameError(RepositoryError):

    def __init__(self, hostname: str):
        self.hostname = hostname
        super().__init__(f"Hostname {hostname} already exists")

class DuplicateIPError(RepositoryError):

    def __init__(self, ip: str):
        self.ip = ip
        super().__init__(f"IP address {ip} is already assigned")

class NullValueError(RepositoryError):

    def __init__(self, field: str):
        self.field = field
        super().__init__(f"{field} data cannot be null")

class ServerNotFound(Exception):
    def __init__(self, uuid: UUID):
        super().__init__(f"Server {uuid} not found")

@dataclass
class ServerCreationFailure:
    server: Server
    exception: RepositoryError

@dataclass
class ServerUpdateFailure:
    server: Server
    exception: RepositoryError

@dataclass
class BulkCreationResult:
    created: list[Server] = field(default_factory=list)
    failed: list[ServerCreationFailure] = field(default_factory=list)

@dataclass
class BulkUpdateResult:
    updated: list[Server] = field(default_factory=list)
    failed: list[ServerUpdateFailure] = field(default_factory=list)
    not_found: list[UUID] = field(default_factory=list)

@dataclass
class BulkDeletionResult:
    deleted: list[UUID] = field(default_factory=list)
    not_found: list[UUID] = field(default_factory=list)
