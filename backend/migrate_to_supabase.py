import sys
import json
import os

# Set up path to import storage
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from backend.storage import supabase

def migrate(user_id):
    if not supabase:
        print("Supabase client is not initialized. Check your .env file.")
        return
        
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "김부장", "diary.json")
    if not os.path.exists(path):
        print(f"Data file not found at {path}")
        return
        
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    for date_str, entry in data.items():
        text = entry.get("diary", "")
        emotion = entry.get("emotion", "")
        print(f"Migrating {date_str}...")
        try:
            supabase.table("diary_entries").upsert({
                "user_id": user_id,
                "date": date_str,
                "emotion": emotion,
                "diary": text
            }).execute()
        except Exception as e:
            print(f"Error migrating {date_str}: {e}")
            
    print("Migration complete!")

if __name__ == "__main__":
    print("=============================")
    print(" 김부장 다이어리 마이그레이션")
    print("=============================")
    user_id = input("데이터를 이전할 계정의 user_id (UUID)를 입력하세요: ").strip()
    if user_id:
        migrate(user_id)
    else:
        print("user_id가 입력되지 않았습니다.")
