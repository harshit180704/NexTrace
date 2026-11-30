import socket
import pytest

from monitoring.icmp import ping_host
from monitoring.tcp import check_tcp
from monitoring.dns import resolve_dns
from monitoring.bandwidth import (
    measure_bandwidth,
    get_interfaces
)


def test_icmp_loopback():
    result = ping_host()

    assert result["status"] == "online"
    assert result["packet_loss"] == 0
    assert result["packets_received"] > 0


def test_tcp_available():
    with socket.socket(
        socket.AF_INET, socket.SOCK_STREAM
    ) as server:
        server.bind(("127.0.0.1", 0))
        server.listen(1)

        port = server.getsockname()[1]

        result = check_tcp("127.0.0.1", port)

        assert result["status"] == "available"
        assert result["connection_time_ms"] >= 0


def test_dns_localhost():
    result = resolve_dns()

    assert result["status"] == "success"
    assert "127.0.0.1" in result["addresses"]


def test_bandwidth_metrics():
    result = measure_bandwidth(interval=0.1)

    assert result["upload_mbps"] >= 0
    assert result["download_mbps"] >= 0
    assert result["sampling_interval"] > 0


def test_invalid_sampling_interval():
    with pytest.raises(ValueError):
        measure_bandwidth(interval=0)


def test_network_interfaces():
    interfaces = get_interfaces()

    assert isinstance(interfaces, list)
    assert len(interfaces) > 0

    for interface in interfaces:
        assert "name" in interface
        assert "is_up" in interface
        assert "speed_mbps" in interface
        assert "mtu" in interface
