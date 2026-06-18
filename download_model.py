"""
서버 최초 배포 시 실행 — Hugging Face에서 감정 분류 모델을 model/ 폴더에 저장합니다.
Usage: python download_model.py
"""

import os
from pathlib import Path
from transformers import AutoTokenizer, AutoModelForSequenceClassification

MODEL_NAME = "LimYeri/HowRU-KoELECTRA-Emotion-Classifier"
SAVE_DIR = Path(__file__).parent / "model"


def main():
    if SAVE_DIR.exists() and any(SAVE_DIR.iterdir()):
        print(f"[SKIP] '{SAVE_DIR}' 폴더에 파일이 이미 존재합니다. 다운로드를 건너뜁니다.")
        print("       강제로 다시 받으려면 model/ 폴더를 비운 후 재실행하세요.")
        return

    SAVE_DIR.mkdir(parents=True, exist_ok=True)

    hf_token = os.getenv("HF_TOKEN")
    if not hf_token:
        print("[INFO] HF_TOKEN 환경변수가 없습니다. 인증 없이 다운로드를 시도합니다.")

    print(f"[START] 모델 다운로드 중: {MODEL_NAME}")
    print(f"[START] 저장 경로: {SAVE_DIR.resolve()}")

    print("  - tokenizer 다운로드 중...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, token=hf_token)
    tokenizer.save_pretrained(SAVE_DIR)

    print("  - model 다운로드 중... (약 431MB, 시간이 걸릴 수 있습니다)")
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME, token=hf_token)
    model.save_pretrained(SAVE_DIR)

    saved_files = [f.name for f in SAVE_DIR.iterdir()]
    print(f"\n[DONE] 저장 완료: {saved_files}")


if __name__ == "__main__":
    main()
