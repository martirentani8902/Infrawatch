from abc import ABC, abstractmethod
from uuid import UUID
from app.inventory.domain.server import Server, ServerData, ServerRole, ServerStatus

class ServerRepository(ABC):

    @abstractmethod
    def add_servers(self, servers: list[Server]) -> None:
        pass

    @abstractmethod
    def delete_all_servers(self) -> None:
        pass

    @abstractmethod
    def get_all_servers(self, order_by: ServerRole,
                        role: ServerRole,
                        status: ServerStatus) -> list[Server]:
        pass

    @abstractmethod
    def get_server_by_uuid(self, uuid: UUID) -> Server:
        pass

    @abstractmethod
    def delete_servers(self, uuids: list[UUID]) -> None:
        pass

    @abstractmethod
    def update_servers(self, uuids: list[Server]) -> None:
        pass

    

    

    