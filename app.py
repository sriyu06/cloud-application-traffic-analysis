from flask import Flask, jsonify
from datetime import datetime
app = Flask(__name__)

@app.get("/")
def home():
    return "<h1>Cloud Traffic Analysis Demo</h1><p>Use the dashboard to run workloads.</p><p><a href='/health'>Health</a> | <a href='/api/data'>API</a></p>"

@app.get("/health")
def health():
    return jsonify(status="healthy", timestamp=datetime.utcnow().isoformat())

@app.get("/api/data")
def api_data():
    return jsonify(service="demo-cloud-service", result="sample data", timestamp=datetime.utcnow().isoformat())

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, threaded=True, use_reloader=False)
