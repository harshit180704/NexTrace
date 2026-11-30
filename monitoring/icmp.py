import subprocess
import re
import ipaddress
from datetime import datetime, timezone


def ping_host(host="127.0.0.1", count=4):
    # Initial testing is restricted to the local machine.
    address = ipaddress.ip_address(host)

    if not address.is_loopback:
        raise ValueError("Use a loopback address for local testing.")

    if not 1 <= count <= 10:
        raise ValueError("Count must be between 1 and 10.")

    result = {
        "host": host,
        "status": "offline",
        "packets_sent": count,
        "packets_received": 0,
        "packet_loss": 100.0,
        "min_latency": None,
        "max_latency": None,
        "avg_latency": None,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "error": None
    }

    try:
        process = subprocess.run(
            ["ping", "-n", str(count), "-w", "1000", host],
            capture_output=True,
            text=True,
            timeout=count * 3 + 5
        )

        output = process.stdout

        packets = re.search(
            r"Sent\s*=\s*(\d+).*?Received\s*=\s*(\d+)",
            output,
            re.IGNORECASE
        )

        if packets:
            sent = int(packets.group(1))
            received = int(packets.group(2))

            result["packets_sent"] = sent
            result["packets_received"] = received
            result["packet_loss"] = round(
                (sent - received) / sent * 100, 2
            )
            result["status"] = (
                "online" if received > 0 else "offline"
            )
        else:
            result["status"] = "unknown"
            result["error"] = "Unable to parse ping output."

        latency = re.search(
            r"Minimum\s*=\s*(\d+)ms.*?"
            r"Maximum\s*=\s*(\d+)ms.*?"
            r"Average\s*=\s*(\d+)ms",
            output,
            re.IGNORECASE
        )

        if latency:
            result["min_latency"] = int(latency.group(1))
            result["max_latency"] = int(latency.group(2))
            result["avg_latency"] = int(latency.group(3))

    except (OSError, subprocess.TimeoutExpired) as exc:
        result["status"] = "unknown"
        result["error"] = str(exc)

    return result
