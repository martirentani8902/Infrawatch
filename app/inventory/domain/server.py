import ipaddress
import uuid
from enum import StrEnum
from app.inventory.domain.ssh_config import SSHConfig

class ServerData(StrEnum):
    HOSTNAME = "hostname"
    IP_ADDRESS = "ip_address"
    ROLE = "role"
    STATUS = "status"

class ServerRole(StrEnum):
    APPLICATION = "application"
    DATABASE = "database"
    LOAD_BALANCER = "load_balancer"
    FIREWALL = "firewall"
    PROXY = "proxy"
    UNDEFINED = "undefined"

class ServerStatus(StrEnum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    MAINTENANCE = "maintenance"
    UNKNOWN = "unknown"

class Server():

    def __init__(self,
                 hostname: str, 
                 ip_address: str, 
                 role: ServerRole = ServerRole("undefined"), 
                 status: ServerStatus = ServerStatus("unknown"),
                 server_id: uuid.UUID | None = None,
                 ssh_config: SSHConfig | None = None):
        self._uuid = server_id if server_id is not None else uuid.uuid4()
        self.hostname = hostname
        self.ip_address = ip_address
        self.role = role
        self.status = status
        self.ssh = ssh_config if ssh_config is not None else SSHConfig()
        

    @property
    def uuid(self) -> uuid:
        return self._uuid


    @property
    def hostname(self) -> str:
        return self._hostname

    @hostname.setter
    def hostname(self, name: str) -> None:
        if isinstance(name, str):
            if not name.strip():
                raise ValueError("The hostname cannot be empty")
            else:
                self._hostname = name
        else:
            raise TypeError("Hostname data is not a string")


    @property
    def ip_address(self) -> str:
        return self._ip_address

    @ip_address.setter
    def ip_address(self, ip: str) -> None:
        if isinstance(ip, str):
            if ipaddress.ip_address(ip):
                self._ip_address = ip
            else:
                raise ValueError("The address is not an IP")
        else:
            raise TypeError("The address data is not a string")


    @property
    def role(self) -> ServerRole:
        return self._role

    @role.setter
    def role(self, role: ServerRole) -> None:
        try:
            self._role = ServerRole(role)
        except ValueError as error:
            raise ValueError("The role is not valid")


    @property
    def status(self) -> ServerStatus:
        return self._status

    @status.setter
    def status(self, status: ServerStatus) -> None:
        try:
            self._status = ServerStatus(status)
        except ValueError as error:
            raise ValueError("Status is not valid") from error


    @property
    def ssh(self) -> SSHConfig:
        return self._ssh

    @ssh.setter
    def ssh(self, config: SSHConfig) -> None:
        if not isinstance(config, SSHConfig):
            raise TypeError("Invalid SSH Configuration")
        self._ssh = config
