# 감정의 기록보관소 (Archive of Feelings)

AI 기반 감정 일기 서비스입니다. 사용자가 작성한 일기를 한국어 감정 분류 모델로 분석하고, LLM을 활용해 공감·조언·회상 기능을 제공합니다.

---

## ✨ 주요 기능

### 📝 감정 일기 & 자동 감정 분류
일기를 작성하면 KoELECTRA 기반 한국어 감정 분류 모델이 텍스트를 분석합니다.

- 일기를 **문장 단위로 분리**해 각 문장의 감정과 확률(softmax)을 개별 예측합니다.
- 감정별로 누적 확률·등장 횟수·마지막 등장 위치를 집계하고, 이를 종합해 그날의 **대표 감정**을 하나 선정합니다.
- 분류 결과는 이모지와 함께 캘린더·대시보드에 기록됩니다.
- **분류 감정 (8종):** 기쁨 😊 · 놀라움 😮 · 두려움 😨 · 분노 😠 · 불쾌함 😒 · 설렘 🤩 · 슬픔 😢 · 평범함 😐

### 🩺 감정 주치의 (Proactive Doctor)
사용자가 먼저 요청하지 않아도, 최근 일기에서 **심리적 위기 신호를 선제적으로 감지**해 케어 메시지를 건네는 기능입니다.

- **트리거 분석:** 기준일로부터 최근 7일 일기를 모아, OpenAI 임베딩으로 "심리적 고통"을 표현하는 앵커 벡터와의 코사인 유사도를 계산합니다.
- **가중치 누적:** 부정 감정(분노·슬픔·두려움·불쾌함)이 연속될수록 가중치를 키워, 부정 감정이 *쌓이는 패턴*을 민감하게 잡아냅니다.
- **필요도 점수(necessity score):** `부정성 점수 × 0.7 + 일기 응집도 × 0.3`로 산출하며, 임계값(기본 0.5)을 넘고 부정 감정이 존재할 때만 트리거됩니다. (최소 7개 이상의 일기 누적 필요)
- **메시지 생성:** 트리거 시, 해당 주를 대표하는 핵심 일기를 추출해 LLM(gpt-4o-mini)이 **공감 + 조언** 메시지를 실시간 스트리밍으로 작성하고, 기록을 아카이브에 저장합니다.

### 💬 친근한 상담사 (Friendly Counselor)
**감정 주치의의 임계값을 초과하지 않았을 때 기본으로 활성화**되는 일상적 감정 지원 모드입니다. 주치의의 진단형 톤과 달리, 편안한 대화체로 사용자의 감정에 함께 머무릅니다.

> 두 기능의 관계: 필요도 점수가 임계값(0.5)을 **초과**하면 감정 주치의가 선제 개입하고, **미달**이면 친근한 상담사가 일상적인 정서 지원을 담당합니다.

- Few-shot 예시 프롬프트로 일관된 말투를 유지하며, 사용자의 감정 맥락에 맞춰 응답을 스트리밍으로 생성합니다.
- 동일한 스트리밍 엔드포인트에서 `mode` 값(`doctor`/`counselor`)으로 주치의와 전환됩니다.

#### 🔮 친근한 상담사 업데이트 방향 (예정)

> 참고 논문: 한다은 (2024), 「LLM 기반 대화형 에이전트의 공감 유형에 따른 사용자 경험 분석」, 연세대학교 정보대학원 UX전공 석사학위논문

Davis(1983)의 공감 3유형을 LLM 에이전트에 적용한 실증 연구 결과를 바탕으로, **정서적 공감 중심**으로 프롬프트와 응답 로직을 고도화할 예정입니다.

**연구 결과 요약 (One-way ANOVA, n=67, 20–30대)**

| 공감 유형 | 정의 | 인간성(Humanness) 평균 | 결론 |
|---------|------|:---:|------|
| **정서적 공감** | 타인의 감정에 이입되어 *함께 느끼는* 것 | **5.94** | 유의미하게 높음 |
| 인지적 공감 | 타인의 입장·관점을 *추론·이해*하는 것 | 5.40 | 차이 없음 |
| 공유적 공감 | 비슷한 자기 경험을 *공유*하여 공감하는 것 | 5.39 | 차이 없음 |

*(F=3.673, p<.05 — 인간성 항목에서만 유의미한 차이 확인. 신뢰·감정적 이해·감정적 지원은 세 유형 모두 5점 이상으로 차이 없음)*

이 결과를 세 가지 설계 원칙으로 전환합니다.

1. **정서적 공감을 핵심으로** — 사용자들은 AI가 논리적·분석적으로 반응할 것이라고 기대하기 때문에, 섬세하고 구체적인 감정 표현이 *기대 이상의 인간적 느낌*(긍정적 불일치 효과)을 만들어냅니다. 감정을 직접 명명하고 함께 느끼고 있음을 먼저 표현합니다.

2. **공유적 공감은 최소화** — AI가 실제 경험이 있는 것처럼 자기를 노출하면, 챗봇임을 아는 사용자에게 불쾌한 골짜기(Uncanny Valley)를 유발합니다. 정체성을 유지하되 정서적 반응은 진정성 있게 표현합니다.

3. **무조건적 동의보다 균형** — 모든 말에 동의만 하면 가식적으로 느껴집니다. 감정을 지지하면서도 필요한 경우 다른 시각을 조심스럽게 제안할 수 있도록 합니다.

**프롬프트 구조 (예정, Qian et al., 2023 템플릿 기반)**

```
[상황 정의] 정서적 공감 중심의 에이전트 역할·페르소나
[대화 예시] Contrastive CoT — 올바른 공감 vs 피해야 할 반응 (2-3개 Few-shot)
[가이드라인] 언어적·비언어적 표현 규칙
[정리 문장] Role-Play 강화 마무리
```

**공감 흐름 (Empathy Flow)**

```
1단계 → 감정 인정·수용  ("정말 힘들었겠다", "그 감정 충분히 이해해")
2단계 → 경청 신호·후속 질문  ("더 이야기해줄 수 있어?" — 선택적)
3단계 → 감정 되돌아보기 유도  ("지금 가장 힘든 게 뭔지 알 것 같아?" — 선택적)
4단계 → 긍정적 지지·마무리  (필요 시에만 실용적 조언)
```

**핵심 가이드라인**
- 답변은 1–2문장 이내로 짧게 유지 (대화 지속성 확보)
- 해결책 제시보다 감정 인정이 우선
- 무조건적 동의 금지 — 가식적으로 느껴지지 않도록 균형 유지
- 감정 표현 이모지 활용 (😔 🥺 💙), 부정적 상황에서 밝은 이모지 자제
- AI 정체성 유지 — 챗봇이 실제 경험이 있는 것처럼 주장하지 않음

### 🔍 기억 탐험가 (Memory Explorer)
과거 일기를 **자연어 대화로 회상**하는 RAG 챗봇입니다.

- **의도 분석:** 질문을 LLM 구조화 출력으로 파싱해 검색 키워드, 날짜/기간, 대상 감정, 회상 질문 여부 등을 추출합니다.
- **유연한 검색:** 특정 날짜 조회, 기간 필터, ChromaDB 벡터 유사도 검색을 상황에 따라 선택합니다.
- **맥락 유지:** 대화 기록을 누적해 "그날", "다음 날", "그때 그 사람"처럼 **지시어·상대적 시간 이동**을 이해합니다.
- **후보 제시:** 날짜가 불명확하면 가장 관련성 높은 일기 Top-3을 후보로 제안합니다.
- 일기와 무관한 질문은 정중히 거절하고 회상 질문을 유도합니다.

### 📅 대시보드 / 캘린더
월별 감정 분포, 일기 작성 통계, 주치의 아카이브를 시각화해 자신의 감정 흐름을 한눈에 돌아볼 수 있습니다.

---

## 🛠 기술 스택

**Frontend**
- Vue 3 + Vite
- Vue Router
- Supabase (인증)
- lucide-vue-next (아이콘)

**Backend**
- FastAPI + Uvicorn
- SQLite (`local.db` — 사용자/일기/주치의 기록)
- ChromaDB (일기 벡터 검색)
- KoELECTRA 감정 분류 모델 ([`LimYeri/HowRU-KoELECTRA-Emotion-Classifier`](https://huggingface.co/LimYeri/HowRU-KoELECTRA-Emotion-Classifier))
- LangChain + OpenAI (공감/조언/회상 생성)

---

## 🚧 진행 중: 백엔드 DB의 Supabase 이전

현재 데이터는 **로컬 파일**(SQLite `local.db` + ChromaDB `chroma_db/`)에 저장되지만, 배포·재배포를 단순화하기 위해 **Supabase(PostgreSQL)로 이전을 준비 중**입니다.

- **목표:** 로컬 파일 의존 제거 → 백엔드 stateless 화 → 영구 볼륨 없이 배포 가능
- **관계형 데이터** (`users`, `diary_entries`, `doctor_records`): SQLite → Supabase Postgres로 이전. `storage.py`의 데이터 접근 함수와 `main.py` 라우터의 직접 SQL을 Supabase 클라이언트 호출로 교체합니다.
- **벡터 데이터** (ChromaDB): 1차로는 배포 시작 시 Postgres의 일기를 **재색인하는 캐시**로 유지하고, 추후 pgvector 완전 전환을 검토합니다.
- **인증:** 평문 비밀번호 방식을 Supabase Auth(JWT)로 교체하는 작업을 후속 과제로 계획하고 있습니다. (프론트엔드는 이미 `@supabase/supabase-js` 기반)

> 이전 완료 전까지는 위 [설치 절차](#-설치-및-실행)대로 로컬 SQLite/ChromaDB로 동작합니다. 백엔드용 `SUPABASE_URL` / `SUPABASE_KEY` 환경변수 자리는 미리 준비되어 있습니다.

---

## 📁 프로젝트 구조

```
EmD_PR/
├── backend/
│   ├── main.py                 # FastAPI 엔트리포인트 (API 라우팅)
│   ├── storage.py              # SQLite 데이터 접근 계층
│   ├── proactive_doctor.py     # 감정 트리거 분석 + 공감/조언 생성
│   ├── friendly_counselor.py   # 상담사 모드 메시지 생성
│   ├── memory_explorer.py      # ChromaDB 기반 일기 회상 챗봇
│   ├── prompts/                # LLM 프롬프트 (YAML)
│   ├── setup_sqlite.py         # SQLite 스키마 초기화 스크립트
│   └── sync_chroma.py          # SQLite → ChromaDB 동기화
├── frontend/
│   └── src/
│       ├── views/              # 화면 (일기, 대시보드, 탐험가, 주치의 아카이브 등)
│       ├── components/         # 공통 컴포넌트
│       ├── router/             # 라우팅 (인증 가드 포함)
│       └── lib/authClient.js   # Supabase 인증 클라이언트
├── download_model.py           # 감정 분류 모델 다운로드 (~431MB)
├── requirements.txt            # Python 의존성
└── start.sh                    # 백엔드+프론트 동시 실행 스크립트
```

> ⚠️ 모델 파일(`model/`)과 데이터베이스(`local.db`, `chroma_db/`)는 용량 문제로 git에 포함되지 않습니다. 아래 설치 절차에서 복구합니다.

---

## 🚀 설치 및 실행

### 사전 요구사항
- Python 3.10+
- Node.js 18+
- OpenAI API 키
- (선택) Supabase 프로젝트

### 1. 저장소 클론
```bash
git clone <repo-url>
cd EmD_PR
```

### 2. 백엔드 설정

```bash
# 가상환경 생성 및 활성화
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt

# 감정 분류 모델 다운로드 (~431MB, model/ 폴더에 저장)
python download_model.py

# 환경변수 설정: .env.example 을 복사한 뒤 키를 입력
cp .env.example .env
#   → OPENAI_API_KEY 등 채우기

# SQLite 데이터베이스 초기화
python backend/setup_sqlite.py
```

### 3. 프론트엔드 설정

```bash
cd frontend
npm install

# 환경변수 설정: .env.example 을 복사한 뒤 Supabase 값 입력
cp .env.example .env.local
#   → VITE_SUPABASE_URL, VITE_SUPABASE_ANON_KEY 채우기

cd ..
```

### 4. 실행

**방법 A — 한 번에 실행 (권장)**
```bash
./start.sh
```

**방법 B — 개별 실행**
```bash
# 터미널 1: 백엔드
source .venv/bin/activate
cd backend && python main.py

# 터미널 2: 프론트엔드
cd frontend && npm run dev
```

- 프론트엔드: http://localhost:5173
- 백엔드 API: http://localhost:8000 (문서: http://localhost:8000/docs)

---

## 🔑 환경변수

### `.env` (백엔드)
| 변수 | 필수 | 설명 |
|------|:---:|------|
| `OPENAI_API_KEY` | ✅ | LLM 기능(주치의/상담사/탐험가)에 필요 |
| `LANGSMITH_*` | ⬜ | LangSmith 추적 (선택) |
| `SUPABASE_URL` / `SUPABASE_KEY` | ⬜ | Supabase 연동 시 |
| `HF_TOKEN` | ⬜ | 비공개 모델 다운로드 시 |

### `frontend/.env.local` (프론트)
| 변수 | 필수 | 설명 |
|------|:---:|------|
| `VITE_SUPABASE_URL` | ✅ | Supabase 프로젝트 URL |
| `VITE_SUPABASE_ANON_KEY` | ✅ | Supabase anon 키 |

---

## 📡 주요 API 엔드포인트

| 메서드 | 경로 | 설명 |
|--------|------|------|
| `POST` | `/api/auth/signup` · `/api/auth/login` | 회원가입 / 로그인 |
| `POST` | `/api/diary/{user_id}/date/{date}` | 일기 저장 + 감정 분석 |
| `GET` | `/api/diary/{user_id}/{year}/{month}` | 월별 감정 조회 |
| `GET` | `/api/diary/{user_id}/doctor/trigger` | 감정 트리거 분석 |
| `POST` | `/api/diary/{user_id}/doctor/stream` | 주치의/상담사 메시지 스트리밍 |
| `POST` | `/api/explorer/{user_id}/chat` | 기억 탐험가 대화 |

전체 명세는 실행 후 `/docs`(Swagger UI)에서 확인할 수 있습니다.
