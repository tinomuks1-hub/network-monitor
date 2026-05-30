# 🖥️ Network Monitoring Dashboard

A real-time network monitoring tool built with Python and Flask.
Monitors device latency, uptime, open ports, and bandwidth usage
through a live web dashboard.

---

## 📸 Features

- 📡 **Device Status** — Live online/offline detection via ICMP ping
- ⚡ **Latency Tracking** — Real-time and historical latency charts
- 🔓 **Port Scanner** — Detects open ports on monitored devices
- 🌐 **Bandwidth Monitor** — Tracks total bytes sent and received
- 🗄️ **SQLite Logging** — Stores all scan history for trend analysis
- 🔄 **Auto Refresh** — Background scan every 30 seconds

---

## 🧱 Tech Stack

| Layer      | Technology         |
|------------|--------------------|
| Backend    | Python 3, Flask    |
| Monitoring | ping3, psutil, socket |
| Database   | SQLite3            |
| Frontend   | HTML, CSS, Chart.js |

---

## 🚀 Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/tinomuks1-hub/network-monitor.git
cd network-monitor
```

### 2. Create and activate virtual environment
```bash
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate   # Linux/Mac
```

### 3. Install dependencies
```bash
pip install flask ping3 psutil
```

### 4. Run the app
```bash
python app.py
```

### 5. Open in browser http://127.0.0.1:5000

---

## 🔧 Configuration

To change monitored devices, edit the `DEVICES` list in `monitor.py`:

```python
DEVICES = [
    {"name": "My Router",  "ip": "192.168.1.1"},
    {"name": "Google DNS", "ip": "8.8.8.8"},
]
```

---

## 💡 Concepts Demonstrated

- TCP/IP networking & ICMP protocol
- Socket programming & port scanning
- RESTful API design with Flask
- Database design & SQL queries
- Frontend data visualization
- Multithreading in Python

---

## 👤 Author

**Tinotenda Mukarakate**  
Computer Science Student  
GitHub: [@Tinotenda Mukarakate](https://github.com/tinomuks1-hub)

