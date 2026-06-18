import os
import sqlite3
import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'local.db')
CHROMA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chroma_db')

# Initialize ChromaDB
chroma_client = chromadb.PersistentClient(path=CHROMA_PATH)
embedding_func = SentenceTransformerEmbeddingFunction(model_name="jhgan/ko-sroberta-multitask")
diary_collection = chroma_client.get_or_create_collection(
    name="diaries",
    embedding_function=embedding_func
)

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def get_diary_path(username):
    # Deprecated
    pass

def load_diary(user_id: str, date_str: str):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT diary, emotion FROM diary_entries WHERE user_id = ? AND date = ?", (user_id, date_str))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return row['diary'] or "", row['emotion'] or ""
    return "", ""

def save_diary(user_id: str, date_str: str, text: str, emotion: str):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT OR REPLACE INTO diary_entries (user_id, date, emotion, diary)
        VALUES (?, ?, ?, ?)
    ''', (user_id, date_str, emotion, text))
    conn.commit()
    conn.close()

    # Dual Write to ChromaDB
    try:
        doc_id = f"{user_id}_{date_str}"
        diary_collection.upsert(
            ids=[doc_id],
            documents=[text],
            metadatas=[{"user_id": user_id, "date": date_str, "emotion": emotion or ""}]
        )
    except Exception as e:
        print(f"Error saving to ChromaDB: {e}")

def load_month_diary(user_id: str, year: int, month: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    prefix = f"{year}-{month:02d}-%"
    cursor.execute("SELECT date, emotion FROM diary_entries WHERE user_id = ? AND date LIKE ?", (user_id, prefix))
    rows = cursor.fetchall()
    conn.close()
    
    results = {}
    for row in rows:
        results[row['date']] = {
            "emotion": row['emotion']
        }
    return results

def count_diary_entries(user_id: str) -> int:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) as count FROM diary_entries WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    return row['count'] if row else 0

def get_recent_diaries(user_id: str, reference_date: str, days: int) -> list:
    conn = get_db_connection()
    cursor = conn.cursor()
    # reference_date 이하의 날짜 중 최근 days개
    cursor.execute("""
        SELECT date, emotion, diary 
        FROM diary_entries 
        WHERE user_id = ? AND date <= ? 
        ORDER BY date DESC 
        LIMIT ?
    """, (user_id, reference_date, days))
    rows = cursor.fetchall()
    conn.close()
    
    # Return as list of dicts like the old JSON structure
    return [{"date": row['date'], "emotion": row['emotion'], "diary": row['diary']} for row in rows]

def save_doctor_record(user_id: str, date_str: str, triggered: bool, score: float, dominant_emotion: str, message: str):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT OR REPLACE INTO doctor_records (user_id, date, triggered, score, dominant_emotion, message)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (user_id, date_str, int(triggered), score, dominant_emotion, message))
    conn.commit()
    conn.close()

def load_recent_doctor_records(user_id: str, n: int = 3) -> list:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT date, triggered, score, dominant_emotion, message
        FROM doctor_records
        WHERE user_id = ? AND triggered = 1
        ORDER BY date DESC
        LIMIT ?
    """, (user_id, n))
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

def load_all_doctor_records(user_id: str) -> list:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT date, triggered, score, dominant_emotion, message
        FROM doctor_records
        WHERE user_id = ? AND triggered = 1 AND message IS NOT NULL AND message != ''
        ORDER BY date DESC
    """, (user_id,))
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]
