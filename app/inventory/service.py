from uuid import UUID
from app.inventory.domain.server import Server, ServerRole, ServerStatus, ServerData
from app.inventory.domain.repository import ServerRepository
from app.inventory.domain.ssh_config import SSHConfig
from app.inventory.infrastructure.exceptions import BulkCreationResult, BulkUpdateResult, BulkDeletionResult

UPDATABLE_FIELDS = ("hostname", "ip_address", "role", "status", "ssh")
UPDATABLE_SSH_FIELDS = ("enabled", "port", "user")

class ServerService():

    def __init__(self, repository: ServerRepository):
        self._repository = repository

    def add_servers(self, servers: list[Server]) -> BulkCreationResult:
        return self._repository.add_servers(servers)
    
    def delete_all_servers(self) -> None:
        self._repository.delete_all_servers()

    def get_all_servers(self, role: ServerRole | None = None, 
                        status: ServerStatus | None = None,
                        order_by: ServerData | None = None) -> list[Server]:
        return self._repository.get_all_servers(role, status, order_by)

    def get_server_by_uuid(self, uuid: UUID) -> Server:
        return self._repository.get_server_by_uuid(uuid)

    def delete_servers(self, uuids: list[UUID]) -> BulkDeletionResult:
        return self._repository.delete_servers(uuids)

    def update_servers(self, updates: dict[UUID, dict]) -> BulkUpdateResult:
        servers = []
        for server_id, changes in updates.items():
            server = self._repository.get_server_by_uuid(server_id)

            for attribute, value in changes.items():
                if attribute in UPDATABLE_FIELDS:
                    if attribute == "ssh":
                        self._apply_ssh_changes(server.ssh, value)
                    else:
                        setattr(server, attribute, value)
                else:
                    raise ValueError(f"Attribute {attribute} cannot be updated")
            servers.append(server)

        return self._repository.update_servers(servers)
        

    def _apply_ssh_changes(self, ssh: SSHConfig, changes: dict) -> None:
        for attribute, value in changes.items():
            if attribute not in UPDATABLE_SSH_FIELDS:
                raise ValueError(f"SSH attribute {attribute} cannot be updated")

            if attribute == "enabled":
                if not isinstance(value, bool):
                    raise TypeError("Enabled must be a boolean")

                if value:
                    ssh.enable()
                else:
                    ssh.disable()
            else:
                setattr(ssh, attribute, value)
