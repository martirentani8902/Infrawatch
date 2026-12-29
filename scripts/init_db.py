import psycopg
from app.core.database import Database
from app.core.config import DB_HOST, DB_NAME, DB_USER, DB_PASSWORD, DB_PORT

database = Database(DB_HOST, DB_NAME, DB_USER, DB_PASSWORD, DB_PORT)

def initialize(database: Database):
    database.open_pool()
    with database.connect() as conn:
        with conn.cursor() as cur:
            query = """CREATE TABLE servers(
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            hostname TEXT NOT NULL UNIQUE,
            ip_address INET NOT NULL UNIQUE,
            role TEXT NOT NULL,
            status TEXT NOT NULL,
            ssh_enabled BOOLEAN NOT NULL DEFAULT FALSE,
            ssh_user TEXT NOT NULL DEFAULT 'infrawatch',
            ssh_port INTEGER NOT NULL DEFAULT 22 CHECK (ssh_port BETWEEN 1 AND 65535)
            )"""
            cur.execute(query)
            query = """ CREATE TABLE memory_metrics (
            id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            memory_total_bytes BIGINT NOT NULL CHECK (memory_total_bytes >= 0),
            memory_available_bytes BIGINT NOT NULL CHECK (memory_available_bytes >= 0),
            swap_total_bytes BIGINT NOT NULL CHECK (swap_total_bytes >= 0),
            swap_free_bytes BIGINT NOT NULL CHECK (swap_free_bytes >= 0),
            server_id UUID NOT NULL REFERENCES servers(id),
            collected_at TIMESTAMPTZ NOT NULL
            )"""
            cur.execute(query)
            query = """CREATE INDEX idx_memory_metrics_server_time ON memory_metrics
             (server_id, collected_at DESC) """
            cur.execute(query)
            query = """ CREATE TABLE load_metrics(
            id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            load_average_1min DOUBLE PRECISION NOT NULL CHECK (load_average_1min >= 0),
            load_average_5min DOUBLE PRECISION NOT NULL CHECK (load_average_5min >= 0),
            load_average_15min DOUBLE PRECISION NOT NULL CHECK (load_average_15min >= 0),
            server_id UUID NOT NULL REFERENCES servers(id),
            collected_at TIMESTAMPTZ NOT NULL
            )"""
            cur.execute(query)
            query = """CREATE INDEX idx_load_metrics_server_time ON load_metrics
             (server_id, collected_at DESC) """
            cur.execute(query)
            query = """CREATE TABLE cpu_metrics(
            id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            utilization_percent DOUBLE PRECISION NOT NULL CHECK (utilization_percent BETWEEN 0 AND 100),
            user_percent DOUBLE PRECISION NOT NULL CHECK (user_percent BETWEEN 0 AND 100),
            system_percent DOUBLE PRECISION NOT NULL CHECK (system_percent BETWEEN 0 AND 100),
            idle_percent DOUBLE PRECISION NOT NULL CHECK (idle_percent BETWEEN 0 AND 100),
            iowait_percent DOUBLE PRECISION NOT NULL CHECK (iowait_percent BETWEEN 0 AND 100),
            irq_percent DOUBLE PRECISION NOT NULL CHECK (irq_percent BETWEEN 0 AND 100),
            softirq_percent DOUBLE PRECISION NOT NULL CHECK (softirq_percent BETWEEN 0 AND 100),
            steal_percent DOUBLE PRECISION NOT NULL CHECK (steal_percent BETWEEN 0 AND 100),
            server_id UUID NOT NULL REFERENCES servers(id),
            collected_at TIMESTAMPTZ NOT NULL
            )"""
            cur.execute(query)
            query = """CREATE INDEX idx_cpu_metrics_server_time ON cpu_metrics
            (server_id, collected_at DESC)"""
            cur.execute(query)
    database.close_pool()

if __name__ == "__main__":
    initialize(database)