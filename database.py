import sqlite3
import json
import os
from datetime import datetime, timedelta
import numpy as np

# ─────────────────────────────────────────
# WHAT THIS FILE DOES:
# 1. Creates a local SQLite database
# 2. Saves every sensor reading permanently
# 3. Provides query functions for the
#    predictive AI and dashboard
# 4. Keeps 30 days of data automatically
# ─────────────────────────────────────────

DB_PATH = "disaster_watch.db"

def init_db():
    """
    Create the database and tables if they
    do not already exist.
    Called once when the app starts.
    """
    conn = sqlite3.connect(DB_PATH)
    c    = conn.cursor()

    # Main readings table
    c.execute("""
    CREATE TABLE IF NOT EXISTS readings (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp   TEXT NOT NULL,
        zone_id     INTEGER NOT NULL,
        zone_name   TEXT NOT NULL,
        disaster_type TEXT NOT NULL,
        confidence  REAL NOT NULL,
        is_alert    INTEGER NOT NULL,
        rain        REAL NOT NULL,
        slope       REAL NOT NULL,
        wind        REAL NOT NULL,
        pressure    REAL NOT NULL,
        seismic_avg REAL NOT NULL,
        gsm_delta   REAL NOT NULL,
        severity    TEXT NOT NULL,
        packet      TEXT NOT NULL
    )
    """)

    # Daily summary table
    c.execute("""
    CREATE TABLE IF NOT EXISTS daily_summary (
        id           INTEGER PRIMARY KEY AUTOINCREMENT,
        date         TEXT NOT NULL UNIQUE,
        total_scans  INTEGER DEFAULT 0,
        total_alerts INTEGER DEFAULT 0,
        landslides   INTEGER DEFAULT 0,
        floods       INTEGER DEFAULT 0,
        earthquakes  INTEGER DEFAULT 0,
        cyclones     INTEGER DEFAULT 0,
        avg_rain     REAL DEFAULT 0,
        avg_wind     REAL DEFAULT 0,
        max_confidence REAL DEFAULT 0
    )
    """)

    conn.commit()
    conn.close()
    print(f"Database initialized → {DB_PATH}")

def save_reading(zone_id, zone_name, result,
                 reading, packet):
    """
    Save a single sensor reading to the database.
    Called after every scan.
    """
    conn = sqlite3.connect(DB_PATH)
    c    = conn.cursor()

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    c.execute("""
    INSERT INTO readings (
        timestamp, zone_id, zone_name,
        disaster_type, confidence, is_alert,
        rain, slope, wind, pressure,
        seismic_avg, gsm_delta, severity, packet
    ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, (
        now,
        zone_id,
        zone_name,
        result["type"],
        result["confidence"],
        1 if result["alert"] else 0,
        reading["rain"],
        reading["slope"],
        reading["wind"],
        reading["pressure"],
        float(np.mean(reading["seismic"])),
        reading["gsm_delta"],
        "Critical" if result["confidence"] >= 90
            else "High" if result["confidence"] >= 75
            else "Medium" if result["confidence"] >= 50
            else "Low",
        packet
    ))

    # Update daily summary
    today = datetime.now().strftime("%Y-%m-%d")
    dtype = result["type"]

    c.execute("""
    INSERT INTO daily_summary (date)
    VALUES (?) ON CONFLICT(date) DO NOTHING
    """, (today,))

    c.execute("""
    UPDATE daily_summary SET
        total_scans  = total_scans + 1,
        total_alerts = total_alerts + ?,
        landslides   = landslides + ?,
        floods       = floods + ?,
        earthquakes  = earthquakes + ?,
        cyclones     = cyclones + ?,
        avg_rain     = (avg_rain * total_scans
                        + ?) / (total_scans + 1),
        avg_wind     = (avg_wind * total_scans
                        + ?) / (total_scans + 1),
        max_confidence = MAX(max_confidence, ?)
    WHERE date = ?
    """, (
        1 if result["alert"] else 0,
        1 if dtype == "Landslide Risk" else 0,
        1 if dtype == "Flood Risk"     else 0,
        1 if dtype == "Earthquake"     else 0,
        1 if dtype == "Cyclone"        else 0,
        reading["rain"],
        reading["wind"],
        result["confidence"],
        today
    ))

    conn.commit()
    conn.close()

def get_recent_readings(hours=24, zone_id=None):
    """
    Get readings from the last N hours.
    Used by the predictive AI.
    """
    conn = sqlite3.connect(DB_PATH)
    c    = conn.cursor()

    since = (datetime.now() - timedelta(hours=hours)
             ).strftime("%Y-%m-%d %H:%M:%S")

    if zone_id is not None:
        c.execute("""
        SELECT * FROM readings
        WHERE timestamp > ? AND zone_id = ?
        ORDER BY timestamp DESC
        """, (since, zone_id))
    else:
        c.execute("""
        SELECT * FROM readings
        WHERE timestamp > ?
        ORDER BY timestamp DESC
        """, (since,))

    rows = c.fetchall()
    conn.close()
    return rows

def get_daily_summary(days=30):
    """
    Get daily summaries for the last N days.
    Used by the dashboard history chart.
    """
    conn  = sqlite3.connect(DB_PATH)
    c     = conn.cursor()
    since = (datetime.now() - timedelta(days=days)
             ).strftime("%Y-%m-%d")

    c.execute("""
    SELECT * FROM daily_summary
    WHERE date > ?
    ORDER BY date ASC
    """, (since,))

    rows = c.fetchall()
    conn.close()
    return rows

def get_db_stats():
    """
    Get overall database statistics.
    Shown in the dashboard info panel.
    """
    conn = sqlite3.connect(DB_PATH)
    c    = conn.cursor()

    c.execute("SELECT COUNT(*) FROM readings")
    total = c.fetchone()[0]

    c.execute("""
    SELECT COUNT(*) FROM readings
    WHERE is_alert = 1
    """)
    total_alerts = c.fetchone()[0]

    c.execute("""
    SELECT COUNT(*) FROM readings
    WHERE timestamp > ?
    """, ((datetime.now() - timedelta(days=7)
           ).strftime("%Y-%m-%d %H:%M:%S"),))
    week_scans = c.fetchone()[0]

    c.execute("""
    SELECT COUNT(*) FROM readings
    WHERE is_alert = 1 AND timestamp > ?
    """, ((datetime.now() - timedelta(days=7)
           ).strftime("%Y-%m-%d %H:%M:%S"),))
    week_alerts = c.fetchone()[0]

    c.execute("""
    SELECT disaster_type, COUNT(*) as cnt
    FROM readings WHERE is_alert = 1
    GROUP BY disaster_type
    ORDER BY cnt DESC LIMIT 1
    """)
    top = c.fetchone()
    top_disaster = top[0] if top else "None"

    conn.close()
    return {
        "total_readings" : total,
        "total_alerts"   : total_alerts,
        "week_scans"     : week_scans,
        "week_alerts"    : week_alerts,
        "top_disaster"   : top_disaster,
    }

def purge_old_data(days=30):
    """
    Delete readings older than 30 days.
    Keeps the database small.
    """
    conn  = sqlite3.connect(DB_PATH)
    c     = conn.cursor()
    cutoff = (datetime.now() - timedelta(days=days)
              ).strftime("%Y-%m-%d %H:%M:%S")
    c.execute("""
    DELETE FROM readings WHERE timestamp < ?
    """, (cutoff,))
    deleted = c.rowcount
    conn.commit()
    conn.close()
    return deleted

if __name__ == "__main__":
    init_db()
    stats = get_db_stats()
    print("Database stats:", stats)