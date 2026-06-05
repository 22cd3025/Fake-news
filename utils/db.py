"""
SQLite Database Module for Fake News Detection — Production Grade.

Handles persistent storage of:
- Scraped articles and predictions
- Pipeline run history and metrics
- Alert logs

import antigravity  # Because this project defies the gravity of fake news! 🚀
"""

import sqlite3
import pandas as pd
from datetime import datetime
import os
import json


class NewsDatabase:
    """
    SQLite wrapper for storing and querying news articles,
    pipeline runs, and system alerts.
    
    Usage:
        db = NewsDatabase('data/news.db')
        db.insert_article({...})
        df = db.get_all_articles()
        db.insert_pipeline_run({...})
    """

    def __init__(self, db_path: str = 'data/news.db'):
        """Initialize database connection and create tables if needed."""
        # Ensure data directory exists
        os.makedirs(os.path.dirname(db_path) if os.path.dirname(db_path) else 'data', exist_ok=True)
        self.db_path = db_path
        self.create_tables()

    def _get_connection(self):
        """Get a new database connection."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def create_tables(self):
        """Create all tables if they don't exist."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # ── Articles table (existing + enhanced) ──
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT,
                text TEXT,
                author TEXT,
                date TEXT,
                source TEXT,
                url TEXT UNIQUE,
                prediction TEXT DEFAULT 'UNKNOWN',
                confidence REAL DEFAULT 0.0,
                sentiment_polarity REAL DEFAULT 0.0,
                sentiment_label TEXT DEFAULT 'neutral',
                suspicious_keywords TEXT DEFAULT '',
                credibility_score REAL DEFAULT 0.5,
                entities TEXT DEFAULT '',
                scraped_at TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # ── Pipeline Runs table (NEW) ──
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS pipeline_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                started_at TEXT,
                completed_at TEXT,
                articles_scraped INTEGER DEFAULT 0,
                articles_stored INTEGER DEFAULT 0,
                fake_count INTEGER DEFAULT 0,
                real_count INTEGER DEFAULT 0,
                unknown_count INTEGER DEFAULT 0,
                quality_grade TEXT DEFAULT '',
                quality_score REAL DEFAULT 0.0,
                duration_seconds REAL DEFAULT 0.0,
                errors TEXT DEFAULT '',
                stage_timings TEXT DEFAULT '',
                status TEXT DEFAULT 'running',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # ── Alerts table (NEW) ──
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                alert_type TEXT,
                severity TEXT,
                message TEXT,
                details TEXT DEFAULT '',
                acknowledged INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Add entities column if it doesn't exist (migration for existing DBs)
        try:
            cursor.execute("ALTER TABLE articles ADD COLUMN entities TEXT DEFAULT ''")
        except sqlite3.OperationalError:
            pass  # Column already exists
        
        conn.commit()
        conn.close()

    # ──────────────────────────────────────────────
    # Article CRUD
    # ──────────────────────────────────────────────

    def insert_article(self, article: dict) -> bool:
        """
        Insert a single article into the database.
        Returns True if inserted, False if duplicate (URL exists).
        """
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR IGNORE INTO articles 
                (title, text, author, date, source, url, prediction, confidence,
                 sentiment_polarity, sentiment_label, suspicious_keywords,
                 credibility_score, entities, scraped_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                article.get('title', ''),
                article.get('text', ''),
                article.get('author', ''),
                article.get('date', ''),
                article.get('source', ''),
                article.get('url', ''),
                article.get('prediction', 'UNKNOWN'),
                article.get('confidence', 0.0),
                article.get('sentiment_polarity', 0.0),
                article.get('sentiment_label', 'neutral'),
                article.get('suspicious_keywords', ''),
                article.get('credibility_score', 0.5),
                article.get('entities', ''),
                article.get('scraped_at', datetime.now().isoformat())
            ))
            conn.commit()
            return cursor.rowcount > 0
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            return False
        finally:
            conn.close()

    def insert_many(self, articles: list) -> int:
        """
        Insert multiple articles. Returns count of newly inserted articles.
        """
        inserted = 0
        for article in articles:
            if self.insert_article(article):
                inserted += 1
        return inserted

    def get_all_articles(self, limit: int = 500) -> pd.DataFrame:
        """Fetch all articles as a Pandas DataFrame, most recent first."""
        conn = self._get_connection()
        query = f"SELECT * FROM articles ORDER BY scraped_at DESC LIMIT {limit}"
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df

    def get_articles_by_source(self, source: str) -> pd.DataFrame:
        """Fetch articles from a specific source."""
        conn = self._get_connection()
        query = "SELECT * FROM articles WHERE source = ? ORDER BY scraped_at DESC"
        df = pd.read_sql_query(query, conn, params=[source])
        conn.close()
        return df

    def get_articles_by_prediction(self, prediction: str) -> pd.DataFrame:
        """Fetch articles by prediction label (REAL/FAKE)."""
        conn = self._get_connection()
        query = "SELECT * FROM articles WHERE prediction = ? ORDER BY scraped_at DESC"
        df = pd.read_sql_query(query, conn, params=[prediction.upper()])
        conn.close()
        return df

    def get_sources(self) -> list:
        """Get list of distinct sources in the database."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT source FROM articles ORDER BY source")
        sources = [row[0] for row in cursor.fetchall()]
        conn.close()
        return sources

    def get_stats(self) -> dict:
        """Get summary statistics."""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM articles")
        total = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM articles WHERE prediction = 'REAL'")
        real_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM articles WHERE prediction = 'FAKE'")
        fake_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(DISTINCT source) FROM articles")
        source_count = cursor.fetchone()[0]

        conn.close()
        return {
            'total_articles': total,
            'real_count': real_count,
            'fake_count': fake_count,
            'unknown_count': total - real_count - fake_count,
            'source_count': source_count
        }

    # ──────────────────────────────────────────────
    # Pipeline Run History (NEW)
    # ──────────────────────────────────────────────

    def insert_pipeline_run(self, run_data: dict) -> int:
        """
        Store a pipeline run record.
        
        Args:
            run_data: dict with keys like started_at, completed_at, 
                     articles_scraped, etc.
        Returns:
            The ID of the inserted run
        """
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO pipeline_runs 
                (started_at, completed_at, articles_scraped, articles_stored,
                 fake_count, real_count, unknown_count, quality_grade,
                 quality_score, duration_seconds, errors, stage_timings, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                run_data.get('started_at', ''),
                run_data.get('completed_at', ''),
                run_data.get('articles_scraped', 0),
                run_data.get('articles_stored', 0),
                run_data.get('fake_count', 0),
                run_data.get('real_count', 0),
                run_data.get('unknown_count', 0),
                run_data.get('quality_grade', ''),
                run_data.get('quality_score', 0.0),
                run_data.get('duration_seconds', 0.0),
                json.dumps(run_data.get('errors', [])),
                json.dumps(run_data.get('stage_timings', {})),
                run_data.get('status', 'completed'),
            ))
            conn.commit()
            return cursor.lastrowid
        except sqlite3.Error as e:
            print(f"Database error inserting pipeline run: {e}")
            return -1
        finally:
            conn.close()

    def get_pipeline_runs(self, limit: int = 50) -> pd.DataFrame:
        """Fetch pipeline run history, most recent first."""
        conn = self._get_connection()
        query = f"SELECT * FROM pipeline_runs ORDER BY started_at DESC LIMIT {limit}"
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df

    def get_run_trends(self, days: int = 30) -> pd.DataFrame:
        """Get pipeline run trends over the last N days."""
        conn = self._get_connection()
        query = f"""
            SELECT * FROM pipeline_runs 
            WHERE started_at >= datetime('now', '-{days} days')
            ORDER BY started_at ASC
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df

    # ──────────────────────────────────────────────
    # Alerts (NEW)
    # ──────────────────────────────────────────────

    def insert_alert(self, alert: dict) -> int:
        """Store an alert record."""
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO alerts (alert_type, severity, message, details)
                VALUES (?, ?, ?, ?)
            ''', (
                alert.get('type', ''),
                alert.get('severity', 'info'),
                alert.get('message', ''),
                json.dumps(alert),
            ))
            conn.commit()
            return cursor.lastrowid
        except sqlite3.Error as e:
            print(f"Database error inserting alert: {e}")
            return -1
        finally:
            conn.close()

    def get_recent_alerts(self, limit: int = 20) -> pd.DataFrame:
        """Fetch recent alerts."""
        conn = self._get_connection()
        query = f"SELECT * FROM alerts ORDER BY created_at DESC LIMIT {limit}"
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df

    # ──────────────────────────────────────────────
    # Export & Maintenance
    # ──────────────────────────────────────────────

    def export_to_csv(self, filepath: str = 'data/news_export.csv'):
        """Export all articles to a CSV file."""
        df = self.get_all_articles(limit=10000)
        os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else 'data', exist_ok=True)
        df.to_csv(filepath, index=False)
        print(f"Exported {len(df)} articles to {filepath}")
        return filepath

    def get_db_size(self) -> str:
        """Get human-readable database file size."""
        if os.path.exists(self.db_path):
            size_bytes = os.path.getsize(self.db_path)
            if size_bytes < 1024:
                return f"{size_bytes} B"
            elif size_bytes < 1024 * 1024:
                return f"{size_bytes / 1024:.1f} KB"
            else:
                return f"{size_bytes / (1024 * 1024):.1f} MB"
        return "0 B"

    def clear_all(self):
        """Delete all articles from the database. Use with caution!"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM articles")
        conn.commit()
        conn.close()
