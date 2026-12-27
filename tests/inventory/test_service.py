import pytest
from unittest.mock import Mock
from uuid import UUID
from app.inventory.service import ServerService
from app.inventory.domain.repository import ServerRepository
from app.inventory.domain.server import Server

repository = Mock(spec=ServerRepository)
server = Server("Test", "10.10.10.20")

repository.get_all_servers.return_value = [server]
repository.get_server_by_uuid.return_value = server


def test_service_get_all_servers():
    service = ServerService(repository)
    assert service.get_all_servers() == [server]

@pytest.mark.parametrize("uuid", [server.uuid])
def test_service_get_server_by_uuid(uuid: UUID):
    service = ServerService(repository)
    assert service.get_server_by_uuid(uuid) is server