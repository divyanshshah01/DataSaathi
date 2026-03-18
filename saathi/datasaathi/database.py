"""
DataSaathi — SQLite Database Operations
Stores upload history and summaries for comparison.
"""

import sqlite3
import json
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "datasaathi.db")


def get_connection():
    """Get a SQLite connection with row factory enabled."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create the upload_history table if it doesn't exist."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS upload_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            upload_date TEXT NOT NULL,
            total_revenue REAL,
            total_units INTEGER,
            top_product TEXT,
            worst_product TEXT,
            num_rows INTEGER,
            summary_json TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def save_upload(filename, data_summary):
    """
    Save an upload record to the database.
    
    Args:
        filename: Original filename of the uploaded file
        data_summary: Dict with keys like total_revenue, total_units,
                      top_product, worst_product, num_rows, and full summary_json
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO upload_history 
        (filename, upload_date, total_revenue, total_units, 
         top_product, worst_product, num_rows, summary_json)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        filename,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        data_summary.get("total_revenue", 0),
        data_summary.get("total_units", 0),
        data_summary.get("top_product", "N/A"),
        data_summary.get("worst_product", "N/A"),
        data_summary.get("num_rows", 0),
        json.dumps(data_summary)
    ))
    conn.commit()
    upload_id = cursor.lastrowid
    conn.close()
    return upload_id


def get_history():
    """Retrieve all past uploads ordered by most recent first."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, filename, upload_date, total_revenue, total_units, 
               top_product, worst_product, num_rows
        FROM upload_history
        ORDER BY created_at DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_upload_by_id(upload_id):
    """Get a specific upload by ID, including full summary JSON."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM upload_history WHERE id = ?
    """, (upload_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        result = dict(row)
        if result.get("summary_json"):
            result["summary"] = json.loads(result["summary_json"])
        return result
    return None


def get_recent_uploads(limit=2):
    """Get the most recent N uploads for comparison."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM upload_history
        ORDER BY created_at DESC
        LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    results = []
    for row in rows:
        r = dict(row)
        if r.get("summary_json"):
            r["summary"] = json.loads(r["summary_json"])
        results.append(r)
    return results


# Initialize DB on import
init_db()
