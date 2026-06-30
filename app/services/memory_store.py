import sqlite3
import json
from typing import List, Dict, Any
import os

DB_PATH = "assistant_memory.db"

class MemoryStore:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT,
                    role TEXT,
                    content TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (session_id) REFERENCES sessions (session_id)
                )
            ''')
            conn.commit()

    def add_message(self, session_id: str, role: str, content: str):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            # Ensure session exists
            cursor.execute('INSERT OR IGNORE INTO sessions (session_id) VALUES (?)', (session_id,))
            
            cursor.execute(
                'INSERT INTO messages (session_id, role, content) VALUES (?, ?, ?)',
                (session_id, role, content)
            )
            conn.commit()

    def get_history(self, session_id: str, limit: int = 50) -> List[Dict[str, str]]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(
                'SELECT role, content FROM messages WHERE session_id = ? ORDER BY created_at DESC LIMIT ?',
                (session_id, limit)
            )
            rows = cursor.fetchall()
            
            # Return in chronological order
            history = [{"role": row["role"], "content": row["content"]} for row in rows]
            history.reverse()
            return history

    def get_all_sessions(self) -> List[Dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            # Get sessions with their latest message snippet
            cursor.execute('''
                SELECT s.session_id, s.created_at, 
                       (SELECT content FROM messages m WHERE m.session_id = s.session_id ORDER BY created_at DESC LIMIT 1) as last_message
                FROM sessions s
                ORDER BY s.created_at DESC
            ''')
            rows = cursor.fetchall()
            return [{"session_id": row["session_id"], "created_at": row["created_at"], "last_message": row["last_message"]} for row in rows]

memory_store = MemoryStore()
