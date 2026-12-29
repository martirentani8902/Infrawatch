import paramiko
from app.monitoring.exceptions import SSHTimeout, SSHAuthenticationError

class SSHTransport():

    def __init__(self, hostname: str, 
                 port: int, 
                 username: str,
                 private_key_path: str,
                 known_hosts_path: str):
        self._hostname = hostname
        self._port = port
        self._username = username
        self._private_key_path = private_key_path
        self._client = paramiko.SSHClient()
        self._client.load_host_keys(known_hosts_path)

    def connect(self) -> None:
        try:
            self._client.connect(hostname=self._hostname,
                                port=self._port,
                                username=self._username,
                                key_filename=self._private_key_path,
                                timeout=10,
                                allow_agent=False,
                                look_for_keys=False)
        except TimeoutError as e:
            raise SSHTimeout(self._hostname) from e
        except paramiko.ssh_exception.AuthenticationException as e:
            raise SSHAuthenticationError() from e

    def execute_command(self, command: str) -> dict[str, str | int]:
        stdin, stdout, stderr = self._client.exec_command(command, timeout=10)

        output = {"stdout": stdout.read().decode("utf-8"),
                  "stderr": stderr.read().decode("utf-8"),
                  "exit_status": stdout.channel.recv_exit_status()}
        
        return output


    def close(self) -> None:
        self._client.close()