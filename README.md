# NexTrace

Real-Time Network Diagnostics and Performance Monitoring System.

NexTrace is a Python-based networking application that
monitors network connectivity, service availability,
name resolution, traffic throughput and network interfaces
through an interactive dashboard.

## Features

- ICMP reachability and latency monitoring
- TCP service availability monitoring
- DNS resolution diagnostics
- Real-time upload and download throughput
- Network interface discovery
- Concurrent metric collection
- SQLite-based historical storage
- Interactive performance charts
- Automatic service downtime alerts
- Incident detection and recovery tracking
- Target-specific sampled availability
- CSV export for metrics and incidents

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.12 |
| Dashboard | Streamlit |
| Visualization | Plotly |
| Data Processing | Pandas |
| Network Statistics | psutil |
| Connectivity | Python Socket and ICMP |
| Database | SQLite |
| Concurrency | concurrent.futures |
| Testing | pytest |

## System Architecture

```mermaid
flowchart TD
    A[Streamlit Dashboard] --> B[Monitoring Engine]
    B --> C[ICMP Monitoring]
    B --> D[TCP Monitoring]
    B --> E[DNS Resolution]
    B --> F[Network Throughput]
    B --> G[Network Interfaces]
    C --> H[Metric Aggregation]
    D --> H
    E --> H
    F --> H
    G --> H
    H --> I[SQLite Database]
    I --> J[Incident Analysis]
    I --> A
    J --> A
```

## Verified Results

- 15 automated unit and integration tests passed in 9.48 seconds.
- Over 90 monitoring samples collected successfully.
- Independent TCP service failure and recovery verified.
- One resolved service incident recorded.
- Estimated service downtime: 39.99 seconds.
- Dashboard remained operational during service failure.
- Historical records preserved across application restarts.

## Installation

Clone the repository:

```bash
git clone https://github.com/harshit180704/NexTrace.git
cd NexTrace
```

Create a virtual environment on Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Running NexTrace

Start the independent demonstration service:

```powershell
New-Item -ItemType Directory -Force demo_service
python -m http.server 8765 --bind 127.0.0.1 --directory demo_service
```

Open another terminal, activate the virtual environment,
and launch the dashboard:

```powershell
python -m streamlit run app.py
```

Dashboard: http://127.0.0.1:8501

## Demonstrating Service Failure and Recovery

1. Start the demonstration HTTP server.
2. Verify that the TCP service is available.
3. Stop the demonstration server.
4. Observe the service unavailable warning.
5. Restart the demonstration server.
6. Verify recovery in the Incidents tab.

## Monitoring Targets

| Protocol | Target |
|---|---|
| ICMP | 127.0.0.1 |
| DNS | localhost |
| TCP | 127.0.0.1:8765 |

## Engineering Concepts

- TCP/IP networking
- ICMP echo requests and replies
- DNS name resolution
- Socket programming
- Network interface statistics
- Concurrent programming
- Fault detection and recovery
- Time-series metric storage
- Service availability analysis
- Automated software testing

## Scope and Design Considerations

- Modular architecture designed for local network and service diagnostics.
- Configurable sampling intervals with session-based monitoring.
- Service availability and incident duration derived from periodic observations.
- Historical incident analysis across up to 10,000 recent monitoring samples.
- Real-time traffic throughput calculated using network interface statistics, rather than maximum link capacity.
- DNS diagnostics focused on local hostname resolution.

## Future Improvements

- Configurable monitoring targets
- Background monitoring service
- Multi-host monitoring
- Email and webhook notifications
- Docker deployment
- Centralized monitoring infrastructure



