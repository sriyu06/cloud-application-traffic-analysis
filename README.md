# Cloud Application Traffic Analysis Under Normal and Abnormal Workloads

A Python-based academic project that analyses application performance and network traffic under different workload conditions using Flask, Streamlit, TShark and Wireshark.

> **Project scope:** This project is a localhost-based prototype developed for academic purposes. It demonstrates workload generation, performance measurement and packet-level network analysis. It is not currently deployed on a public cloud platform.

## Project Overview

Cloud applications may experience changes in performance when the number of incoming requests increases. This project investigates application behaviour under two workload scenarios:

- **Normal Workload:** 5 concurrent virtual users
- **Higher Workload:** 25 concurrent virtual users

A Flask application serves HTTP requests, while a Streamlit dashboard manages experiments and displays results. Python's concurrent execution capabilities generate traffic, and TShark captures network packets for further inspection using Wireshark.

## Objectives

- Generate HTTP traffic under different concurrency levels.
- Measure response time, throughput and request failures.
- Capture application traffic using TShark.
- Analyse TCP conversations and HTTP packets using Wireshark.
- Compare application and network behaviour under different workloads.

## System Architecture

```text
                 Streamlit Dashboard
                    (dashboard.py)
                           |
                  Experiment Control
                           |
                           v
                   Flask Application
                       (app.py)
                    localhost:5000
                           |
             +-------------+-------------+
             |                           |
             v                           v
       HTTP Workload                TShark Capture
     Python Requests                 Loopback Traffic
     5 / 25 Virtual Users                 |
             |                            v
             v                        PCAPNG Files
      Performance Metrics                  |
             |                            v
             v                         Wireshark
       CSV / Graphs                 Network Analysis
             |
             v
       Results Dashboard
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Flask | Local web application |
| Streamlit | Interactive dashboard |
| Requests | HTTP workload generation |
| ThreadPoolExecutor | Concurrent request execution |
| Pandas | Data processing |
| Matplotlib | Graph generation |
| TShark | Network packet capture |
| Npcap | Packet capture support on Windows |
| Wireshark | Network traffic analysis |

## Repository Structure

```text
cloud-application-traffic-analysis/
│
├── app.py
├── dashboard.py
├── requirements.txt
├── README.md
├── .gitignore
│
└── results/
    ├── summary.csv
    ├── request_details.csv
    ├── experiment_report.txt
    │
    └── graphs/
        ├── response_time_comparison.png
        ├── throughput_comparison.png
        └── total_requests_comparison.png
```

## Installation and Setup

### Prerequisites

- Python installed
- Git
- TShark and Npcap for packet capture on Windows
- Wireshark for packet inspection

### 1. Clone the repository

```bash
git clone https://github.com/sriyu06/cloud-application-traffic-analysis.git
```

```bash
cd cloud-application-traffic-analysis
```

### 2. Create a virtual environment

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

### 4. Run the application

```bash
streamlit run dashboard.py
```

Open the dashboard in your browser:

```text
http://localhost:8501
```

The dashboard checks the Flask application and starts it when required.

Flask runs locally at:

```text
http://127.0.0.1:5000
```

## Application Endpoints

| Endpoint | Description |
|---|---|
| `/` | Flask application homepage |
| `/health` | Application health-check endpoint |
| `/api/data` | Returns sample JSON data |

## Experimental Methodology

The project evaluates two workload scenarios:

1. Start the Streamlit dashboard.
2. Check the availability of the Flask application.
3. Generate HTTP requests using 5 concurrent virtual users.
4. Record request status and response-time measurements.
5. Repeat the experiment using 25 concurrent virtual users.
6. Capture network traffic using TShark on the loopback interface.
7. Save packet captures in PCAPNG format.
8. Inspect TCP and HTTP traffic using Wireshark.
9. Compare performance metrics and network-level observations.

Each workload experiment was conducted for 15 seconds. The two scenarios were executed sequentially.

## Performance Analysis and Results

The following results were recorded during the experiments:

| Metric | Normal Workload | Higher Workload |
|---|---:|---:|
| Virtual Users | 5 | 25 |
| Duration | 15 sec | 15 sec |
| Total Requests | 4,172 | 4,245 |
| Failed Requests | 0 | 0 |
| Failure Rate | 0% | 0% |
| Throughput | 278.13 req/s | 283.00 req/s |
| Average Response Time | 17.95 ms | 88.31 ms |
| Median Response Time | 16.98 ms | 87.48 ms |
| 95th Percentile | 28.60 ms | 108.11 ms |
| Maximum Response Time | 42.42 ms | 133.55 ms |

### Key Observations

- Both workload scenarios completed without recorded request failures.
- Average response time increased from 17.95 ms to 88.31 ms under higher concurrency.
- Throughput increased slightly from 278.13 to 283.00 requests per second.
- Higher concurrency resulted in noticeably increased response times in this local test environment.

### Performance Graphs

The following graphs are available in the `results/graphs/` directory:

- **Response Time Comparison:** Compares application response times under both workloads.
- **Throughput Comparison:** Compares the number of requests processed per second.
- **Total Requests Comparison:** Compares the total number of requests generated.

## Network Traffic Analysis

TShark was used to capture loopback traffic for inspection in Wireshark.

The recorded packet capture summaries are:

| Metric | Normal Workload | Higher Workload |
|---|---:|---:|
| Captured Packets | 53,720 | 54,440 |
| TCP Conversations | 4,135 | 4,198 |
| Captured Bytes | 4,101,249 | 4,155,928 |
| TCP SYN | 8,260 | 8,344 |
| TCP FIN | 8,268 | 8,395 |
| TCP RST | 0 | 0 |
| HTTP GET Request Lines | 4,131 | 4,173 |

### Wireshark Analysis

The captured traffic was examined using the following Wireshark features:

- **TCP Conversations:** Examined communication between endpoints.
- **HTTP Packet Analysis:** Inspected HTTP request traffic.
- **Protocol Hierarchy:** Examined the protocols represented in the capture.
- **TCP Retransmission Analysis:** Can be examined using the display filter:

```text
tcp.analysis.retransmission
```

> Note: The packet totals above are from the recorded capture summaries. Earlier Protocol Hierarchy screenshots showed smaller totals, so those displayed counts should not be treated as full-capture totals without checking the display filters and capture scope.

## Limitations

- The application is tested locally and is not deployed to an actual cloud environment.
- Results depend on the local machine and network stack.
- Only two workload levels were evaluated.
- Each experiment was conducted for a relatively short duration.
- Packet capture depends on correct TShark and Npcap configuration.

## Future Enhancements

- Deploy the application to a cloud platform.
- Evaluate additional workload levels.
- Introduce more traffic patterns and abnormal workload scenarios.
- Automate TCP retransmission analysis.
- Add real-time monitoring and dashboard visualisations.
- Extend the experiment to a larger cloud-based environment.

## Academic Context

Developed as part of an M.Tech Cybersecurity academic project on cloud application traffic analysis.

## Disclaimer

This project is intended for academic and educational purposes. Traffic-generation experiments should only be conducted against systems that you own or are authorised to test. The current implementation targets a local Flask application.

## Author

**Sriyu06**

M.Tech Cybersecurity

GitHub: https://github.com/sriyu06
