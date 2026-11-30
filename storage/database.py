import sqlite3
import json
from pathlib import Path

DB_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "nextrace.db"
)


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_connection() as conn:
        conn.execute("PRAGMA journal_mode=WAL")

        conn.execute("""
            CREATE TABLE IF NOT EXISTS network_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                host_status TEXT,
                latency_ms REAL,
                packet_loss REAL,
                dns_time_ms REAL,
                tcp_status TEXT,
                tcp_time_ms REAL,
                upload_mbps REAL,
                download_mbps REAL,
                collection_time_ms REAL,
                raw_metrics TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_metrics_timestamp
            ON network_metrics(timestamp)
        """)


def save_metrics(metrics):
    icmp = metrics.get("icmp", {})
    dns = metrics.get("dns", {})
    tcp = metrics.get("tcp", {})
    bandwidth = metrics.get("bandwidth", {})

    with get_connection() as conn:
        cursor = conn.execute("""
            INSERT INTO network_metrics (
                timestamp,
                host_status,
                latency_ms,
                packet_loss,
                dns_time_ms,
                tcp_status,
                tcp_time_ms,
                upload_mbps,
                download_mbps,
                collection_time_ms,
                raw_metrics
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            metrics["timestamp"],
            icmp.get("status"),
            icmp.get("avg_latency"),
            icmp.get("packet_loss"),
            dns.get("response_time_ms"),
            tcp.get("status"),
            tcp.get("connection_time_ms"),
            bandwidth.get("upload_mbps"),
            bandwidth.get("download_mbps"),
            metrics.get("collection_time_ms"),
            json.dumps(metrics)
        ))

        return cursor.lastrowid


def get_history(limit=100):
    limit = max(1, min(int(limit), 10000))

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT * FROM network_metrics
            ORDER BY id DESC
            LIMIT ?
        """, (limit,)).fetchall()

        return [dict(row) for row in reversed(rows)]


def get_record_count():
    with get_connection() as conn:
        return conn.execute(
            "SELECT COUNT(*) FROM network_metrics"
        ).fetchone()[0]
