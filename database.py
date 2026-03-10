import sqlite3
import os
from datetime import datetime, timedelta
from typing import Optional

DB_PATH = os.environ.get("DB_PATH", "data/vera.db")

def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id TEXT NOT NULL,
            product_name TEXT NOT NULL,
            rating INTEGER,
            title TEXT,
            body TEXT,
            sentiment TEXT,
            themes TEXT,
            review_date TEXT,
            scraped_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS scrape_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id TEXT,
            platform TEXT,
            reviews_scraped INTEGER,
            run_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def db_is_empty():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM reviews")
    count = c.fetchone()[0]
    conn.close()
    return count == 0

def query_reviews(product_id: Optional[str] = None, sentiment: Optional[str] = None,
                  theme: Optional[str] = None, limit: int = 20) -> list:
    conn = get_connection()
    c = conn.cursor()
    query = "SELECT * FROM reviews WHERE 1=1"
    params = []
    if product_id:
        query += " AND product_id = ?"
        params.append(product_id)
    if sentiment:
        query += " AND sentiment = ?"
        params.append(sentiment)
    if theme:
        query += " AND themes LIKE ?"
        params.append(f"%{theme}%")
    query += f" ORDER BY scraped_at DESC LIMIT {limit}"
    c.execute(query, params)
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows

def get_statistics(product_id: Optional[str] = None) -> dict:
    conn = get_connection()
    c = conn.cursor()
    base = "WHERE 1=1"
    params = []
    if product_id:
        base += " AND product_id = ?"
        params.append(product_id)

    c.execute(f"SELECT COUNT(*) FROM reviews {base}", params)
    total = c.fetchone()[0]

    c.execute(f"SELECT AVG(rating) FROM reviews {base}", params)
    avg_rating = round(c.fetchone()[0] or 0, 2)

    c.execute(f"SELECT sentiment, COUNT(*) as cnt FROM reviews {base} GROUP BY sentiment", params)
    sentiments = {r[0]: r[1] for r in c.fetchall()}

    theme_list = [
        "Sound Quality","ANC","Battery Life","Comfort","Build Quality",
        "Microphone","Connectivity","Value for Money","Packaging","App"
    ]
    theme_counts = {}
    for theme in theme_list:
        c.execute(f"SELECT COUNT(*) FROM reviews {base} AND themes LIKE ?", params + [f"%{theme}%"])
        cnt = c.fetchone()[0]
        if cnt > 0:
            theme_counts[theme] = cnt

    conn.close()
    return {
        "total_reviews": total,
        "avg_rating": avg_rating,
        "sentiment_breakdown": sentiments,
        "theme_mention_counts": theme_counts
    }

def compare_products(product_a_id: str, product_b_id: str, theme: Optional[str] = None) -> dict:
    result = {}
    for pid in [product_a_id, product_b_id]:
        stats = get_statistics(pid)
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT product_name FROM reviews WHERE product_id=? LIMIT 1", (pid,))
        row = c.fetchone()
        conn.close()
        name = row[0] if row else pid
        if theme:
            reviews = query_reviews(product_id=pid, theme=theme, limit=50)
            pos = sum(1 for r in reviews if r["sentiment"] == "positive")
            neg = sum(1 for r in reviews if r["sentiment"] == "negative")
            neu = sum(1 for r in reviews if r["sentiment"] == "neutral")
            stats[f"{theme}_mentions"] = len(reviews)
            stats[f"{theme}_positive"] = pos
            stats[f"{theme}_negative"] = neg
            stats[f"{theme}_neutral"] = neu
        result[name] = stats
    return result

def get_recent_reviews_for_report(product_id: str, days: int = 7) -> list:
    conn = get_connection()
    c = conn.cursor()
    cutoff = (datetime.now() - timedelta(days=days)).isoformat()
    c.execute(
        "SELECT * FROM reviews WHERE product_id=? AND scraped_at >= ? ORDER BY scraped_at DESC",
        (product_id, cutoff)
    )
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows
