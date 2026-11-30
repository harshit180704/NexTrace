from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from time import perf_counter

from monitoring.icmp import ping_host
from monitoring.dns import resolve_dns
from monitoring.tcp import check_tcp
from monitoring.bandwidth import (
    measure_bandwidth,
    get_interfaces
)


def collect_metrics():
    start = perf_counter()

    tasks = {
        "icmp": ping_host,
        "dns": resolve_dns,
        "tcp": check_tcp,
        "bandwidth": measure_bandwidth,
        "interfaces": get_interfaces
    }

    results = {}

    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = {
            name: executor.submit(function)
            for name, function in tasks.items()
        }

        for name, future in futures.items():
            try:
                results[name] = future.result()
            except Exception as exc:
                results[name] = {
                    "status": "error",
                    "error": str(exc)
                }

    results["timestamp"] = (
        datetime.now(timezone.utc).isoformat()
    )

    results["collection_time_ms"] = round(
        (perf_counter() - start) * 1000, 2
    )

    return results
