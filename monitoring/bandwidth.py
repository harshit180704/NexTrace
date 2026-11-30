import psutil
import time
from datetime import datetime, timezone


def measure_bandwidth(interval=1):
    if not 0.1 <= interval <= 10:
        raise ValueError("Invalid sampling interval.")

    before = psutil.net_io_counters()
    start = time.perf_counter()

    time.sleep(interval)

    after = psutil.net_io_counters()
    elapsed = time.perf_counter() - start

    sent = max(0, after.bytes_sent - before.bytes_sent)
    received = max(0, after.bytes_recv - before.bytes_recv)

    return {
        "upload_mbps": round(
            sent * 8 / elapsed / 1_000_000, 4
        ),
        "download_mbps": round(
            received * 8 / elapsed / 1_000_000, 4
        ),
        "bytes_sent": after.bytes_sent,
        "bytes_received": after.bytes_recv,
        "packets_sent": after.packets_sent,
        "packets_received": after.packets_recv,
        "sampling_interval": round(elapsed, 3),
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


def get_interfaces():
    interfaces = []

    for name, stats in psutil.net_if_stats().items():
        interfaces.append({
            "name": name,
            "is_up": stats.isup,
            "speed_mbps": stats.speed,
            "mtu": stats.mtu
        })

    return interfaces
