import sys
import os
import json

# Add parent directory to path so we can import storage
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from fastapi.responses import StreamingResponse
from backend.storage import save_diary, load_diary, load_month_diary, count_diary_entries, save_doctor_record, load_all_doctor_records
from backend.proactive_doctor import analyze_trigger, stream_generation as doctor_stream_generation
from backend.friendly_counselor import stream_generation as counselor_stream_generation
from backend.memory_explorer import MemoryExplorer

# Load ML Models
import torch
import torch.nn.functional as F
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import re


app = FastAPI(title="Emotion Diary API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

emotion_icon = {
    '기쁨': '😊',
    '놀라움': '😮',
    '두려움': '😨',
    '분노': '😠',
    '불쾌함': '😒',
    '설렘': '🤩',
    '슬픔': '😢',
    '평범함': '😐'
}

print("Loading ML models for FastAPI...")
try:
    load_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'model')
    tokenizer = AutoTokenizer.from_pretrained(load_path)
    model = AutoModelForSequenceClassification.from_pretrained(load_path)
    print("Models loaded successfully.")
except Exception as e:
    print(f"Failed to load models: {e}. Make sure the 'model' directory exists in the project root.")
    tokenizer, model = None, None

def analyze_diary_text(diary_text, tk, md):
    id2label = md.config.id2label
    sentences = re.split(r'(?<=[.?!])\s+', diary_text.strip())
    sentences = [s for s in sentences if len(s) > 2]
    
    if not sentences:
        return '분석불가', None

    emotion_stats = {
        k: {'total_prob': 0.0, 'count': 0, 'last_step': -1}
        for k in id2label.keys()
    }

    for step, sentence in enumerate(sentences):
        inputs = tk(sentence, return_tensors='pt', padding=True, truncation=True, max_length=256)
        with torch.no_grad():
            outputs = md(**inputs)
            probs = F.softmax(outputs.logits, dim=1)
            max_prob, predicted_idx = torch.max(probs, dim=1)
            prob_val = max_prob.item()
            idx_val = predicted_idx.item()

            emotion_stats[idx_val]['total_prob'] += prob_val
            emotion_stats[idx_val]['count'] += 1
            emotion_stats[idx_val]['last_step'] = step

    best_emotion_idx = max(
        emotion_stats,
        key=lambda k: (
            emotion_stats[k]['total_prob'],
            emotion_stats[k]['count'],
            emotion_stats[k]['last_step']
        )
    )

    final_emotion = id2label[best_emotion_idx]
    return final_emotion, emotion_stats

class DiaryEntry(BaseModel):
    text: str
    emotion: Optional[str] = None

class LoginRequest(BaseModel):
    id: str
    password: str

class SignupRequest(BaseModel):
    id: str
    password: str
    name: str

class SubscribeRequest(BaseModel):
    plan: str

@app.post("/api/auth/login")
async def login(req: LoginRequest):
    import sqlite3
    from backend.storage import DB_PATH
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, is_subscription FROM users WHERE id = ? AND password = ?", (req.id, req.password))
    row = cursor.fetchone()
    conn.close()
    if row:
        return {"status": "success", "user": {"id": row["id"], "name": row["name"], "is_subscription": row["is_subscription"]}}
    else:
        return {"status": "error", "message": "Invalid ID or password"}

@app.post("/api/auth/signup")
async def signup(req: SignupRequest):
    import sqlite3
    from backend.storage import DB_PATH
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO users (id, password, name) VALUES (?, ?, ?)", (req.id, req.password, req.name))
        conn.commit()
        return {"status": "success"}
    except sqlite3.IntegrityError:
        return {"status": "error", "message": "User ID already exists"}
    finally:
        conn.close()

@app.post("/api/users/{user_id}/subscribe")
async def subscribe_user(user_id: str, req: SubscribeRequest):
    import sqlite3
    from backend.storage import DB_PATH
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    try:
        plan = req.plan if req.plan in ['free', 'monthly', 'annual'] else 'monthly'
        cursor.execute("UPDATE users SET is_subscription = ? WHERE id = ?", (plan, user_id))
        conn.commit()
        cursor.execute("SELECT id, name, is_subscription FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        if row:
            return {
                "status": "success",
                "user": {
                    "id": row["id"],
                    "name": row["name"],
                    "is_subscription": row["is_subscription"]
                }
            }
        return {"status": "error", "message": "User not found"}
    except Exception as e:
        return {"status": "error", "message": str(e)}
    finally:
        conn.close()

@app.post("/api/diary/{user_id}/date/{date_str}")
async def create_diary(user_id: str, date_str: str, entry: DiaryEntry):
    text = entry.text
    if not text.strip():
        return {"status": "error", "message": "Text is empty"}
    
    if entry.emotion:
        emotion = entry.emotion
    else:
        if tokenizer is None or model is None:
            return {"status": "error", "message": "ML Model not loaded on server."}
            
        emotion, _ = analyze_diary_text(text, tokenizer, model)
        if emotion == '분석불가':
            return {"status": "error", "message": "분석할 수 없는 문장입니다. 조금 더 길게 작성해주세요."}
    
    save_diary(user_id, date_str, text, emotion)
    icon = emotion_icon.get(emotion, "")
    
    return {
        "status": "success",
        "emotion": emotion,
        "emoji": icon,
        "text": text
    }

@app.get("/api/diary/{user_id}/date/{date_str}")
async def get_single_diary(user_id: str, date_str: str):
    text, emotion = load_diary(user_id, date_str)
    icon = emotion_icon.get(emotion, "")
    return {
        "status": "success",
        "text": text,
        "emotion": emotion,
        "emoji": icon
    }

@app.get("/api/diary/{user_id}/count")
async def get_diary_count(user_id: str):
    count = count_diary_entries(user_id)
    return {"status": "success", "count": count}

@app.get("/api/diary/{user_id}/all")
async def get_all_diaries(user_id: str):
    import sqlite3
    from backend.storage import DB_PATH
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("""
        SELECT date, emotion, diary 
        FROM diary_entries 
        WHERE user_id = ? 
        ORDER BY date ASC
    """, (user_id,))
    rows = cursor.fetchall()
    conn.close()
    
    processed = []
    for r in rows:
        processed.append({
            "date": r["date"],
            "emotion": r["emotion"],
            "emoji": emotion_icon.get(r["emotion"], ""),
            "diary": r["diary"]
        })
    return {"status": "success", "diaries": processed}

@app.get("/api/diary/{user_id}/doctor/trigger")
async def doctor_trigger(user_id: str, date: str):
    result = analyze_trigger(user_id, reference_date=date)
    return {"status": "success", **result}

@app.get("/api/diary/{user_id}/doctor/archive")
async def get_doctor_archive(user_id: str):
    records = load_all_doctor_records(user_id)
    
    processed_records = []
    for i, r in enumerate(records):
        msg = r.get("message", "")
        empathy_msg = ""
        advice_msg = ""
        
        gonggam_idx = msg.find("**공감**")
        joeon_idx = msg.find("**조언**")
        
        if gonggam_idx != -1 and joeon_idx != -1 and gonggam_idx < joeon_idx:
            empathy_msg = msg[gonggam_idx + 6 : joeon_idx].strip()
            empathy_msg = empathy_msg.lstrip(":- ]>").strip()
            
            advice_msg = msg[joeon_idx + 6 :].strip()
            advice_msg = advice_msg.lstrip(":- ]>").strip()
        elif gonggam_idx != -1:
            empathy_msg = msg[gonggam_idx + 6 :].strip()
            empathy_msg = empathy_msg.lstrip(":- ]>").strip()
        else:
            empathy_msg = msg
            
        # Clean up "**" markdown characters from strings
        empathy_msg = empathy_msg.replace("**", "").strip()
        advice_msg = advice_msg.replace("**", "").strip()
            
        r["empathy_message"] = empathy_msg
        r["advice_message"] = advice_msg
        r["emoji"] = emotion_icon.get(r.get("dominant_emotion"), "😐")
        r["volume"] = len(records) - i  # Volume number based on reverse chronological order
        
        processed_records.append(r)
        
    return {"status": "success", "records": processed_records}

@app.get("/api/diary/{user_id}/{year}/{month}")
async def get_month_diary(user_id: str, year: int, month: int):
    data = load_month_diary(user_id, year, month)
    results = {}
    for d_str, entry in data.items():
        results[d_str] = {
            "emotion": entry.get("emotion"),
            "emoji": emotion_icon.get(entry.get("emotion"), "")
        }

    return results

_explorer_instances: dict[str, MemoryExplorer] = {}

def _get_explorer(user_id: str) -> MemoryExplorer:
    if user_id not in _explorer_instances:
        _explorer_instances[user_id] = MemoryExplorer(user_id)
    return _explorer_instances[user_id]

class ChatMessage(BaseModel):
    message: str

@app.post("/api/explorer/{user_id}/chat")
async def explorer_chat(user_id: str, req: ChatMessage):
    explorer = _get_explorer(user_id)
    response = explorer.chat(req.message)
    return {"response": response}

@app.post("/api/explorer/{user_id}/reset")
async def explorer_reset(user_id: str):
    _get_explorer(user_id).reset()
    return {"status": "ok"}


class StreamRequest(BaseModel):
    context: dict
    date: str
    dominant_emotion: str
    score: float
    mode: str = 'doctor'

@app.post("/api/diary/{user_id}/doctor/stream")
async def doctor_stream(user_id: str, req: StreamRequest):
    stream_fn = counselor_stream_generation if req.mode == 'counselor' else doctor_stream_generation

    async def generate():
        full_message = ""
        async for chunk in stream_fn(req.context):
            full_message += chunk
            yield chunk

        if req.mode == 'doctor':
            save_doctor_record(
                user_id=user_id,
                date_str=req.date,
                triggered=True,
                score=req.score,
                dominant_emotion=req.dominant_emotion,
                message=full_message
            )

    return StreamingResponse(generate(), media_type="text/event-stream")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
