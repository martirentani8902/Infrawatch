class CollectionError(Exception):
    def __init__(self):
        super.__init__("Error when collecting metric")

class SSHDisabled(Exception):

    def __init__(self):
        super().__init__("""The server has SSH disabled""")

class SSHTimeout(Exception):

    def __init__(self, host: str):
        self._host = host
        super().__init__("""Timeout of the SSH connection to {host}""")

class SSHAuthenticationError(Exception):

    def __init__(self):
        super().__init__("""SSH Authentication error""")

class InvalidTimeRange(Exception):

    def __init__(self):
        super().__init__("""The start datetime must be earlier or equal to the end datetime""")