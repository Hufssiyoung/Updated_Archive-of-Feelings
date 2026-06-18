#!/bin/bash

# 실행될 스크립트의 디렉토리 절대경로를 가져옵니다.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "🚀 Starting Archive of Feelings Server..."

# 1. 파이썬 가상환경 활성화 (최상단 디렉토리 기준)
if [ -f "$SCRIPT_DIR/.venv/bin/activate" ]; then
    source "$SCRIPT_DIR/.venv/bin/activate"
    echo "✅ Virtual environment activated."
else
    echo "❌ Error: Virtual environment (.venv) not found!"
    exit 1
fi

# 2. 백엔드 실행 (백그라운드)
echo "⏳ Starting Backend (FastAPI)..."
cd "$SCRIPT_DIR/backend"
python main.py &
BACKEND_PID=$!

# 3. 프론트엔드 실행 (백그라운드)
echo "⏳ Starting Frontend (Vite)..."
cd "$SCRIPT_DIR/frontend"
npm run dev &
FRONTEND_PID=$!

# 스크립트 종료 시(Ctrl+C) 실행 중인 자식 프로세스들을 안전하게 함께 종료합니다.
cleanup() {
    echo ""
    echo "🛑 Stopping all servers..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    echo "✅ Servers stopped."
    exit 0
}

# 종료 시그널(Ctrl+C 등)을 받으면 cleanup 함수 실행
trap cleanup SIGINT SIGTERM

echo ""
echo "✨ All servers are running in the background!"
echo "👉 Frontend is available at http://localhost:5173"
echo "👉 Backend is available at http://localhost:8000"
echo "⏸️  Press [Ctrl+C] to stop both servers."
echo ""

# 계속 켜져 있도록 대기
wait
