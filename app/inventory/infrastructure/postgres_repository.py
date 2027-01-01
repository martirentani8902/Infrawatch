import psycopg
from uuid import UUID
from psycopg import sql
from app.inventory.domain.server import Server, ServerData, ServerRole, ServerStatus
from app.inventory.domain.repository import ServerRepository
from app.inventory.domain.ssh_config import SSHConfig
from app.core.database import Database
from app.inventory.infrastructure.exceptions import ServerNotFound, BulkDeletionResult, BulkCreationResult, BulkUpdateResult, ServerCreationFailure, ServerUpdateFailure, DuplicateHostnameError, DuplicateIPError, NullValueError

class ServerPostgresRepository(ServerRepository):

    def __init__(self, database: Database):
        self._database = database

    def add_servers(self, servers: list[Server]) -> BulkCreationResult:
        servers_added = []
        servers_failed = []
        query = """INSERT INTO servers (id, 
        hostname, 
        ip_address, 
        role, 
        status, 
        ssh_enabled, 
        ssh_port,
        ssh_user) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"""
        for server in servers:
            try:
                with self._database.connect() as conn:
                    with conn.cursor() as cur:
                            cur.execute(query,(
                                server.uuid,
                                server.hostname, 
                                server.ip_address, 
                                server.role, 
                                server.status,
                                server.ssh.enabled,
                                server.ssh.port,
                                server.ssh.user
                                )
                            )
            except psycopg.errors.UniqueViolation as e:
                if e.diag.constraint_name == "servers_hostname_key":
                    servers_failed.append(ServerCreationFailure(server, DuplicateHostnameError(server.hostname)))
                elif e.diag.constraint_name == "servers_ip_address_key":
                    servers_failed.append(ServerCreationFailure(server, DuplicateIPError(server.ip_address)))
            except psycopg.errors.NotNullViolation as e:
                servers_failed.append(ServerCreationFailure(server, NullValueError(e.diag.column_name)))
            else:
                servers_added.append(server)
        return BulkCreationResult(servers_added, servers_failed)
                

    def delete_all_servers(self) -> None:
        with self._database.connect() as conn:
            with conn.cursor() as cur:
                query = "DELETE FROM servers"
                cur.execute(query)

    def get_all_servers(self, role: ServerRole | None = None, 
                        status: ServerStatus | None = None, 
                        order_by: ServerData | None = None) -> list[Server]:
        servers = []
        conditions= []
        params = []
        query = sql.SQL("""SELECT id, 
                        hostname, 
                        ip_address, 
                        role, 
                        status, 
                        ssh_enabled,
                        ssh_port,
                        ssh_user 
                        FROM servers""")
        if role is not None:
            conditions.append(sql.SQL("role = %s"))
            params.append(role.value)
        if status is not None:
            conditions.append(sql.SQL("status = %s"))
            params.append(status.value)
        if conditions:
            query += sql.SQL(" WHERE ") + sql.SQL(" AND ").join(conditions)
        if order_by is not None:
            query += sql.SQL(" ORDER BY {}").format(sql.Identifier(order_by.value))
        else:
            query += sql.SQL(" ORDER BY hostname")
        with self._database.connect() as conn:
            with conn.cursor() as cur:
                cur.execute(query, params)
                for tupla in cur.fetchall():
                    server = Server(tupla[1], 
                                    str(tupla[2]), 
                                    tupla[3], 
                                    tupla[4], 
                                    tupla[0], 
                                    SSHConfig(tupla[5], tupla[6], tupla[7])
                                    )
                    servers.append(server)
        return servers

    def get_server_by_uuid(self, uuid: UUID) -> Server:
        query = """SELECT 
        id, 
        hostname, 
        ip_address, 
        role, 
        status, 
        ssh_enabled, 
        ssh_port, 
        ssh_user
        FROM servers 
        WHERE id = %s
        """
        with self._database.connect() as conn:
            with conn.cursor() as cur:
                cur.execute(query,(uuid,))
                if cur.rowcount == 0:
                    raise ServerNotFound(uuid)
                tupla_servidor = cur.fetchone()
                return Server(tupla_servidor[1], 
                              str(tupla_servidor[2]), 
                              tupla_servidor[3], 
                              tupla_servidor[4], 
                              tupla_servidor[0],
                              SSHConfig(*tupla_servidor[5:])
                              )

    def delete_servers(self, uuids: list[UUID]) -> BulkDeletionResult:
        not_found: list[UUID] = []
        deleted: list[UUID] = []
        query = "DELETE FROM servers WHERE id = %s"

        with self._database.connect() as conn:
            with conn.cursor() as cur:
                for uuid in set(uuids):
                    cur.execute(query, (uuid,))
                    if cur.rowcount == 0:
                        not_found.append(uuid)
                    else:
                        deleted.append(uuid)
        return BulkDeletionResult(deleted, not_found)

    def update_servers(self, servers: list[Server]) -> BulkUpdateResult:
        updated: list[Server] = []
        not_found: list[UUID] = []
        failed: list[ServerUpdateFailure] = []
        query = """UPDATE servers SET hostname = %s, 
        ip_address = %s, 
        role = %s, 
        status = %s,
        ssh_enabled = %s,
        ssh_port = %s,
        ssh_user = %s
        WHERE id = %s"""
        for server in servers:
            try:
                with self._database.connect() as conn:
                    with conn.cursor() as cur:
                        cur.execute(query,(
                            server.hostname,
                            server.ip_address,
                            server.role, 
                            server.status, 
                            server.ssh.enabled,
                            server.ssh.port,
                            server.ssh.user,
                            server.uuid
                            )
                        )
                        if cur.rowcount == 0:
                            raise ServerNotFound(server.uuid)
            except psycopg.errors.UniqueViolation as e:
                constraint = e.diag.constraint_name
                if constraint == "servers_hostname_key":
                    failed.append(
                        ServerUpdateFailure(
                            server, 
                            DuplicateHostnameError(server.hostname)
                        )
                    )
                elif constraint == "servers_ip_address_key":
                    failed.append(
                        ServerUpdateFailure(
                            server, 
                            DuplicateIPError(server.ip_address)
                        )
                    )
                else:
                    raise
            except psycopg.errors.NotNullViolation as e:
                failed.append(
                    ServerUpdateFailure(
                        server, 
                        NullValueError(e.diag.column_name)
                    )
                )
            except ServerNotFound:
                not_found.append(server.uuid)
            else:
                updated.append(server)
        return BulkUpdateResult(updated, failed, not_found)
                        
            