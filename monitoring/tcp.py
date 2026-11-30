import socket
import time
import ipaddress
from datetime import datetime, timezone


def check_tcp(host="127.0.0.1", port=8765, timeout=2):
    if not ipaddress.ip_address(host).is_loopback:
        raise ValueError("Only local targets are supported.")

    if not 1 <= port <= 65535:
        raise ValueError("Invalid port number.")

    result = {
        "host": host,
        "port": port,
        "status": "unavailable",
        "connection_time_ms": None,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "error": None
    }

    start = time.perf_counter()

    try:
        with socket.create_connection(
            (host, port), timeout=timeout
        ):
            result["status"] = "available"
            result["connection_time_ms"] = round(
                (time.perf_counter() - start) * 1000, 3
            )

    except OSError as exc:
        result["error"] = str(exc)

    return result


