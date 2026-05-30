import sqlite3
from datetime import datetime

DB_NAME = "network_monitor.db"

# ── Create tables if they don't exist ───────────────────────
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Device ping history
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ping_log (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            name      TEXT,
            ip        TEXT,
            status    TEXT,
            latency   REAL,
            timestamp TEXT
        )
    """)

    # Open ports log
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS port_log (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            ip        TEXT,
            port      INTEGER,
            timestamp TEXT
        )
    """)

    # Bandwidth log
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bandwidth_log (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            mb_sent   REAL,
            mb_recv   REAL,
            timestamp TEXT
        )
    """)

    conn.commit()
    conn.close()
    print("✅ Database initialized.")


# ── Save a full scan snapshot ────────────────────────────────
def save_snapshot(data):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Save each device's ping result
    for device in data["devices"]:
        cursor.execute("""
            INSERT INTO ping_log (name, ip, status, latency, timestamp)
            VALUES (?, ?, ?, ?, ?)
        """, (
            device["name"],
            device["ip"],
            device["status"],
            device["latency"],
            timestamp
        ))

        # Save open ports
        for port in device["open_ports"]:
            cursor.execute("""
                INSERT INTO port_log (ip, port, timestamp)
                VALUES (?, ?, ?)
            """, (device["ip"], port, timestamp))

    # Save bandwidth
    bw = data["bandwidth"]
    cursor.execute("""
        INSERT INTO bandwidth_log (mb_sent, mb_recv, timestamp)
        VALUES (?, ?, ?)
    """, (bw["mb_sent"], bw["mb_recv"], timestamp))

    conn.commit()
    conn.close()


# ── Fetch last N ping records per device ─────────────────────
def get_ping_history(limit=50):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT name, ip, status, latency, timestamp
        FROM ping_log
        ORDER BY id DESC
        LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    return rows


# ── Fetch latest status for each device ──────────────────────
def get_latest_status():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT name, ip, status, latency, timestamp
        FROM ping_log
        WHERE id IN (
            SELECT MAX(id) FROM ping_log GROUP BY ip
        )
    """)
    rows = cursor.fetchall()
    conn.close()
    return rows


# ── Fetch bandwidth history ───────────────────────────────────
def get_bandwidth_history(limit=20):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT mb_sent, mb_recv, timestamp
        FROM bandwidth_log
        ORDER BY id DESC
        LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    return rows


# ── Fetch latest open ports per device ───────────────────────
def get_latest_ports():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT ip, GROUP_CONCAT(port) as ports, timestamp
        FROM port_log
        WHERE id IN (
            SELECT MAX(id) FROM port_log GROUP BY ip, port
        )
        GROUP BY ip
    """)
    rows = cursor.fetchall()
    conn.close()
    return rows


# ── Test the database ─────────────────────────────────────────
if __name__ == "__main__":
    init_db()

    # Run a scan and save it
    from monitor import collect_all
    print("Running scan and saving to database...")
    data = collect_all()
    save_snapshot(data)
    print("✅ Snapshot saved!\n")

    print("📋 Latest Device Status:")
    for row in get_latest_status():
        print(f"  {row[0]} ({row[1]}) → {row[2]} | {row[3]} ms | {row[4]}")

    print("\n📊 Bandwidth History:")
    for row in get_bandwidth_history():
        print(f"  Sent: {row[0]} MB | Recv: {row[1]} MB | {row[2]}")
        