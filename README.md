# Cloud Application Traffic Analysis Under Normal and Abnormal Workloads

A Python-based academic prototype that generates HTTP traffic against a local Flask application, measures application performance under different concurrency levels, and captures network traffic for inspection with TShark and Wireshark.

> **Project scope:** This is a localhost-based prototype. It demonstrates workload generation, performance measurement, and packet-level analysis; it is not currently deployed to a public cloud platform.

## Overview

This project compares application and network behaviour under two workload scenarios:

- **Normal workload:** 5 concurrent virtual users
- **Higher workload:** 25 concurrent virtual users

A Streamlit dashboard coordinates the experiments, a Flask application provides the HTTP endpoints, and Python workers generate concurrent requests. The dashboard records performance metrics and displays comparison results. TShark can capture loopback traffic for further analysis in Wireshark.

## Objectives

- Generate repeatable HTTP traffic at different concurrency levels.
- Measure request count, failures, throughput, and response-time statistics.
- Capture local application traffic using TShark.
- Inspect TCP and HTTP traffic in Wireshark.
- Compare normal and higher-workload results using tables and graphs.

## Architecture

```text
                  Streamlit Dashboard
                    (dashboard.py)
                           |
              Checks/starts Flask and runs tests
                           |
                           v
                   Flask Application
                       (app.py)
                    127.0.0.1:5000
                           |
             +-------------+-------------+
             |                           |
             v                           v
       HTTP Workload                TShark Capture
    Python Requests                 Loopback traffic
    5 / 25 virtual users                 |
             |                           v
             v                       PCAPNG files
      Request metrics                     |
             |                           v
             v                        Wireshark
       CSV / statistics             TCP and HTTP analysis
             |
             v
        Streamlit charts
```

## Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Backend | Python, Flask | Provides local HTTP endpoints |
| Dashboard | Streamlit | Runs and displays experiments |
| Workload generation | Python Requests, ThreadPoolExecutor | Sends concurrent HTTP requests |
| Packet capture | TShark, Npcap | Captures loopback traffic |
| Packet inspection | Wireshark | Analyses TCP and HTTP traffic |
| Data processing | Pandas | Processes experiment results |
| Visualisation | Matplotlib | Generates comparison graphs |

## Repository Structure

```text
cloud-application-traffic-analysis/
├── app.py
├── dashboard.py
├── requirements.txt
├── README.md
├── results/
│   ├── summary.csv
│   ├── experiment_report.txt
│   └── graphs/
├── screenshots/
└── docs/
    └── project_report.pdf
```

This is a suggested layout. Include only folders and files that are actually present in your repository.

## Prerequisites

- Python installed (use the version compatible with your project dependencies).
- Git, if cloning the repository.
- TShark and Npcap, if using packet capture on Windows.
- Wireshark, for inspecting saved packet captures.

Packet capture requires a working TShark installation and a suitable loopback capture interface. The Flask application and dashboard can be run without opening Wireshark.

## Setup and Installation

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/cloud-application-traffic-analysis.git
cd cloud-application-traffic-analysis
```

Replace `<your-username>` with your GitHub username.

### 2. Create and activate a virtual environment

**Windows PowerShell**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the dashboard

```bash
streamlit run dashboard.py
```

Open the local URL printed in the terminal, usually:

```text
http://localhost:8501
```

The dashboard checks whether the Flask service is available and starts it when required. The Flask application runs at:

```text
http://127.0.0.1:5000
```

## Application Endpoints

| Endpoint | Description |
|---|---|
| `/` | Flask application homepage |
| `/health` | Health-check endpoint |
| `/api/data` | Returns sample JSON data |

## Experiment Methodology

1. Start the Streamlit dashboard.
2. Confirm that the Flask application is available.
3. Run the normal workload with 5 virtual users.
4. Generate requests against the Flask endpoints for the configured test duration.
5. Record request status and response-time measurements.
6. Run the higher-workload scenario with 25 virtual users.
7. Capture loopback traffic using TShark, where configured.
8. Inspect the resulting capture files in Wireshark.
9. Compare application performance and network-level observations.

The two scenarios are executed sequentially. Each recorded workload run lasted 15 seconds.

## Results

The final recorded application-level results are:

| Metric | Normal workload | Higher workload |
|---|---:|---:|
| Virtual users | 5 | 25 |
| Duration | 15 seconds | 15 seconds |
| Total requests | 4,172 | 4,245 |
| Failed requests | 0 | 0 |
| Failure rate | 0% | 0% |
| Throughput | 278.13 req/s | 283.00 req/s |
| Average response time | 17.95 ms | 88.31 ms |
| Median response time | 16.98 ms | 87.48 ms |
| 95th percentile response time | 28.60 ms | 108.11 ms |
| Maximum response time | 42.42 ms | 133.55 ms |

### Key Observations

- Both scenarios completed with zero recorded request failures.
- Average response time increased from **17.95 ms** to **88.31 ms** under the higher-concurrency workload.
- Throughput increased slightly, from **278.13** to **283.00 requests per second**.
- In this local test setup, the higher-concurrency scenario produced noticeably higher response times.

These figures describe the tested localhost prototype and are not a benchmark of a production cloud deployment.

## Packet Capture and Wireshark Analysis

TShark can save loopback traffic in PCAPNG format for inspection in Wireshark.

The recorded capture summaries are:

| Capture metric | Normal workload | Higher workload |
|---|---:|---:|
| Captured packets | 53,720 | 54,440 |
| TCP conversations | 4,135 | 4,198 |
| Captured bytes | 4,101,249 | 4,155,928 |
| TCP SYN packets | 8,260 | 8,344 |
| TCP FIN packets | 8,268 | 8,395 |
| TCP RST packets | 0 | 0 |
| Identified HTTP GET request lines | 4,131 | 4,173 |

Wireshark can be used to examine:

- **TCP Conversations** — communication between endpoints.
- **HTTP packets** — request and response traffic.
- **Protocol Hierarchy** — protocols represented in the displayed capture.
- **TCP retransmissions** — use the display filter `tcp.analysis.retransmission`.

> **Capture note:** The packet totals above are from the recorded capture summaries. Earlier Protocol Hierarchy screenshots showed smaller totals. Check that display filters are cleared and that the same capture scope is being compared before treating those displayed counts as full-capture totals.

## Limitations

- The application is tested on localhost and is not deployed to an actual cloud environment.
- Results depend on the test machine, operating system, Python environment, and local network stack.
- The experiment uses two concurrency levels and a short duration; it is not an exhaustive capacity or stress test.
- Packet capture depends on correct TShark/Npcap installation and loopback-interface configuration.
- Results should not be generalised to production cloud services without further testing.

## Future Enhancements

- Deploy the application to a cloud platform and repeat the experiments.
- Add more workload levels and longer-duration tests.
- Introduce additional traffic patterns and endpoints.
- Automate analysis of retransmissions and other TCP indicators.
- Add time-series monitoring and richer dashboard visualisations.
- Extend the analysis to additional abnormal-traffic scenarios.

## Academic Project

Developed as part of an M.Tech Cybersecurity academic project on cloud application traffic analysis.

Add your team members, institution, course details, and project guide here if required.

## Disclaimer

This repository is intended for academic and educational use. Run traffic-generation experiments only against systems you own or are authorised to test. The included prototype targets a local Flask application.

## Author

**Your Name**  
M.Tech Cybersecurity  
Add your GitHub and LinkedIn profile links here.
