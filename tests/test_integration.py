import json

from monitoring.engine import collect_metrics
from storage.database import (
    init_db,
    save_metrics,
    get_history,
    get_record_count
)


def test_collection_engine():
    metrics = collect_metrics()

    required = {
        "icmp",
        "tcp",
        "dns",
        "bandwidth",
        "interfaces",
        "timestamp",
        "collection_time_ms"
    }

    assert required.issubset(metrics)
    assert metrics["collection_time_ms"] > 0
    assert metrics["icmp"]["status"] == "online"
    assert metrics["dns"]["status"] == "success"


def test_database_roundtrip():
    init_db()

    before = get_record_count()

    metrics = collect_metrics()
    record_id = save_metrics(metrics)

    assert record_id is not None
    assert get_record_count() == before + 1

    history = get_history(1)

    assert len(history) == 1

    record = history[0]

    assert record["id"] == record_id

    raw = json.loads(record["raw_metrics"])

    assert raw["icmp"] == metrics["icmp"]
    assert raw["tcp"] == metrics["tcp"]
    assert raw["dns"] == metrics["dns"]
    assert raw["bandwidth"] == metrics["bandwidth"]
