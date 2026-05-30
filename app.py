from flask import Flask, jsonify, render_template
from database import init_db, save_snapshot, get_latest_status, get_ping_history, get_bandwidth_history, get_latest_ports
from monitor import collect_all
import threading
import time

app = Flask(__name__)

# ── Auto-scan every 30 seconds in background ─────────────────
def background_monitor():
    while True:
        try:
            data = collect_all()
            save_snapshot(data)
            print(f"✅ Scan saved at {time.strftime('%H:%M:%S')}")
        except Exception as e:
            print(f"❌ Scan error: {e}")
        time.sleep(30)


# ── Routes ────────────────────────────────────────────────────

@app.route("/")
def index():
    """Serve the main dashboard page."""
    return render_template("index.html")


@app.route("/api/status")
def api_status():
    """Latest status for all devices."""
    rows = get_latest_status()
    devices = []
    for row in rows:
        devices.append({
            "name":      row[0],
            "ip":        row[1],
            "status":    row[2],
            "latency":   row[3],
            "timestamp": row[4],
        })
    return jsonify(devices)


@app.route("/api/history")
def api_history():
    """Last 50 ping records for charting."""
    rows = get_ping_history(limit=50)
    history = []
    for row in rows:
        history.append({
            "name":      row[0],
            "ip":        row[1],
            "status":    row[2],
            "latency":   row[3],
            "timestamp": row[4],
        })
    return jsonify(history)


@app.route("/api/bandwidth")
def api_bandwidth():
    """Bandwidth history."""
    rows = get_bandwidth_history(limit=20)
    bandwidth = []
    for row in rows:
        bandwidth.append({
            "mb_sent":   row[0],
            "mb_recv":   row[1],
            "timestamp": row[2],
        })
    return jsonify(bandwidth)


@app.route("/api/ports")
def api_ports():
    """Latest open ports per device."""
    rows = get_latest_ports()
    ports = []
    for row in rows:
        ports.append({
            "ip":        row[0],
            "ports":     row[1],
            "timestamp": row[2],
        })
    return jsonify(ports)


@app.route("/api/scan")
def api_scan():
    """Trigger a manual scan on demand."""
    try:
        data = collect_all()
        save_snapshot(data)
        return jsonify({"message": "Scan complete", "status": "ok"})
    except Exception as e:
        return jsonify({"message": str(e), "status": "error"})


# ── Start app ─────────────────────────────────────────────────
if __name__ == "__main__":
    init_db()

    # Start background monitoring thread
    thread = threading.Thread(target=background_monitor, daemon=True)
    thread.start()
    print("🚀 Background monitor started (every 30s)")

    # Start Flask server
    app.run(debug=True, use_reloader=False)