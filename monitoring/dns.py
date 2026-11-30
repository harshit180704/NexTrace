import socket
import time
from datetime import datetime, timezone


def resolve_dns(hostname="localhost"):
    result = {
        "hostname": hostname,
        "addresses": [],
        "response_time_ms": None,
        "status": "failed",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "error": None
    }

    start = time.perf_counter()

    try:
        records = socket.getaddrinfo(hostname, None)

        result["addresses"] = sorted({
            record[4][0] for record in records
        })

        result["status"] = "success"

    except OSError as exc:
        result["error"] = str(exc)

    finally:
        result["response_time_ms"] = round(
            (time.perf_counter() - start) * 1000, 3
        )

    return result
