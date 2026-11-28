
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Lock
from datetime import datetime
import subprocess
import sys
import time
import shutil
import re
import statistics
import os

import streamlit as st
import requests
import pandas as pd
import matplotlib.pyplot as plt


# ---------------- CONFIGURATION ----------------

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"
OUT.mkdir(exist_ok=True)

URL = "http://127.0.0.1:5000"

st.set_page_config(
    page_title="Cloud Traffic Analysis",
    page_icon="📊",
    layout="wide"
)

st.title("Cloud Application Traffic Analysis")
st.caption(
    "Automated comparison of normal and higher workloads "
    "on a local demo service."
)


# ---------------- FLASK APPLICATION ----------------

def ready():
    try:
        response = requests.get(URL + "/health", timeout=1)
        return response.status_code == 200
    except requests.RequestException:
        return False


def start_app():

    if ready():
        return True

    flags = (
        subprocess.CREATE_NEW_PROCESS_GROUP
        if os.name == "nt" else 0
    )

    st.session_state.server = subprocess.Popen(
        [sys.executable, str(ROOT / "app.py")],
        cwd=str(ROOT),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=flags
    )

    for _ in range(30):
        if ready():
            return True
        time.sleep(0.5)

    return False


# ---------------- TSHARK DETECTION ----------------

def tshark_info():

    exe = shutil.which("tshark")

    if not exe:
        paths = [
            r"C:\Program Files\Wireshark\tshark.exe",
            r"C:\Program Files (x86)\Wireshark\tshark.exe"
        ]

        for path in paths:
            if Path(path).exists():
                exe = path
                break

    if not exe:
        return None, None

    try:
        result = subprocess.run(
            [exe, "-D"],
            capture_output=True,
            text=True,
            timeout=10
        )

        for line in result.stdout.splitlines():

            if "loopback" in line.lower():

                match = re.match(r"\s*(\d+)\.", line)

                if match:
                    return exe, match.group(1)

    except Exception:
        pass

    return exe, None


# ---------------- WORKLOAD GENERATION ----------------

def load_test(label, users, seconds, progress):

    deadline = time.time() + seconds

    rows = []
    lock = Lock()

    def worker(user_number):

        local_rows = []

        paths = ["/api/data", "/health"]
        index = user_number % 2

        while time.time() < deadline:

            path = paths[index % 2]

            started = time.perf_counter()

            try:
                response = requests.get(
                    URL + path,
                    timeout=5
                )

                elapsed = (
                    time.perf_counter() - started
                ) * 1000

                success = response.status_code == 200
                status_code = response.status_code

            except requests.RequestException:

                elapsed = (
                    time.perf_counter() - started
                ) * 1000

                success = False
                status_code = 0

            local_rows.append({
                "workload": label,
                "user": user_number + 1,
                "endpoint": path,
                "status_code": status_code,
                "response_time_ms": round(elapsed, 3),
                "success": success,
                "timestamp": datetime.now().isoformat(
                    timespec="seconds"
                )
            })

            index += 1

        # Worker threads only update Python data.
        # They never update Streamlit UI.

        with lock:
            rows.extend(local_rows)

    with ThreadPoolExecutor(max_workers=users) as executor:

        futures = [
            executor.submit(worker, n)
            for n in range(users)
        ]

        completed = 0

        # Progress updates happen on the main thread.

        for future in as_completed(futures):

            future.result()
            completed += 1

            progress.progress(
                completed / users,
                text=(
                    f"{label}: completed "
                    f"{completed} of {users} virtual users"
                )
            )

    return rows


# ---------------- RESULT ANALYSIS ----------------

def stats(label, rows, users, seconds):

    values = [
        row["response_time_ms"]
        for row in rows
    ]

    failures = sum(
        not row["success"]
        for row in rows
    )

    total = len(rows)

    return {
        "Workload": label,
        "Virtual users": users,
        "Duration (s)": seconds,
        "Total requests": total,
        "Failures": failures,

        "Failure rate (%)": round(
            failures / total * 100, 2
        ) if total else 0,

        "Throughput (req/s)": round(
            total / seconds, 2
        ),

        "Average response (ms)": round(
            statistics.mean(values), 2
        ) if values else 0,

        "Median response (ms)": round(
            statistics.median(values), 2
        ) if values else 0,

        "95th percentile (ms)": round(
            float(pd.Series(values).quantile(0.95)), 2
        ) if values else 0,

        "Maximum response (ms)": round(
            max(values), 2
        ) if values else 0
    }


# ---------------- SAVE RESULTS ----------------

def save_results(rows, summaries, pcaps):

    dataframe = pd.DataFrame(rows)

    dataframe.to_csv(
        OUT / "request_details.csv",
        index=False
    )

    summary = pd.DataFrame(summaries)

    summary.to_csv(
        OUT / "summary.csv",
        index=False
    )

    charts = [
        (
            "Throughput (req/s)",
            "throughput_comparison.png",
            "Requests per second"
        ),
        (
            "Average response (ms)",
            "response_time_comparison.png",
            "Average response time (ms)"
        ),
        (
            "Total requests",
            "total_requests_comparison.png",
            "Total requests"
        )
    ]

    for metric, filename, ylabel in charts:

        fig, ax = plt.subplots(figsize=(7, 4))

        ax.bar(
            summary["Workload"],
            summary[metric]
        )

        ax.set_title(metric + " comparison")
        ax.set_ylabel(ylabel)
        ax.grid(axis="y", alpha=0.25)

        fig.tight_layout()

        fig.savefig(
            OUT / filename,
            dpi=150
        )

        plt.close(fig)

    report = [
        "CLOUD APPLICATION TRAFFIC ANALYSIS",

        f"Generated: {datetime.now().isoformat(timespec='seconds')}",

        f"Target: {URL}",

        "",

        summary.to_string(index=False),

        "",

        "Interpretation: Report measured results as observed.",

        "Higher workload does not necessarily increase latency.",

        "",

        "Packet captures:"
    ]

    report.extend(
        [f"- {filename}" for filename in pcaps]
    )

    (OUT / "experiment_report.txt").write_text(
        "\n".join(report),
        encoding="utf-8"
    )

    return summary


# ---------------- DASHBOARD SETTINGS ----------------

col1, col2, col3 = st.columns(3)

with col1:
    normal = st.number_input(
        "Normal users",
        1, 20, 5
    )

with col2:
    higher = st.number_input(
        "Higher workload users",
        2, 50, 25
    )

with col3:
    duration = st.number_input(
        "Seconds per test",
        5, 60, 15, step=5
    )


capture = st.checkbox(
    "Enable automatic Wireshark/TShark packet capture",
    value=True
)


# ---------------- APPLICATION STATUS ----------------

if ready():

    st.success(
        "Demo service is running at 127.0.0.1:5000"
    )

else:

    st.info(
        "The demo service will start automatically."
    )


# ---------------- START EXPERIMENT ----------------

if st.button(
    "▶ START EXPERIMENT",
    type="primary",
    use_container_width=True
):

    if higher <= normal:

        st.error(
            "Higher workload users must be greater than normal users."
        )

        st.stop()

    if not start_app():

        st.error(
            "Could not start Flask application. "
            "Check whether port 5000 is already in use."
        )

        st.stop()


    # Detect TShark

    exe, interface = (
        tshark_info()
        if capture else (None, None)
    )

    if capture and not exe:

        st.warning(
            "TShark not found. Running HTTP measurements only."
        )

    elif capture and not interface:

        st.warning(
            "TShark found, but loopback interface not detected. "
            "Running HTTP measurements only."
        )

    elif interface:

        st.success(
            f"TShark ready. Loopback interface {interface} detected."
        )


    all_rows = []
    pcaps = []

    overall = st.progress(0)


    # Run normal and higher workloads separately

    workloads = [
        ("Normal", int(normal)),
        ("Higher workload", int(higher))
    ]

    for index, (label, users) in enumerate(workloads):

        capture_process = None

        filename = (
            label.lower().replace(" ", "_") + ".pcapng"
        )

        capture_path = OUT / filename


        # Start packet capture

        if exe and interface:

            try:

                capture_process = subprocess.Popen(
                    [
                        exe,
                        "-i", interface,
                        "-f", "tcp port 5000",
                        "-w", str(capture_path)
                    ],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )

                time.sleep(1)

                if capture_process.poll() is not None:
                    capture_process = None

            except Exception:

                capture_process = None


        st.markdown(
            f"**{label}: {users} virtual users for {duration} seconds**"
        )

        progress_bar = st.empty()


        # Run workload

        rows = load_test(
            label,
            users,
            int(duration),
            progress_bar
        )

        all_rows.extend(rows)


        # Stop packet capture

        if capture_process:

            time.sleep(1)

            capture_process.terminate()

            try:
                capture_process.wait(timeout=5)
            except Exception:
                capture_process.kill()
                capture_process.wait()

            if (
                capture_path.exists()
                and capture_path.stat().st_size > 0
            ):

                pcaps.append(filename)

                st.success(
                    f"Packet capture saved: {filename}"
                )

            else:

                st.warning(
                    f"Packet capture was not saved for {label}. "
                    "HTTP measurements are still available."
                )

        overall.progress((index + 1) / 2)


    # ---------------- FINAL ANALYSIS ----------------

    summary = save_results(
        all_rows,

        [
            stats(
                "Normal",
                [
                    row for row in all_rows
                    if row["workload"] == "Normal"
                ],
                int(normal),
                int(duration)
            ),

            stats(
                "Higher workload",
                [
                    row for row in all_rows
                    if row["workload"] == "Higher workload"
                ],
                int(higher),
                int(duration)
            )
        ],

        pcaps
    )


    # ---------------- DISPLAY RESULTS ----------------

    st.success(
        "Experiment complete! Results and graphs saved."
    )

    st.subheader("Results")

    st.dataframe(
        summary,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Comparison graphs")

    left, right = st.columns(2)

    with left:

        st.image(
            str(OUT / "throughput_comparison.png"),
            use_container_width=True
        )

        st.image(
            str(OUT / "total_requests_comparison.png"),
            use_container_width=True
        )

    with right:

        st.image(
            str(OUT / "response_time_comparison.png"),
            use_container_width=True
        )


    st.subheader("Saved output files")

    for file in sorted(OUT.iterdir()):

        if file.is_file():
            st.write("• " + file.name)


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "This controlled experiment targets only your own local demo service. "
    "Higher concurrency is a workload comparison, not proof of malicious activity."
)
