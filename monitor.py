import ping3
import socket
import psutil
import sqlite3
from datetime import datetime

# ── List of devices to monitor ──────────────────────────────
DEVICES = [
    {"name": "Local Gateway",  "ip": " 192.168.8.203"},
    {"name": "Google DNS",     "ip": "8.8.8.8"},
    {"name": "Cloudflare DNS", "ip": "1.1.1.1"},
    {"name": "My Machine",     "ip": "127.0.0.1"},
]

# ── 1. PING / LATENCY ────────────────────────────────────────
def ping_device(ip):
    """Ping a device and return latency in ms, or None if unreachable."""
    try:
        latency = ping3.ping(ip, timeout=2)
        if latency is None:
            return None
        return round(latency * 1000, 2)  # convert to milliseconds
    except Exception:
        return None

# ── 2. UPTIME STATUS ─────────────────────────────────────────
def check_status(ip):
    """Return 'Online' or 'Offline' based on ping result."""
    result = ping_device(ip)
    return "Online" if result is not None else "Offline"

# ── 3. OPEN PORT SCANNER ─────────────────────────────────────
def scan_ports(ip, ports=[22, 80, 443, 3389, 8080]):
    """Scan common ports on a device. Returns list of open ports."""
    open_ports = []
    for port in ports:
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(0.5)
            result = sock.connect_ex((ip, port))
            if result == 0:
                open_ports.append(port)
            sock.close()
        except Exception:
            pass
    return open_ports

# ── 4. BANDWIDTH USAGE ───────────────────────────────────────
def get_bandwidth():
    """Return total bytes sent and received since boot."""
    stats = psutil.net_io_counters()
    return {
        "bytes_sent": stats.bytes_sent,
        "bytes_recv": stats.bytes_recv,
        "mb_sent":    round(stats.bytes_sent / (1024 * 1024), 2),
        "mb_recv":    round(stats.bytes_recv / (1024 * 1024), 2),
    }

# ── 5. COLLECT ALL DATA ──────────────────────────────────────
def collect_all():
    """Run all checks and return a snapshot of network status."""
    results = []
    for device in DEVICES:
        ip      = device["ip"]
        latency = ping_device(ip)
        status  = "Online" if latency is not None else "Offline"
        ports   = scan_ports(ip)
        results.append({
            "name":      device["name"],
            "ip":        ip,
            "status":    status,
            "latency":   latency,
            "open_ports": ports,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        })
    bandwidth = get_bandwidth()
    return {"devices": results, "bandwidth": bandwidth}


# ── Quick test ───────────────────────────────────────────────
if __name__ == "__main__":
    print("Running network scan...\n")
    data = collect_all()
    for d in data["devices"]:
        print(f"[{d['status']}] {d['name']} ({d['ip']})")
        print(f"  Latency   : {d['latency']} ms")
        print(f"  Open Ports: {d['open_ports']}")
        print(f"  Time      : {d['timestamp']}\n")
    bw = data["bandwidth"]
    print(f"Bandwidth → Sent: {bw['mb_sent']} MB | Received: {bw['mb_recv']} MB")