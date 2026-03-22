import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import time

# ---------------- PAGE CONFIG ----------------
st.set_page_config(page_title="API Analyzer", layout="wide")
st.title("🚀 API Traffic & Performance Analyzer")

# ---------------- SIDEBAR ----------------
st.sidebar.header("Controls")

refresh_interval = st.sidebar.slider("Refresh interval (sec)", 1, 10, 2)

time_filter = st.sidebar.selectbox(
    "Time Range",
    ["Last 1 min", "Last 5 min", "Last 15 min", "All"]
)

# ---------------- AUTO REFRESH ----------------
time.sleep(refresh_interval)

# ---------------- DB ----------------
engine = create_engine("sqlite:///./api_metrics.db")

df = pd.read_sql("SELECT * FROM api_metrics", engine)

if df.empty:
    st.warning("No data yet. Run collector.")
    st.stop()

# ---------------- PREPROCESS ----------------
df["timestamp"] = pd.to_datetime(df["timestamp"])
now = datetime.utcnow()

# ---------------- TIME FILTER ----------------
if time_filter == "Last 1 min":
    df = df[df["timestamp"] > now - timedelta(minutes=1)]
elif time_filter == "Last 5 min":
    df = df[df["timestamp"] > now - timedelta(minutes=5)]
elif time_filter == "Last 15 min":
    df = df[df["timestamp"] > now - timedelta(minutes=15)]

# ---------------- API FILTER ----------------
api_list = ["All"] + list(df["api_name"].unique())
selected_api = st.sidebar.selectbox("Select API", api_list)

if selected_api != "All":
    df = df[df["api_name"] == selected_api]

# ---------------- FALLBACK (IMPORTANT FIX) ----------------
if df.empty:
    st.warning("No data after filtering. Showing full dataset.")
    df = pd.read_sql("SELECT * FROM api_metrics", engine)
    df["timestamp"] = pd.to_datetime(df["timestamp"])

# ---------------- METRICS ----------------
avg_latency = df["response_time_ms"].mean()
p95_latency = df["response_time_ms"].quantile(0.95)
error_rate = (df["success"] == False).mean() * 100
total_requests = len(df)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Avg Latency (ms)", f"{avg_latency:.2f}")
col2.metric("P95 Latency (ms)", f"{p95_latency:.2f}")
col3.metric("Error Rate (%)", f"{error_rate:.2f}")
col4.metric("Total Requests", total_requests)

st.divider()

# ---------------- LATENCY OVER TIME ----------------
st.subheader("📈 Latency Over Time")

df_sorted = df.sort_values("timestamp")

fig, ax = plt.subplots()
ax.plot(df_sorted["timestamp"], df_sorted["response_time_ms"], linewidth=2)
ax.set_xlabel("Time")
ax.set_ylabel("Latency (ms)")
ax.set_title("Latency Trend")
plt.xticks(rotation=45)

st.pyplot(fig)

# ---------------- LATENCY DISTRIBUTION ----------------
st.subheader("📊 Latency Distribution")

fig2, ax2 = plt.subplots()
ax2.hist(df["response_time_ms"], bins=30)
ax2.set_xlabel("Latency (ms)")
ax2.set_ylabel("Frequency")

st.pyplot(fig2)

# ---------------- STATUS DISTRIBUTION ----------------
st.subheader("📉 Status Code Distribution")

status_counts = df["status_code"].value_counts()

fig3, ax3 = plt.subplots()
ax3.bar(status_counts.index.astype(str), status_counts.values)
ax3.set_xlabel("Status Code")
ax3.set_ylabel("Count")

st.pyplot(fig3)

# ---------------- SUCCESS VS FAILURE ----------------
st.subheader("✅ Success vs Failure")

success_counts = df["success"].value_counts()

success_val = success_counts.get(True, 0)
failure_val = success_counts.get(False, 0)

if success_val == 0 and failure_val == 0:
    st.warning("No success/failure data available")
else:
    fig4, ax4 = plt.subplots()
    ax4.bar(["Success", "Failure"], [success_val, failure_val])
    ax4.set_ylabel("Count")
    ax4.set_title("Success vs Failure Distribution")

    st.pyplot(fig4)

    # ✅ Optional improvement (counts display)
    st.write({
        "Success Count": int(success_val),
        "Failure Count": int(failure_val)
    })

# ---------------- RAW LOGS ----------------
st.subheader("📋 API Logs")

st.dataframe(
    df.sort_values("timestamp", ascending=False),
    use_container_width=True
)

# ---------------- LATEST SNAPSHOT ----------------
st.subheader("⚡ Latest Request Snapshot")

latest = df.sort_values("timestamp", ascending=False).iloc[0]

st.json({
    "API": latest["api_name"],
    "Latency (ms)": float(latest["response_time_ms"]),
    "Status": int(latest["status_code"]),
    "Success": bool(latest["success"])
})

# ---------------- FOOTER ----------------
st.caption(f"Auto-refresh every {refresh_interval} seconds")