class CollectionError(Exception):
    """Error durante la recoleccion de una metrica"""
    pass

class SSHDisabled(Exception):
    """The server has SSH disabled"""
    pass