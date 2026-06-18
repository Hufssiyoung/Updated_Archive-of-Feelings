import sqlite3
import os
import datetime
import json

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'local.db')

def setup_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            password TEXT NOT NULL,
            name TEXT NOT NULL,
            is_subscription TEXT NOT NULL DEFAULT 'free'
        )
    ''')

    # Create diary_entries table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS diary_entries (
            user_id TEXT NOT NULL,
            date TEXT NOT NULL,
            emotion TEXT,
            diary TEXT,
            PRIMARY KEY (user_id, date),
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')

    # Create doctor_records table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS doctor_records (
            user_id TEXT NOT NULL,
            date TEXT NOT NULL,
            triggered INTEGER NOT NULL DEFAULT 0,
            score REAL,
            dominant_emotion TEXT,
            message TEXT,
            PRIMARY KEY (user_id, date),
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')

    # Insert default user
    cursor.execute('''
        INSERT OR IGNORE INTO users (id, password, name, is_subscription)
        VALUES (?, ?, ?, ?)
    ''', ('rlaqnwkd123', '1234', '김부장', 'annual'))

    # Insert mock diary data for 김부장
    diary_json_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '김부장', 'diary.json')
    if os.path.exists(diary_json_path):
        with open(diary_json_path, 'r', encoding='utf-8') as f:
            mock_data = json.load(f)
            
        for date_str, entry in mock_data.items():
            cursor.execute('''
                INSERT OR REPLACE INTO diary_entries (user_id, date, emotion, diary)
                VALUES (?, ?, ?, ?)
            ''', ('rlaqnwkd123', entry.get('date', date_str), entry.get('emotion', ''), entry.get('diary', '')))
    else:
        print(f"Warning: {diary_json_path} not found.")

    conn.commit()
    conn.close()
    print(f"Database initialized at {DB_PATH}")
    print("User 'rlaqnwkd123' with password '1234' created.")
    print("Mock diary entries inserted.")

if __name__ == '__main__':
    setup_db()
