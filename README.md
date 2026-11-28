# Cloud Application Traffic Analysis Under Normal and Abnormal Workloads

## Run from VS Code (Windows)
1. Extract this ZIP into a new folder. Keep your previous project as a backup.
2. Open the new folder in VS Code.
3. Select **Terminal → New Terminal**, then run:

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run dashboard.py
```

If PowerShell blocks activation, run:
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
Then activate the environment again.

A browser tab opens. Click **START EXPERIMENT**. The dashboard starts the sample Flask service, runs both workloads and saves the outputs.

## Easiest launch
Double-click `run_dashboard.bat`. It creates the environment, installs packages and launches the dashboard. Internet access is needed for first-time installation.

## Outputs
- `results/request_details.csv`
- `results/summary.csv`
- `results/throughput_comparison.png`
- `results/response_time_comparison.png`
- `results/total_requests_comparison.png`
- `results/experiment_report.txt`
- `results/*.pcapng` only if optional TShark capture succeeds.

## Packet capture
For localhost capture, install Wireshark with Npcap. TShark must be available. Windows packet capture may require running VS Code/dashboard with suitable permissions. If capture is unavailable, the HTTP experiment and its metrics still complete.

## Scope and limitations
This demo runs on localhost, not a production cloud deployment. The higher-user run is a controlled concurrency comparison, not a real attack simulation. Report actual measurements; higher load does not necessarily increase latency.
