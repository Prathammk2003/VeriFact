"""
Database Service for Analysis History
Uses SQLite for simplicity, can be upgraded to PostgreSQL
"""

import sqlite3
import json
import os
from datetime import datetime
from typing import Dict, List, Optional
from contextlib import contextmanager
import hashlib


class DatabaseService:
    """Service for storing and retrieving analysis history"""
    
    def __init__(self, db_path: str = None):
        """Initialize database connection"""
        if db_path is None:
            # Store in project root
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            db_path = os.path.join(base_dir, "analysis_history.db")
        
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self):
        """Initialize database tables"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Analysis history table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS analysis_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    text_hash TEXT NOT NULL,
                    title TEXT,
                    url TEXT,
                    text_preview TEXT,
                    credibility_score REAL,
                    credibility_label TEXT,
                    bias_direction TEXT,
                    bias_intensity REAL,
                    dominant_emotion TEXT,
                    manipulation_score REAL,
                    sensationalism_score REAL,
                    overall_rating TEXT,
                    full_results TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    source_domain TEXT
                )
            """)
            
            # Source statistics table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS source_stats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    domain TEXT UNIQUE NOT NULL,
                    total_analyses INTEGER DEFAULT 0,
                    avg_credibility REAL DEFAULT 0,
                    avg_bias_intensity REAL DEFAULT 0,
                    bias_left_count INTEGER DEFAULT 0,
                    bias_center_count INTEGER DEFAULT 0,
                    bias_right_count INTEGER DEFAULT 0,
                    last_analyzed TIMESTAMP,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create indexes
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_text_hash 
                ON analysis_history(text_hash)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_source_domain 
                ON analysis_history(source_domain)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_created_at 
                ON analysis_history(created_at)
            """)
            
            conn.commit()
    
    @contextmanager
    def _get_connection(self):
        """Get database connection as context manager"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()
    
    def _hash_text(self, text: str) -> str:
        """Create hash of text for deduplication"""
        return hashlib.sha256(text.encode()).hexdigest()[:32]
    
    def _extract_domain(self, url: str) -> Optional[str]:
        """Extract domain from URL"""
        if not url:
            return None
        try:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            # Remove www. prefix
            if domain.startswith("www."):
                domain = domain[4:]
            return domain or None
        except:
            return None
    
    def save_analysis(self, text: str, results: Dict, url: str = None, title: str = None) -> int:
        """
        Save analysis results to database
        Returns the ID of the saved record
        """
        text_hash = self._hash_text(text)
        domain = self._extract_domain(url)
        
        # Extract scores from results
        credibility = results.get("credibility", {})
        bias = results.get("bias", {})
        emotion = results.get("emotion", {})
        
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO analysis_history (
                    text_hash, title, url, text_preview,
                    credibility_score, credibility_label,
                    bias_direction, bias_intensity,
                    dominant_emotion, manipulation_score,
                    sensationalism_score, overall_rating,
                    full_results, source_domain
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                text_hash,
                title,
                url,
                text[:200],  # Preview
                credibility.get("credibility_score", 0),
                credibility.get("credibility_label", "Unknown"),
                bias.get("bias_direction", "neutral"),
                bias.get("bias_intensity", 0),
                emotion.get("dominant_emotion", "neutral"),
                emotion.get("manipulation_score", 0),
                bias.get("sensationalism", {}).get("score", 0),
                results.get("overall_rating", "Unknown"),
                json.dumps(results),
                domain
            ))
            
            record_id = cursor.lastrowid
            conn.commit()
            
            # Update source statistics if domain exists
            if domain:
                self._update_source_stats(conn, domain, credibility, bias)
            
            return record_id
    
    def _update_source_stats(self, conn, domain: str, credibility: Dict, bias: Dict):
        """Update statistics for a news source"""
        cursor = conn.cursor()
        
        # Check if domain exists
        cursor.execute("SELECT * FROM source_stats WHERE domain = ?", (domain,))
        existing = cursor.fetchone()
        
        cred_score = credibility.get("credibility_score", 50)
        bias_dir = bias.get("bias_direction", "neutral")
        bias_int = bias.get("bias_intensity", 0)
        
        if existing:
            # Update existing record
            new_total = existing["total_analyses"] + 1
            new_avg_cred = ((existing["avg_credibility"] * existing["total_analyses"]) + cred_score) / new_total
            new_avg_bias = ((existing["avg_bias_intensity"] * existing["total_analyses"]) + bias_int) / new_total
            
            left_count = existing["bias_left_count"] + (1 if bias_dir == "left" else 0)
            center_count = existing["bias_center_count"] + (1 if bias_dir == "neutral" else 0)
            right_count = existing["bias_right_count"] + (1 if bias_dir == "right" else 0)
            
            cursor.execute("""
                UPDATE source_stats SET
                    total_analyses = ?,
                    avg_credibility = ?,
                    avg_bias_intensity = ?,
                    bias_left_count = ?,
                    bias_center_count = ?,
                    bias_right_count = ?,
                    last_analyzed = CURRENT_TIMESTAMP
                WHERE domain = ?
            """, (new_total, new_avg_cred, new_avg_bias, left_count, center_count, right_count, domain))
        else:
            # Insert new record
            cursor.execute("""
                INSERT INTO source_stats (
                    domain, total_analyses, avg_credibility,
                    avg_bias_intensity, bias_left_count,
                    bias_center_count, bias_right_count, last_analyzed
                ) VALUES (?, 1, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            """, (
                domain, cred_score, bias_int,
                1 if bias_dir == "left" else 0,
                1 if bias_dir == "neutral" else 0,
                1 if bias_dir == "right" else 0
            ))
        
        conn.commit()
    
    def get_history(self, limit: int = 50, offset: int = 0) -> List[Dict]:
        """Get analysis history"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, title, url, text_preview, 
                       credibility_score, credibility_label,
                       bias_direction, dominant_emotion,
                       created_at, source_domain
                FROM analysis_history
                ORDER BY created_at DESC
                LIMIT ? OFFSET ?
            """, (limit, offset))
            
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
    
    def get_analysis_by_id(self, analysis_id: int) -> Optional[Dict]:
        """Get full analysis by ID"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM analysis_history WHERE id = ?
            """, (analysis_id,))
            
            row = cursor.fetchone()
            if row:
                result = dict(row)
                result["full_results"] = json.loads(result["full_results"])
                return result
            return None
    
    def get_source_stats(self, limit: int = 20) -> List[Dict]:
        """Get source statistics leaderboard"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT domain, total_analyses, avg_credibility,
                       avg_bias_intensity, bias_left_count,
                       bias_center_count, bias_right_count,
                       last_analyzed
                FROM source_stats
                WHERE total_analyses >= 1
                ORDER BY total_analyses DESC
                LIMIT ?
            """, (limit,))
            
            rows = cursor.fetchall()
            results = []
            
            for row in rows:
                data = dict(row)
                # Determine predominant bias
                biases = {
                    "left": data["bias_left_count"],
                    "center": data["bias_center_count"],
                    "right": data["bias_right_count"]
                }
                data["predominant_bias"] = max(biases, key=biases.get)
                results.append(data)
            
            return results
    
    def get_source_detail(self, domain: str) -> Optional[Dict]:
        """Get detailed stats for a specific source"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Get stats
            cursor.execute("""
                SELECT * FROM source_stats WHERE domain = ?
            """, (domain,))
            stats = cursor.fetchone()
            
            if not stats:
                return None
            
            result = dict(stats)
            
            # Get recent analyses for this source
            cursor.execute("""
                SELECT id, title, credibility_score, bias_direction,
                       dominant_emotion, created_at
                FROM analysis_history
                WHERE source_domain = ?
                ORDER BY created_at DESC
                LIMIT 10
            """, (domain,))
            
            result["recent_analyses"] = [dict(row) for row in cursor.fetchall()]
            
            return result
    
    def search_history(self, query: str, limit: int = 20) -> List[Dict]:
        """Search analysis history"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            search_term = f"%{query}%"
            
            cursor.execute("""
                SELECT id, title, url, text_preview,
                       credibility_score, bias_direction,
                       created_at, source_domain
                FROM analysis_history
                WHERE title LIKE ? OR text_preview LIKE ? OR url LIKE ?
                ORDER BY created_at DESC
                LIMIT ?
            """, (search_term, search_term, search_term, limit))
            
            return [dict(row) for row in cursor.fetchall()]
    
    def get_stats_summary(self) -> Dict:
        """Get overall statistics summary"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Total analyses
            cursor.execute("SELECT COUNT(*) as total FROM analysis_history")
            total = cursor.fetchone()["total"]
            
            # Average scores
            cursor.execute("""
                SELECT 
                    AVG(credibility_score) as avg_credibility,
                    AVG(manipulation_score) as avg_manipulation
                FROM analysis_history
            """)
            avgs = cursor.fetchone()
            
            # Bias distribution
            cursor.execute("""
                SELECT bias_direction, COUNT(*) as count
                FROM analysis_history
                GROUP BY bias_direction
            """)
            bias_dist = {row["bias_direction"]: row["count"] for row in cursor.fetchall()}
            
            # Top sources
            cursor.execute("""
                SELECT domain, total_analyses, avg_credibility
                FROM source_stats
                ORDER BY total_analyses DESC
                LIMIT 5
            """)
            top_sources = [dict(row) for row in cursor.fetchall()]
            
            return {
                "total_analyses": total,
                "avg_credibility": avgs["avg_credibility"] or 0,
                "avg_manipulation": avgs["avg_manipulation"] or 0,
                "bias_distribution": bias_dist,
                "top_sources": top_sources
            }


# Singleton instance
_db_service = None

def get_database_service() -> DatabaseService:
    """Get or create database service instance"""
    global _db_service
    if _db_service is None:
        _db_service = DatabaseService()
    return _db_service
