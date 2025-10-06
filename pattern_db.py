"""
Pattern Database Layer
Handles storage and retrieval of correction patterns
"""

import sqlite3
from datetime import datetime
from typing import List, Dict, Optional
import json

class PatternDatabase:
    def __init__(self, db_path: str = "patterns.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """Initialize database schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS patterns (
                pattern_id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                vulnerability_type TEXT NOT NULL,
                description TEXT NOT NULL,
                fix_code TEXT NOT NULL,
                context TEXT,
                confidence REAL DEFAULT 0.5,
                usage_count INTEGER DEFAULT 0,
                success_count INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_used_at TIMESTAMP
            )
        ''')

        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_category
            ON patterns(category)
        ''')

        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_vulnerability
            ON patterns(vulnerability_type)
        ''')

        conn.commit()
        conn.close()

    def store_pattern(
        self,
        category: str,
        vulnerability_type: str,
        description: str,
        fix_code: str,
        context: Optional[Dict] = None
    ) -> int:
        """Store a new correction pattern"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        context_json = json.dumps(context) if context else None

        cursor.execute('''
            INSERT INTO patterns
            (category, vulnerability_type, description, fix_code, context)
            VALUES (?, ?, ?, ?, ?)
        ''', (category, vulnerability_type, description, fix_code, context_json))

        pattern_id = cursor.lastrowid
        conn.commit()
        conn.close()

        return pattern_id

    def get_patterns(
        self,
        category: Optional[str] = None,
        min_confidence: float = 0.5
    ) -> List[Dict]:
        """Retrieve patterns matching criteria"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        query = '''
            SELECT pattern_id, category, vulnerability_type,
                   description, fix_code, confidence, usage_count
            FROM patterns
            WHERE confidence >= ?
        '''
        params = [min_confidence]

        if category:
            query += ' AND category = ?'
            params.append(category)

        query += ' ORDER BY confidence DESC, usage_count DESC'

        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()

        patterns = []
        for row in rows:
            patterns.append({
                'pattern_id': row[0],
                'category': row[1],
                'vulnerability_type': row[2],
                'description': row[3],
                'fix_code': row[4],
                'confidence': row[5],
                'usage_count': row[6]
            })

        return patterns

    def record_pattern_usage(self, pattern_id: int, success: bool = True):
        """Record pattern usage and update confidence"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Get current stats
        cursor.execute('''
            SELECT confidence, usage_count, success_count
            FROM patterns WHERE pattern_id = ?
        ''', (pattern_id,))

        row = cursor.fetchone()
        if not row:
            conn.close()
            return

        confidence, usage_count, success_count = row

        # Update counts
        new_usage_count = usage_count + 1
        new_success_count = success_count + (1 if success else 0)

        # Bayesian confidence update
        new_confidence = new_success_count / new_usage_count

        cursor.execute('''
            UPDATE patterns
            SET confidence = ?,
                usage_count = ?,
                success_count = ?,
                last_used_at = CURRENT_TIMESTAMP
            WHERE pattern_id = ?
        ''', (new_confidence, new_usage_count, new_success_count, pattern_id))

        conn.commit()
        conn.close()

    def get_stats(self) -> Dict:
        """Get database statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('SELECT COUNT(*) FROM patterns')
        total_patterns = cursor.fetchone()[0]

        cursor.execute('SELECT AVG(confidence) FROM patterns')
        avg_confidence = cursor.fetchone()[0] or 0

        cursor.execute('SELECT SUM(usage_count) FROM patterns')
        total_usage = cursor.fetchone()[0] or 0

        conn.close()

        return {
            'total_patterns': total_patterns,
            'average_confidence': round(avg_confidence, 3),
            'total_usage': total_usage
        }
