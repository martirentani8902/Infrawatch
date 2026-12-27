from uuid import UUID


class ServerAlreadyExist(Exception):
    pass

class ServerNotFound(Exception):

    def __init__(self, server_ids: list[UUID]):
        self.server_ids = server_ids
        super().__init__(f"Servers not found {', '.join(map(str, server_ids))}")

class CreationFailed(Exception):
    pass

class ServerInventoryEmpty(Exception):
    pass

class DuplicateHostnameError(Exception):
    pass

class DuplicateIPError(Exception):
    pass