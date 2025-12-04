import sqlite3
from datetime import datetime
from typing import List, Dict, Optional

class Database:
    def __init__(self, db_path: str = "complaints.db"):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS complaints (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    description TEXT NOT NULL,
                    image_path TEXT,
                    category TEXT NOT NULL,
                    priority TEXT NOT NULL,
                    confidence REAL,
                    explanation TEXT,
                    train_number TEXT,
                    coach_number TEXT,
                    status TEXT DEFAULT 'Pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
    
    def add_complaint(self, complaint: Dict) -> int:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("""
                INSERT INTO complaints (description, image_path, category, priority, 
                                     confidence, explanation, train_number, coach_number)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                complaint['description'], complaint.get('image_path'),
                complaint['category'], complaint['priority'], complaint['confidence'],
                complaint['explanation'], complaint.get('train_number'), 
                complaint.get('coach_number')
            ))
            return cursor.lastrowid
    
    def get_complaints(self, limit: Optional[int] = None) -> List[Dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            query = "SELECT * FROM complaints ORDER BY created_at DESC"
            if limit:
                query += f" LIMIT {limit}"
            return [dict(row) for row in conn.execute(query)]
    
    def update_status(self, complaint_id: int, status: str) -> bool:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "UPDATE complaints SET status = ? WHERE id = ?", 
                (status, complaint_id)
            )
            return cursor.rowcount > 0
    
    def get_complaint_by_id(self, complaint_id: int) -> Optional[Dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute("SELECT * FROM complaints WHERE id = ?", (complaint_id,)).fetchone()
            return dict(row) if row else None