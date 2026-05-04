"""CropGuard Database Layer — SQLite persistence for all app data."""
import sqlite3
import json
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "cropguard.db")


def _get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = _get_conn()
    c = conn.cursor()

    # Settings table
    c.execute('''CREATE TABLE IF NOT EXISTS settings
                 (key TEXT PRIMARY KEY, value TEXT)''')

    # Farmers table — includes lat/lon, growth_stage, sowing_date, and simulate_pest flag
    c.execute('''CREATE TABLE IF NOT EXISTS farmers
                 (id TEXT PRIMARY KEY,
                  name TEXT,
                  location TEXT,
                  crop TEXT,
                  phone TEXT,
                  acres REAL,
                  latitude REAL DEFAULT 12.9716,
                  longitude REAL DEFAULT 77.5946,
                  growth_stage TEXT DEFAULT 'Vegetative',
                  sowing_date TEXT DEFAULT '',
                  notes TEXT DEFAULT '',
                  simulate_pest INTEGER DEFAULT 0)''')

    # WhatsApp Messages Table — for background-UI sync
    c.execute('''CREATE TABLE IF NOT EXISTS messages
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  farmer_id TEXT,
                  timestamp TEXT,
                  message TEXT,
                  sender TEXT,
                  pdf_path TEXT,
                  FOREIGN KEY(farmer_id) REFERENCES farmers(id))''')

    # Per-farmer analysis history
    c.execute('''CREATE TABLE IF NOT EXISTS analysis_history
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  farmer_id TEXT,
                  timestamp TEXT,
                  data TEXT,
                  FOREIGN KEY(farmer_id) REFERENCES farmers(id))''')

    # Per-farmer alert history
    c.execute('''CREATE TABLE IF NOT EXISTS alert_history
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  farmer_id TEXT,
                  timestamp TEXT,
                  severity TEXT,
                  pest_name TEXT,
                  action_taken TEXT,
                  sensor_snapshot TEXT,
                  FOREIGN KEY(farmer_id) REFERENCES farmers(id))''')

    # Legacy tables for backward compatibility
    c.execute('''CREATE TABLE IF NOT EXISTS history
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT, data TEXT)''')

    # Migrate old farmers table if columns are missing
    try:
        c.execute("SELECT simulate_pest FROM farmers LIMIT 1")
    except sqlite3.OperationalError:
        try:
            c.execute("ALTER TABLE farmers ADD COLUMN simulate_pest INTEGER DEFAULT 0")
        except sqlite3.OperationalError:
            pass

    # Ensure messages table exists (migration for existing DBs)
    c.execute('''CREATE TABLE IF NOT EXISTS messages
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  farmer_id TEXT,
                  timestamp TEXT,
                  message TEXT,
                  sender TEXT,
                  pdf_path TEXT,
                  FOREIGN KEY(farmer_id) REFERENCES farmers(id))''')

    conn.commit()
    conn.close()


# ── Settings ──────────────────────────────────────────────────

def save_setting(key, value):
    conn = _get_conn()
    c = conn.cursor()
    c.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
              (key, json.dumps(value)))
    conn.commit()
    conn.close()


def get_setting(key, default=None):
    conn = _get_conn()
    c = conn.cursor()
    c.execute("SELECT value FROM settings WHERE key=?", (key,))
    row = c.fetchone()
    conn.close()
    if row:
        return json.loads(row[0])
    return default

# Alias for backward compatibility
load_setting = get_setting


# ── Farmers ───────────────────────────────────────────────────

def save_farmer(farmer):
    conn = _get_conn()
    c = conn.cursor()
    c.execute("""INSERT OR REPLACE INTO farmers
                 (id, name, location, crop, phone, acres, latitude, longitude, growth_stage, sowing_date, notes, simulate_pest)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
              (farmer['id'], farmer['name'], farmer['location'], farmer['crop'],
               farmer['phone'], farmer['acres'],
               farmer.get('latitude', 12.9716), farmer.get('longitude', 77.5946),
               farmer.get('growth_stage', 'Vegetative'),
               farmer.get('sowing_date', ''),
               farmer.get('notes', ''),
               1 if farmer.get('simulate_pest') else 0))
    conn.commit()
    conn.close()


def get_farmers():
    conn = _get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM farmers")
    rows = c.fetchall()
    conn.close()
    farmers = []
    for r in rows:
        farmers.append({
            "id": r["id"], "name": r["name"], "location": r["location"],
            "crop": r["crop"], "phone": r["phone"], "acres": r["acres"],
            "latitude": r["latitude"] or 12.9716,
            "longitude": r["longitude"] or 77.5946,
            "growth_stage": r["growth_stage"] or "Vegetative",
            "sowing_date": r["sowing_date"] or "",
            "notes": r["notes"] or "",
            "simulate_pest": bool(r["simulate_pest"]),
        })
    return farmers


# ── WhatsApp Messages ────────────────────────────────────────

def save_message(farmer_id, message, sender="CropGuard", pdf_path=None):
    from datetime import datetime
    conn = _get_conn()
    c = conn.cursor()
    c.execute("INSERT INTO messages (farmer_id, timestamp, message, sender, pdf_path) VALUES (?, ?, ?, ?, ?)",
              (farmer_id, datetime.now().isoformat(), message, sender, pdf_path))
    conn.commit()
    conn.close()


def get_messages(farmer_id, limit=50):
    conn = _get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM messages WHERE farmer_id=? ORDER BY id ASC LIMIT ?", (farmer_id, limit))
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def clear_messages(farmer_id):
    conn = _get_conn()
    c = conn.cursor()
    c.execute("DELETE FROM messages WHERE farmer_id=?", (farmer_id,))
    conn.commit()
    conn.close()


def delete_farmer(farmer_id):
    conn = _get_conn()
    c = conn.cursor()
    c.execute("DELETE FROM farmers WHERE id=?", (farmer_id,))
    c.execute("DELETE FROM analysis_history WHERE farmer_id=?", (farmer_id,))
    c.execute("DELETE FROM alert_history WHERE farmer_id=?", (farmer_id,))
    conn.commit()
    conn.close()


# ── Per-Farmer Analysis History ──────────────────────────────

def save_analysis(farmer_id, timestamp, data):
    conn = _get_conn()
    c = conn.cursor()
    c.execute("INSERT INTO analysis_history (farmer_id, timestamp, data) VALUES (?, ?, ?)",
              (farmer_id, timestamp, json.dumps(data, default=str)))
    conn.commit()
    conn.close()


def get_analyses(farmer_id, limit=20):
    conn = _get_conn()
    c = conn.cursor()
    c.execute("SELECT timestamp, data FROM analysis_history WHERE farmer_id=? ORDER BY id DESC LIMIT ?",
              (farmer_id, limit))
    rows = c.fetchall()
    conn.close()
    results = []
    for r in rows:
        try:
            results.append({"timestamp": r["timestamp"], "data": json.loads(r["data"])})
        except Exception:
            pass
    return results


# ── Per-Farmer Alert History ──────────────────────────────────

def save_alert(farmer_id, timestamp, severity, pest_name, action_taken, sensor_snapshot=None):
    conn = _get_conn()
    c = conn.cursor()
    c.execute("""INSERT INTO alert_history
                 (farmer_id, timestamp, severity, pest_name, action_taken, sensor_snapshot)
                 VALUES (?, ?, ?, ?, ?, ?)""",
              (farmer_id, timestamp, severity, pest_name, action_taken,
               json.dumps(sensor_snapshot or {}, default=str)))
    conn.commit()
    conn.close()


def get_alerts(farmer_id=None, limit=50):
    conn = _get_conn()
    c = conn.cursor()
    if farmer_id:
        c.execute("SELECT * FROM alert_history WHERE farmer_id=? ORDER BY id DESC LIMIT ?",
                  (farmer_id, limit))
    else:
        c.execute("SELECT * FROM alert_history ORDER BY id DESC LIMIT ?", (limit,))
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def clear_alerts(farmer_id=None):
    conn = _get_conn()
    c = conn.cursor()
    if farmer_id:
        c.execute("DELETE FROM alert_history WHERE farmer_id=?", (farmer_id,))
        c.execute("DELETE FROM messages WHERE farmer_id=?", (farmer_id,))
    else:
        c.execute("DELETE FROM alert_history")
        c.execute("DELETE FROM messages")
    conn.commit()
    conn.close()


# ── Legacy ────────────────────────────────────────────────────

def save_history(timestamp, data):
    conn = _get_conn()
    c = conn.cursor()
    c.execute("INSERT INTO history (timestamp, data) VALUES (?, ?)",
              (timestamp, json.dumps(data, default=str)))
    conn.commit()
    conn.close()


def get_history(limit=10):
    conn = _get_conn()
    c = conn.cursor()
    c.execute("SELECT data FROM history ORDER BY id DESC LIMIT ?", (limit,))
    rows = c.fetchall()
    conn.close()
    return [json.loads(r[0]) for r in rows]


# Initialize on import
init_db()
