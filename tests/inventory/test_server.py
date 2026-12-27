from uuid import UUID, uuid4
import pytest
import ipaddress
from app.inventory.domain.server import Server, ServerRole, ServerStatus, ServerData

@pytest.mark.parametrize("field", list(ServerData))
def test_server_attributes_existence(field: ServerData):
    server = Server("prueba", "10.10.10.10")
    assert hasattr(server, field.value)

def test_server_uuid_gen():
    server = Server("test", "10.10.10.10")
    assert isinstance(server.uuid, UUID)

def test_server_assign_uuid():
    uuid_to_assign = uuid4()
    server = Server("test", "10.10.10.10", server_id=uuid_to_assign)
    assert server.uuid == uuid_to_assign

def test_server_set_uuid():
    server = Server("test", "10.10.10.10")
    with pytest.raises(AttributeError):
        server.uuid = uuid4()

def test_server_empty_hostname():
    with pytest.raises(ValueError):
        Server("", "10.10.10.10")

@pytest.mark.parametrize("hostname", [10, 5.5, True])
def test_server_type_hostname(hostname):
    with pytest.raises(TypeError):
        Server(hostname, "10.10.10.10")

@pytest.mark.parametrize("ip", ["192.168.500.1", "pepe", "255.256.255.255"])
def test_server_invalid_ip(ip):
    with pytest.raises(ValueError):
        Server("pepe", ip)

@pytest.mark.parametrize("ip", [True, 10, 10.5])
def test_server_invalid_ip_type(ip):
    with pytest.raises(TypeError):
        Server("pepe", ip)

@pytest.mark.parametrize("role", list(ServerRole))
def test_server_correct_role_assignation(role: ServerRole):
    server = Server("prueba", "10.10.10.10", role)
    assert server.role is role

@pytest.mark.parametrize("role", [role.value.upper() for role in ServerRole] + ["invalid_role"])
def test_server_incorrect_role_assignation(role: str):
    with pytest.raises(ValueError):
        Server("prueba", "10.10.10.10", role)

@pytest.mark.parametrize("status", list(ServerStatus))
def test_server_correct_status_assignation(status: ServerStatus):
    server = Server("prueba", "10.10.10.10", status=status)
    assert server.status is status

@pytest.mark.parametrize("status", [status.value.upper() for status in ServerStatus] + ["invalid_status"])
def test_server_incorrect_status_assignation(status: str):
    with pytest.raises(ValueError):
        Server("prueba", "10.10.10.10", status=status)