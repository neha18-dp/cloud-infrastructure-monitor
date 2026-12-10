import socket
import streamlit as st
import pandas as pd
import plotly.express as px

from data_loader import fetch_metrics


# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Cloud Infrastructure Monitor",
    page_icon="☁️",
    layout="wide"
)


# ---------------- DASHBOARD STYLING ----------------

st.title("☁️ Cloud Infrastructure Monitor")

st.markdown(
    "Infrastructure monitoring, resource utilization "
    "and alert management dashboard"
)

st.caption("Data source: AWS DynamoDB | Region: ap-south-1")

st.divider()


# ---------------- FETCH AWS DATA ----------------

try:
    df = fetch_metrics()

except Exception as e:
    st.error(f"Unable to retrieve AWS monitoring data: {e}")
    st.stop()


if df.empty:
    st.warning("No monitoring records found in DynamoDB.")
    st.stop()

# ---------------- SERVER FILTER ----------------

local_server_id = socket.gethostname()

view_mode = st.sidebar.radio(
    "Monitoring View",
    [
        "This machine only",
        "All recorded servers"
    ],
    index=0
)

if view_mode == "This machine only":
    df = df[df["server_id"] == local_server_id].copy()

    if df.empty:
        st.warning(
            f"No monitoring records found for {local_server_id}."
        )
        st.stop()

else:
    st.info(
        "Showing all recorded server IDs. "
        "This includes historical test records, not necessarily "
        "currently active servers."
    )

# Latest record for each logical server
df = df.sort_values("timestamp")

latest_df = (
    df.groupby("server_id", as_index=False)
    .tail(1)
    .copy()
)

# Sort latest records by server ID
latest_df = latest_df.sort_values("server_id")


# ---------------- INFRASTRUCTURE OVERVIEW ----------------

st.subheader("Infrastructure Overview")

col1, col2, col3, col4 = st.columns(4)

total_servers = latest_df["server_id"].nunique()

avg_cpu = latest_df["cpu_usage"].mean()
avg_memory = latest_df["memory_usage"].mean()
avg_disk = latest_df["disk_usage"].mean()

active_alerts = (
    (latest_df["cpu_usage"] > 80)
    | (latest_df["memory_usage"] > 80)
    | (latest_df["disk_usage"] > 85)
).sum()

col1.metric("Monitored Servers", total_servers)
col2.metric("Average CPU Usage", f"{avg_cpu:.1f}%")
col3.metric("Average Memory Usage", f"{avg_memory:.1f}%")
col4.metric("Servers With Threshold Breaches", int(active_alerts))

st.divider()


# ---------------- SERVER HEALTH ----------------

st.subheader("Server Health")

server_columns = st.columns(max(1, min(3, len(latest_df))))

for index, (_, server) in enumerate(latest_df.iterrows()):

    with server_columns[index % len(server_columns)]:

        st.markdown(f"### {server['server_id']}")

        cpu = float(server["cpu_usage"])
        memory = float(server["memory_usage"])
        disk = float(server["disk_usage"])

        breached = (
            cpu > 80
            or memory > 80
            or disk > 85
        )

        if breached:
            st.error("Threshold Breach Detected")
        else:
            st.success("Within Thresholds")

        st.write(f"CPU Usage: **{cpu:.1f}%**")
        st.progress(min(max(cpu / 100, 0.0), 1.0))

        st.write(f"Memory Usage: **{memory:.1f}%**")
        st.progress(min(max(memory / 100, 0.0), 1.0))

        st.write(f"Disk Usage: **{disk:.1f}%**")
        st.progress(min(max(disk / 100, 0.0), 1.0))

        st.caption(
            f"Service: {server['service_status']} | "
            f"Last updated: {server['timestamp']}"
        )

st.divider()


# ---------------- RESOURCE UTILIZATION ----------------

st.subheader("Resource Utilization History")

metric_choice = st.selectbox(
    "Select Resource",
    ["cpu_usage", "memory_usage", "disk_usage"]
)

metric_labels = {
    "cpu_usage": "CPU Usage (%)",
    "memory_usage": "Memory Usage (%)",
    "disk_usage": "Disk Usage (%)"
}

fig = px.line(
    df,
    x="timestamp",
    y=metric_choice,
    color="server_id",
    markers=True,
    title=metric_labels[metric_choice],
    labels={
        "timestamp": "Timestamp",
        metric_choice: "Utilization (%)",
        "server_id": "Server"
    }
)

fig.update_layout(
    hovermode="x unified",
    height=450
)

st.plotly_chart(fig, use_container_width=True)


# ---------------- RECENT MONITORING RECORDS ----------------

st.divider()

st.subheader("Recent Monitoring Records")

recent_records = df.sort_values(
    "timestamp",
    ascending=False
).head(10)

st.dataframe(
    recent_records,
    use_container_width=True,
    hide_index=True
)


# ---------------- THRESHOLD BREACHES ----------------

st.divider()

st.subheader("Recent Threshold Breaches")

breaches = df[
    (df["cpu_usage"] > 80)
    | (df["memory_usage"] > 80)
    | (df["disk_usage"] > 85)
].sort_values(
    "timestamp",
    ascending=False
).head(10)

if breaches.empty:
    st.success("No threshold breaches found in stored records.")

else:
    st.warning(
        f"{len(breaches)} records with threshold breaches found."
    )

    st.dataframe(
        breaches,
        use_container_width=True,
        hide_index=True
    )


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "Cloud Infrastructure Monitor | "
    "Built using Python, Streamlit, Plotly, Pandas and AWS DynamoDB"
)
