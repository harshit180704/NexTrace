import json
from datetime import datetime


def get_target_records(history, host="127.0.0.1", port=8765):
    records = []

    for row in history:
        raw = json.loads(row["raw_metrics"])
        tcp = raw.get("tcp", {})

        if tcp.get("host") == host and tcp.get("port") == port:
            records.append(row)

    return records


def calculate_availability(records):
    valid = [
        row for row in records
        if row.get("tcp_status") in (
            "available", "unavailable"
        )
    ]

    if not valid:
        return None

    available = sum(
        row["tcp_status"] == "available"
        for row in valid
    )

    return round(available / len(valid) * 100, 2)


def detect_incidents(records):
    incidents = []
    active = None

    for row in sorted(records, key=lambda r: r["id"]):
        status = row.get("tcp_status")
        timestamp = row["timestamp"]

        if status == "unavailable" and active is None:
            active = {
                "started_at": timestamp,
                "recovered_at": None,
                "duration_seconds": None,
                "status": "OPEN"
            }

        elif status == "available" and active is not None:
            active["recovered_at"] = timestamp

            start = datetime.fromisoformat(
                active["started_at"]
            )
            end = datetime.fromisoformat(timestamp)

            active["duration_seconds"] = round(
                (end - start).total_seconds(), 2
            )

            active["status"] = "RESOLVED"

            incidents.append(active)
            active = None

    if active is not None:
        incidents.append(active)

    return incidents
