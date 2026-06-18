import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.storage import get_db_connection, diary_collection

def sync_all_diaries():
    print("Starting migration of SQLite data to ChromaDB...")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT user_id, date, emotion, diary FROM diary_entries WHERE diary IS NOT NULL AND diary != ''")
    rows = cursor.fetchall()
    conn.close()
    
    if not rows:
        print("No valid diary entries found in SQLite to migrate.")
        return

    ids = []
    documents = []
    metadatas = []

    for row in rows:
        user_id = row['user_id']
        date_str = row['date']
        emotion = row['emotion'] or ""
        diary = row['diary']

        doc_id = f"{user_id}_{date_str}"
        
        ids.append(doc_id)
        documents.append(diary)
        metadatas.append({
            "user_id": user_id,
            "date": date_str,
            "emotion": emotion
        })

    # Upsert all to ChromaDB
    try:
        print(f"Upserting {len(ids)} documents into ChromaDB (this might take a while due to embedding model)...")
        diary_collection.upsert(
            ids=ids,
            documents=documents,
            metadatas=metadatas
        )
        print("Migration complete!")
    except Exception as e:
        print(f"Error during migration: {e}")

if __name__ == '__main__':
    sync_all_diaries()
