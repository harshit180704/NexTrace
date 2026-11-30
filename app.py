import json
import pandas as pd
import streamlit as st
import plotly.express as px

from monitoring.engine import collect_metrics
from monitoring.incidents import (
    get_target_records,
    calculate_availability,
    detect_incidents
)
from storage.database import (
    init_db,
    save_metrics,
    get_history,
    get_record_count
)

st.set_page_config(
    page_title="NexTrace | Network Diagnostics",
    page_icon="🌐",
    layout="wide"
)

init_db()

st.markdown("""
<style>
.stApp {
    background-color: #0b1120;
}
[data-testid="stMetric"] {
    background-color: #111c30;
    border: 1px solid #26364e;
    padding: 18px;
    border-radius: 12px;
}
[data-testid="stSidebar"] {
    background-color: #101827;
}
</style>
""", unsafe_allow_html=True)

st.title("NexTrace")
st.caption(
    "Real-Time Network Diagnostics & Performance Monitoring"
)

with st.sidebar:
    st.header("Monitoring Controls")

    auto_refresh = st.toggle(
        "Automatic monitoring", value=True
    )

    refresh_interval = st.selectbox(
        "Refresh interval",
        [5, 10, 15, 30, 60],
        index=1,
        format_func=lambda x: f"{x} seconds"
    )

    history_limit = st.selectbox(
        "Historical records",
        [20, 50, 100, 200, 500],
        index=2
    )

    st.divider()

    st.subheader("Monitoring Targets")
    st.code("ICMP: 127.0.0.1")
    st.code("DNS: localhost")
    st.code("TCP: 127.0.0.1:8765")

    st.caption("Local diagnostic mode")

    st.divider()
    st.write("Monitoring engine: Python")
    st.write("Storage: SQLite")
    st.write("Execution: Concurrent")


def format_value(value, unit="", decimals=2):
    if value is None:
        return "N/A"

    return f"{value:.{decimals}f}{unit}"


def render_dashboard():
    manual_refresh = st.button(
        "Collect Metrics Now",
        type="primary"
    )

    if auto_refresh or manual_refresh or not get_record_count():
        metrics = collect_metrics()
        save_metrics(metrics)

    history = get_history(history_limit)

    if not history:
        st.info("Waiting for monitoring data.")
        return

    target_records = get_target_records(
        get_history(10000)
    )

    incidents = detect_incidents(target_records)
    target_availability = calculate_availability(
        target_records
    )

    latest = history[-1]
    raw = json.loads(latest["raw_metrics"])

    icmp = raw.get("icmp", {})
    dns = raw.get("dns", {})
    tcp = raw.get("tcp", {})
    bandwidth = raw.get("bandwidth", {})

    st.caption(
        f"Last collection: {latest['timestamp']}"
    )

    if icmp.get("status") != "online":
        st.error("ICMP reachability check failed.")

    if tcp.get("status") != "available":
        st.warning("Monitored TCP service is unavailable.")

    if dns.get("status") != "success":
        st.error("Name resolution failed.")

    loss = latest.get("packet_loss")

    if loss is not None and loss > 5:
        st.warning(f"Elevated packet loss: {loss}%")

    st.subheader("Network Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Host Status",
        str(latest["host_status"]).upper()
    )

    c2.metric(
        "Average Latency",
        format_value(latest["latency_ms"], " ms")
    )

    c3.metric(
        "Packet Loss",
        format_value(latest["packet_loss"], "%")
    )

    c4.metric(
        "TCP Service",
        str(latest["tcp_status"]).upper()
    )

    c5, c6, c7, c8 = st.columns(4)

    c5.metric(
        "DNS Response",
        format_value(latest["dns_time_ms"], " ms")
    )

    c6.metric(
        "Upload",
        format_value(latest["upload_mbps"], " Mbps", 4)
    )

    c7.metric(
        "Download",
        format_value(latest["download_mbps"], " Mbps", 4)
    )

    c8.metric(
        "Stored Samples",
        get_record_count()
    )

    df = pd.DataFrame(history)

    df["timestamp"] = pd.to_datetime(
        df["timestamp"], utc=True
    ).dt.tz_convert("Asia/Kolkata")

    st.divider()

    overview, diagnostics, interfaces, records, incident_tab = st.tabs([
        "Performance",
        "Diagnostics",
        "Network Interfaces",
        "Historical Records",
        "Incidents"
    ])

    with overview:
        left, right = st.columns(2)

        with left:
            fig = px.line(
                df,
                x="timestamp",
                y="latency_ms",
                title="ICMP Latency (ms)",
                markers=True,
                template="plotly_dark"
            )
            fig.update_yaxes(rangemode="nonnegative")
            st.plotly_chart(fig, width="stretch")

            fig = px.line(
                df,
                x="timestamp",
                y="dns_time_ms",
                title="Name Resolution Time (ms)",
                markers=True,
                template="plotly_dark"
            )
            fig.update_yaxes(rangemode="nonnegative")
            st.plotly_chart(fig, width="stretch")

        with right:
            fig = px.line(
                df,
                x="timestamp",
                y="packet_loss",
                title="Packet Loss (%)",
                markers=True,
                template="plotly_dark"
            )
            fig.update_yaxes(rangemode="nonnegative")
            st.plotly_chart(fig, width="stretch")

            fig = px.line(
                df,
                x="timestamp",
                y=["upload_mbps", "download_mbps"],
                title="Network Throughput (Mbps)",
                template="plotly_dark"
            )
            fig.update_yaxes(rangemode="nonnegative")
            st.plotly_chart(fig, width="stretch")

        st.subheader("Monitoring Engine")

        e1, e2, e3 = st.columns(3)

        e1.metric(
            "Collection Time",
            format_value(
                latest["collection_time_ms"] / 1000,
                " s"
            )
        )

        e2.metric("Concurrent Workers", 5)

        e3.metric(
            "Sampled TCP Availability",
            format_value(target_availability, "%")
        )

        st.caption(
            "Availability calculated for 127.0.0.1:8765 only."
        )

    with diagnostics:
        st.subheader("ICMP Diagnostics")
        st.json(icmp)

        st.subheader("Name Resolution")
        st.json(dns)

        st.subheader("TCP Connectivity")
        st.json(tcp)

        st.subheader("Traffic Counters")
        st.json(bandwidth)

    with interfaces:
        adapters = raw.get("interfaces", [])

        if isinstance(adapters, list) and adapters:
            adapter_df = pd.DataFrame(adapters)

            adapter_df["status"] = adapter_df["is_up"].map({
                True: "Active",
                False: "Inactive"
            })

            st.dataframe(
                adapter_df[
                    ["name", "status", "speed_mbps", "mtu"]
                ],
                width="stretch",
                hide_index=True
            )

            st.metric(
                "Active Interfaces",
                int(adapter_df["is_up"].sum())
            )
        else:
            st.info("Interface data unavailable.")

    with records:
        export_df = df.drop(
            columns=["raw_metrics"], errors="ignore"
        )

        st.dataframe(
            export_df.sort_values(
                "timestamp", ascending=False
            ),
            width="stretch",
            hide_index=True
        )

        st.download_button(
            "Export Metrics as CSV",
            data=export_df.to_csv(index=False),
            file_name="nextrace_metrics.csv",
            mime="text/csv"
        )


    with incident_tab:
        st.subheader("Service Incident History")
        st.caption("Monitored target: 127.0.0.1:8765")

        resolved = [
            item for item in incidents
            if item["status"] == "RESOLVED"
        ]

        active = [
            item for item in incidents
            if item["status"] == "OPEN"
        ]

        total_downtime = sum(
            item["duration_seconds"]
            for item in resolved
        )

        i1, i2, i3, i4 = st.columns(4)

        i1.metric("Total Incidents", len(incidents))
        i2.metric("Resolved", len(resolved))
        i3.metric("Active", len(active))
        i4.metric(
            "Estimated Resolved Downtime",
            format_value(total_downtime, " s")
        )

        if active:
            st.error("An active service incident exists.")
        else:
            st.success("No active recorded incidents.")

        if incidents:
            incident_df = pd.DataFrame(incidents)

            st.dataframe(
                incident_df,
                width="stretch",
                hide_index=True
            )

            st.download_button(
                "Export Incident History",
                data=incident_df.to_csv(index=False),
                file_name="nextrace_incidents.csv",
                mime="text/csv"
            )
        else:
            st.info("No incidents recorded for this target.")

        st.caption(
            "Incident durations are estimates based on "
            "sample timestamps. Monitoring gaps may affect "
            "the results. History is limited to the latest "
            "10,000 stored samples."
        )


if auto_refresh:
    st.fragment(
        run_every=f"{refresh_interval}s"
    )(render_dashboard)()
else:
    render_dashboard()





