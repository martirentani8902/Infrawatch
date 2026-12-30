

class SSHConfig():

    def __init__(self, enabled: bool = False, port: int = 22, user: str = "infrawatch"):
        if not isinstance(enabled, bool):
            raise TypeError("Enabled must be a boolean")
        self._enabled = enabled
        self.port = port
        self.user = user

    @property
    def enabled(self) -> bool:
        return self._enabled

    def enable(self) -> None:
        self._enabled = True

    def disable(self) -> None:
        self._enabled = False

    @property
    def port(self) -> int:
        return self._port

    @port.setter
    def port(self, port: int) -> None:
        if type(port) is int:
            if (1 <= port <= 65535):
                self._port = port
            else:
                raise ValueError("Port number is not valid")
        else:
            raise TypeError("Port is not an integer")

    @property
    def user(self):
        return self._user

    @user.setter
    def user(self, name: str):
        if isinstance(name, str):
            if name.strip():
                self._user = name.strip()
            else:
                raise ValueError("Username cannot be empty")
        else:
            raise TypeError("Username must be a string")