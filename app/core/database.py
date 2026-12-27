import psycopg
from psycopg import Connection

class Database():

    def __init__(self, 
                 host: str, 
                 db_name: str, 
                 db_user: str, 
                 db_password: str, 
                 db_port: int = 5432):
        self._host = host
        self._name = db_name
        self._user = db_user
        self._password = db_password
        self._port = db_port


    def connect(self) -> Connection:
        return psycopg.connect(host = self._host, 
                               dbname = self._name, 
                               user = self._user,
                               password = self._password,
                               port = self._port)

    def execute(self, query: str, params: tuple | None = None) -> None:
        with self.connect() as conn:
            with conn.cursor() as cur:
                cur.execute(query, params)

    def fetchone(self, query: str, params: tuple | None = None) -> tuple | None:
        with self.connect() as conn:
            with conn.cursor() as cur:
                cur.execute(query, params)
                return cur.fetchone()

    def fetchall(self, query: str, params: tuple | None = None) -> list[tuple] | None:
        with self.connect() as conn:
            with conn.cursor() as cur:
                cur.execute(query, params)
                return cur.fetchall()



        
                