import json
import pytest

from monitoring.incidents import (
    get_target_records,
    calculate_availability,
    detect_incidents
)


def sample(index, status, port=8765):
    return {
        "id": index,
        "timestamp": (
            f"2026-11-30T12:00:{index:02d}+00:00"
        ),
        "tcp_status": status,
        "raw_metrics": json.dumps({
            "tcp": {
                "host": "127.0.0.1",
                "port": port,
                "status": status
            }
        })
    }


def test_target_filtering():
    rows = [
        sample(1, "available", 8501),
        sample(2, "available", 8765)
    ]

    assert len(get_target_records(rows)) == 1


def test_full_availability():
    assert calculate_availability([
        sample(1, "available")
    ]) == 100.0


def test_partial_availability():
    rows = [
        sample(1, "available"),
        sample(2, "unavailable")
    ]

    assert calculate_availability(rows) == 50.0


def test_empty_availability():
    assert calculate_availability([]) is None


def test_incident_recovery():
    rows = [
        sample(1, "available"),
        sample(2, "unavailable"),
        sample(3, "unavailable"),
        sample(4, "available")
    ]

    incidents = detect_incidents(rows)

    assert len(incidents) == 1
    assert incidents[0]["status"] == "RESOLVED"
    assert incidents[0]["duration_seconds"] == 2.0


def test_open_incident():
    incidents = detect_incidents([
        sample(1, "unavailable")
    ])

    assert len(incidents) == 1
    assert incidents[0]["status"] == "OPEN"


def test_no_incidents():
    assert detect_incidents([
        sample(1, "available")
    ]) == []
