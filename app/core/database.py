import psycopg
from psycopg import Connection
from psycopg_pool import ConnectionPool, PoolClosed
import logging

logger = logging.getLogger(__name__)

class Database():

    def __init__(self, 
                 host: str, 
                 db_name: str, 
                 db_user: str, 
                 db_password: str, 
                 db_port: int = 5432):
        self._pool = ConnectionPool(kwargs={
        "host": host,
        "port": db_port,
        "dbname": db_name,
        "user": db_user,
        "password": db_password
            }
        , min_size=2, max_size=5, open=False
        )

    def open_pool(self) -> None:
        logger.info("Opening database pool connections")
        self._pool.open(wait=True)

    def close_pool(self) -> None:
        logger.info("Closing database pool connections")
        self._pool.close()


    def connect(self) -> Connection:
        if self._pool.closed:
            raise PoolClosed()
        return self._pool.connection()

    def execute(self, query: str, params: tuple | None = None) -> None:
        with self.connect() as conn:
            with conn.cursor() as cur:
                logger.debug(f"Executing SQL query: {query}")
                cur.execute(query, params)

    def fetchone(self, query: str, params: tuple | None = None) -> tuple | None:
        with self.connect() as conn:
            with conn.cursor() as cur:
                logger.debug(f"Executing SQL query: {query}")
                cur.execute(query, params)
                return cur.fetchone()

    def fetchall(self, query: str, params: tuple | None = None) -> list[tuple] | None:
        with self.connect() as conn:
            with conn.cursor() as cur:
                logger.debug(f"Executing SQL query: {query}")
                cur.execute(query, params)
                return cur.fetchall()



        
                