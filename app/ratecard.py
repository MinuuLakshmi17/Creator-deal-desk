"""Rate card and deal history storage in SQLite.

One database file holds the rate card and every saved deal. The default
card values are editable demo placeholders, not claims about any creator.
"""

import json
import os
import sqlite3
from pathlib import Path

FORMATS = ["reel", "story", "post", "video"]

DEFAULT_CARD = {
    "reel": 800,
    "story": 300,
    "post": 500,
    "video": 1200,
    "cpm": 25,
}


def db_path():
    override = os.environ.get("CREATOR_DEAL_DESK_DB")
    if override:
        return Path(override)
    return Path(__file__).resolve().parent.parent / "data" / "deals.db"


def connect(path=None):
    path = Path(path) if path else db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    return conn


def init_db(path=None):
    conn = connect(path)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS rate_card "
        "(format TEXT PRIMARY KEY, rate REAL NOT NULL)")
    conn.execute(
        "CREATE TABLE IF NOT EXISTS deals ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "brand TEXT, original_text TEXT NOT NULL, "
        "extracted_json TEXT NOT NULL, score INTEGER NOT NULL, "
        "summary TEXT NOT NULL, created_at TEXT NOT NULL "
        "DEFAULT (datetime('now')))")
    for fmt, rate in DEFAULT_CARD.items():
        conn.execute(
            "INSERT OR IGNORE INTO rate_card (format, rate) VALUES (?, ?)",
            (fmt, rate))
    conn.commit()
    return conn


def get_ratecard(path=None):
    conn = init_db(path)
    rows = conn.execute("SELECT format, rate FROM rate_card").fetchall()
    conn.close()
    card = {row["format"]: row["rate"] for row in rows}
    for fmt, rate in DEFAULT_CARD.items():
        card.setdefault(fmt, rate)
    return card


def set_ratecard(card, path=None):
    conn = init_db(path)
    for fmt in list(DEFAULT_CARD.keys()):
        if fmt in card:
            conn.execute(
                "INSERT INTO rate_card (format, rate) VALUES (?, ?) "
                "ON CONFLICT(format) DO UPDATE SET rate = excluded.rate",
                (fmt, float(card[fmt])))
    conn.commit()
    conn.close()
    return get_ratecard(path)


def save_deal(brand, original_text, extracted, score, summary, path=None):
    conn = init_db(path)
    cursor = conn.execute(
        "INSERT INTO deals (brand, original_text, extracted_json, score, "
        "summary) VALUES (?, ?, ?, ?, ?)",
        (brand, original_text, json.dumps(extracted), score, summary))
    deal_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return deal_id


def list_deals(path=None):
    conn = init_db(path)
    rows = conn.execute(
        "SELECT id, brand, score, summary, created_at FROM deals "
        "ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_deal(deal_id, path=None):
    conn = init_db(path)
    row = conn.execute(
        "SELECT id, brand, original_text, extracted_json, score, summary, "
        "created_at FROM deals WHERE id = ?", (deal_id,)).fetchone()
    conn.close()
    if row is None:
        return None
    deal = dict(row)
    deal["extracted"] = json.loads(deal.pop("extracted_json"))
    return deal


def delete_deal(deal_id, path=None):
    conn = init_db(path)
    cursor = conn.execute("DELETE FROM deals WHERE id = ?", (deal_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted
