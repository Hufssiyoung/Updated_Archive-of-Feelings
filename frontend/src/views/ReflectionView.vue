<script setup>
import { ref, computed, watch, onMounted } from 'vue';
import { ChevronLeft, ChevronRight, Bot, Sparkles, X } from 'lucide-vue-next';

import { authClient, authState } from '../lib/authClient';

const currentDate = ref(new Date());
const selectedDate = ref(null);
const USER_ID = ref(''); // DB 통신 시 사용할 사용자 고유 ID
const monthDiaryData = ref({});
const diaryCount = ref(0);

const doctorStatus = ref(''); // 'analyzing', 'streaming', 'complete', 'error'
const doctorMessage = ref('');
const doctorScore = ref(0);
const showDoctorSection = ref(false);
const responseType = ref(''); // 'doctor' | 'counselor'

onMounted(async () => {
  if (authState.user?.id) {
    USER_ID.value = authState.user.id;
    await fetchDiaryCount();
    await fetchMonthData(currentDate.value.getFullYear(), currentDate.value.getMonth() + 1);
  }
});
const isAnalyzing = ref(false);

const fetchDiaryCount = async () => {
  if (!USER_ID.value) return;
  try {
    const res = await fetch(`/api/diary/${USER_ID.value}/count`);
    if (res.ok) {
      const data = await res.json();
      diaryCount.value = data.count;
    }
  } catch (e) {
    console.error('Failed to fetch diary count:', e);
  }
};

const fetchMonthData = async (year, month) => {
  try {
    if (!USER_ID.value) return; // ID 설정 후 요청
    const res = await fetch(`/api/diary/${USER_ID.value}/${year}/${month}`);
    if (res.ok) {
      monthDiaryData.value = await res.json();
    }
  } catch (e) {
    console.error('Failed to fetch month data:', e);
  }
};

watch(() => currentDate.value, async (newDate) => {
  await fetchMonthData(newDate.getFullYear(), newDate.getMonth() + 1);
}, { immediate: true });

const currentMonthName = computed(() => {
  return currentDate.value.toLocaleString('ko-KR', { year: 'numeric', month: 'long' });
});

const formatSelectedDate = computed(() => {
  if (!selectedDate.value) return '';
  const year = selectedDate.value.getFullYear();
  const month = selectedDate.value.getMonth() + 1;
  const date = selectedDate.value.getDate();
  const dayNames = ['일', '월', '화', '수', '목', '금', '토'];
  const day = dayNames[selectedDate.value.getDay()];
  return `${year}년 ${month}월 ${date}일 ${day}요일`;
});

const selectedDateStr = computed(() => {
  if (!selectedDate.value) return '';
  const d = selectedDate.value;
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
});

const hasDiaryForSelectedDate = computed(() => {
  if (!selectedDate.value) return false;
  return !!monthDiaryData.value[selectedDateStr.value];
});

const diaryContent = ref('');
const aiEmotion = ref({
  emoji: '',
  text: ''
});

const showEmotionPicker = ref(false);
const availableEmotions = [
  { text: '기쁨', emoji: '😊' },
  { text: '놀라움', emoji: '😮' },
  { text: '두려움', emoji: '😨' },
  { text: '분노', emoji: '😠' },
  { text: '불쾌함', emoji: '😒' },
  { text: '설렘', emoji: '🤩' },
  { text: '슬픔', emoji: '😢' },
  { text: '평범함', emoji: '😐' }
];

const changeEmotion = async (emotion) => {
  aiEmotion.value = { emoji: emotion.emoji, text: emotion.text };
  showEmotionPicker.value = false;
  
  if (!diaryContent.value.trim()) return;
  
  const d = selectedDate.value;
  const dateStr = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  
  try {
    const res = await fetch(`/api/diary/${USER_ID.value}/date/${dateStr}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: diaryContent.value, emotion: emotion.text })
    });
    
    const data = await res.json();
    if (data.status === 'success') {
      monthDiaryData.value[dateStr] = { emotion: data.emotion, emoji: data.emoji };
    }
  } catch (e) {
    console.error('Failed to update emotion:', e);
  }
};

const isSameDay = (d1, d2) => {
  return d1 && d2 && 
    d1.getFullYear() === d2.getFullYear() && 
    d1.getMonth() === d2.getMonth() && 
    d1.getDate() === d2.getDate();
};

const calendarDays = computed(() => {
  const year = currentDate.value.getFullYear();
  const month = currentDate.value.getMonth();
  
  const firstDayOfMonth = new Date(year, month, 1);
  const lastDayOfMonth = new Date(year, month + 1, 0);
  
  const daysInMonth = lastDayOfMonth.getDate();
  const startingDayOfWeek = firstDayOfMonth.getDay();
  
  const lastDayOfPrevMonth = new Date(year, month, 0).getDate();
  
  const days = [];
  
  for (let i = startingDayOfWeek - 1; i >= 0; i--) {
    days.push({
      date: lastDayOfPrevMonth - i,
      month: 'prev',
      isSelected: isSameDay(new Date(year, month - 1, lastDayOfPrevMonth - i), selectedDate.value),
      hasData: false,
      isOrange: false,
      dateObj: new Date(year, month - 1, lastDayOfPrevMonth - i)
    });
  }
  
  for (let i = 1; i <= daysInMonth; i++) {
    const d = new Date(year, month, i);
    const isSelected = isSameDay(d, selectedDate.value);
    
    // Check backend data mapping
    const dateStr = `${year}-${String(month + 1).padStart(2, '0')}-${String(i).padStart(2, '0')}`;
    const dayData = monthDiaryData.value[dateStr];
    
    const hasData = !!dayData;
    const emoji = dayData ? dayData.emoji : null;
    const isOrange = false;
    
    days.push({
      date: i,
      month: 'current',
      isSelected,
      hasData,
      isOrange,
      emoji,
      dateObj: d
    });
  }
  
  const remainingCells = 42 - days.length;
  for (let i = 1; i <= remainingCells; i++) {
    days.push({
      date: i,
      month: 'next',
      isSelected: isSameDay(new Date(year, month + 1, i), selectedDate.value),
      hasData: false,
      isOrange: false,
      dateObj: new Date(year, month + 1, i)
    });
  }
  
  return days;
});

const prevMonth = () => {
  currentDate.value = new Date(currentDate.value.getFullYear(), currentDate.value.getMonth() - 1, 1);
};

const nextMonth = () => {
  currentDate.value = new Date(currentDate.value.getFullYear(), currentDate.value.getMonth() + 1, 1);
};

const selectDay = async (day) => {
  selectedDate.value = day.dateObj;
  // Reset content when switching days to simulate a fresh pad
  diaryContent.value = '';
  aiEmotion.value = { emoji: '', text: '' };
  showEmotionPicker.value = false;
  
  if (day.month === 'prev') {
    prevMonth();
  } else if (day.month === 'next') {
    nextMonth();
  }
  
  // Load data from backend
  try {
    const d = day.dateObj;
    const dateStr = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
    const res = await fetch(`/api/diary/${USER_ID.value}/date/${dateStr}`);
    if (res.ok) {
      const data = await res.json();
      if (data.text) {
        diaryContent.value = data.text;
        aiEmotion.value = { emoji: data.emoji, text: data.emotion };
      }
    }
  } catch (e) {
    console.error('Network Error:', e);
  }
};

const closeEditor = () => {
  selectedDate.value = null;
  showDoctorSection.value = false;
  doctorStatus.value = '';
  doctorMessage.value = '';
  responseType.value = '';
};


const closeDoctorSection = () => {
  showDoctorSection.value = false;
  doctorStatus.value = '';
  doctorMessage.value = '';
  responseType.value = '';
};

const renderInline = (text) => text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');

const renderMarkdown = (text) => {
  if (!text) return '';
  const escape = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  const blocks = text.split(/\n\n+/);
  return blocks.map(block => {
    const trimmed = block.trim();
    if (!trimmed) return '';
    const lines = trimmed.split('\n');
    if (lines.some(l => /^\d+\./.test(l.trim()))) {
      const items = lines
        .filter(l => /^\d+\./.test(l.trim()))
        .map(l => `<li>${renderInline(escape(l.replace(/^\d+\.\s*/, '')))}</li>`);
      return `<ol>${items.join('')}</ol>`;
    }
    return `<p>${lines.map(l => renderInline(escape(l))).join('<br>')}</p>`;
  }).join('');
};

const saveDiary = async () => {
  if (!diaryContent.value.trim()) {
    alert("일기 내용을 먼저 작성해주세요.");
    return;
  }

  const isNewEntry = !hasDiaryForSelectedDate.value;

  isAnalyzing.value = true;
  aiEmotion.value = { emoji: '', text: '' };
  showEmotionPicker.value = false;
  showDoctorSection.value = false;
  doctorMessage.value = '';
  responseType.value = '';

  const d = selectedDate.value;
  const dateStr = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;

  try {
    const res = await fetch(`/api/diary/${USER_ID.value}/date/${dateStr}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: diaryContent.value })
    });

    const data = await res.json();
    if (data.status === 'success') {
      aiEmotion.value = { emoji: data.emoji, text: data.emotion };
      monthDiaryData.value[dateStr] = { emotion: data.emotion, emoji: data.emoji };
      await fetchDiaryCount();
    } else {
      alert(data.message || "오류가 발생했습니다.");
      isAnalyzing.value = false;
      return;
    }
  } catch (e) {
    console.error(e);
    alert("백엔드 서버와 연결이 끊어졌습니다.");
    isAnalyzing.value = false;
    return;
  }
  isAnalyzing.value = false;

  if (!isNewEntry) return;

  // 저장 후 자동 분석
  try {
    showDoctorSection.value = true;
    doctorStatus.value = 'analyzing';
    doctorMessage.value = '감정 패턴을 분석하고 있어요...';

    const triggerRes = await fetch(`/api/diary/${USER_ID.value}/doctor/trigger?date=${dateStr}`);
    const triggerData = await triggerRes.json();

    // 데이터 부족 시 AI 응답 없이 종료
    if (triggerData.insufficient || triggerData.insufficient_window || !triggerData.context) {
      showDoctorSection.value = false;
      return;
    }

    responseType.value = triggerData.triggered ? 'doctor' : 'counselor';
    doctorStatus.value = 'streaming';
    doctorScore.value = triggerData.score;
    doctorMessage.value = '';

    const streamRes = await fetch(`/api/diary/${USER_ID.value}/doctor/stream`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        context: triggerData.context,
        date: dateStr,
        dominant_emotion: triggerData.context.dominant_emotion || '',
        score: triggerData.score,
        mode: triggerData.triggered ? 'doctor' : 'counselor'
      })
    });

    const reader = streamRes.body.getReader();
    const decoder = new TextDecoder("utf-8");
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      doctorMessage.value += decoder.decode(value, { stream: true });
    }
    doctorStatus.value = 'complete';
  } catch (e) {
    console.error(e);
    showDoctorSection.value = false;
  }
};
</script>

<template>
  <main class="container">
    <div class="page-layout">
      <!-- Left: Calendar Section -->
      <div class="calendar-section">
        <div class="floating-chat-centered" v-if="!selectedDate">
          <div class="chat-icon">
            <Bot :size="36" stroke-width="2" />
          </div>
          <div class="chat-bubble">
            <p>"새로운 하루, 새로운 기록. 오늘도 멋진 하루를 보내고 계시네요."</p>
          </div>
        </div>
        
        <div class="calendar-card">
          <div class="calendar-header">
            <div>
              <h2 class="calendar-title">다이어리</h2>
              <p class="calendar-month">{{ currentMonthName }}</p>
            </div>
            <div class="calendar-nav">
              <button class="nav-btn" @click="prevMonth"><ChevronLeft :size="20" /></button>
              <button class="nav-btn" @click="nextMonth"><ChevronRight :size="20" /></button>
            </div>
          </div>
          
          <div class="calendar-grid">
            <div class="weekday">일</div>
            <div class="weekday">월</div>
            <div class="weekday">화</div>
            <div class="weekday">수</div>
            <div class="weekday">목</div>
            <div class="weekday">금</div>
            <div class="weekday">토</div>
            
            <div 
              v-for="(day, index) in calendarDays" 
              :key="index"
              class="day"
              :class="{
                'prev-month': day.month !== 'current',
                'has-data': day.hasData && !day.isOrange,
                'filled-orange': day.isOrange && day.month === 'current',
                'active': day.isSelected
              }"
              @click="selectDay(day)"
            >
              <span class="day-number">{{ day.date }}</span>
              <div class="emoji-space">
                <span v-if="day.emoji">{{ day.emoji }}</span>
              </div>
            </div>
          </div>
          

        </div>
      </div>
      
      <!-- Right: Diary Editor Section -->
      <div class="editor-section" v-if="selectedDate">
        <div class="editor-card">
          <div class="editor-header">
            <h3 class="editor-date">{{ formatSelectedDate }}</h3>
            <button class="btn-close" @click="closeEditor"><X :size="24" /></button>
          </div>
          
          <div class="ai-analysis">
            <div class="ai-label">
              <Sparkles class="ai-icon" :size="21" />
              AI 감정 분석
            </div>
            <div class="emotion-result" v-if="isAnalyzing">
              <span>분석 중...</span>
            </div>
            <div class="emotion-picker-wrapper" v-else-if="aiEmotion.text">
              <div class="emotion-result clickable" @click="showEmotionPicker = !showEmotionPicker">
                <span class="emoji">{{ aiEmotion.emoji }}</span>
                <span class="emotion-text">{{ aiEmotion.text }}</span>
                <span class="dropdown-icon">▼</span>
              </div>
              
              <div class="emotion-dropdown" v-if="showEmotionPicker">
                <div 
                  v-for="emo in availableEmotions" 
                  :key="emo.text"
                  class="emotion-option"
                  @click="changeEmotion(emo)"
                  :class="{ active: emo.text === aiEmotion.text }"
                >
                  <span class="emoji-sm">{{ emo.emoji }}</span>
                  <span>{{ emo.text }}</span>
                </div>
              </div>
            </div>
            <div class="emotion-result" v-else style="background: transparent; box-shadow: none;">
              <span style="color: var(--text-light); font-size: 0.9rem;">아직 감정이 분석되지 않았습니다</span>
            </div>
          </div>
          
          <textarea
            v-if="!showDoctorSection"
            class="diary-textarea"
            v-model="diaryContent"
            placeholder="오늘 하루는 어땠나요?
당신의 감정을 자유롭게 적어보세요..."
          ></textarea>

          <!-- AI 응답 (일기 영역 대체) -->
          <div v-if="showDoctorSection" class="ai-response-area">
            <div class="doctor-header">
              <h4 class="doctor-title">{{ responseType === 'doctor' ? '🩺 감정 주치의' : '💬 친근한 상담사' }}</h4>
              <div class="status-badge" :class="doctorStatus">
                <span class="status-dot"></span>
                <span class="status-text">
                  {{ doctorStatus === 'analyzing' ? '분석 중...' : doctorStatus === 'streaming' ? '메시지 생성 중...' : doctorStatus === 'error' ? '분석 불가' : '완료' }}
                </span>
              </div>
            </div>
            <div class="doctor-message-box">
              <div class="doctor-message-content" v-html="renderMarkdown(doctorMessage)"></div>
            </div>
          </div>

          <div class="editor-actions" v-if="!showDoctorSection">
            <button class="btn btn-primary" @click="saveDiary">{{ hasDiaryForSelectedDate ? '수정' : '저장' }}</button>
          </div>

          <div v-if="showDoctorSection && (doctorStatus === 'complete' || doctorStatus === 'error')" class="editor-actions">
            <button class="btn-close-doctor" @click="closeDoctorSection">닫기</button>
          </div>

        </div>
      </div>
    </div>
  </main>
</template>

<style scoped>
.page-layout {
  display: flex;
  justify-content: center;
  gap: 2rem;
  max-width: 100%;
  margin: 2rem auto 6rem;
  align-items: start;
  width: 100%;
}

.calendar-section {
  flex: 1.2;
  width: 100%;
  max-width: 750px;
}

.editor-section {
  flex: 1.4;
  width: 100%;
  max-width: 800px;
}

.calendar-card {
  background: var(--card-bg);
  border-radius: 2rem;
  padding: 2.5rem 3.5rem 2.5rem 2.5rem; /* Shift contents slightly left while maintaining balance */
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.08);
  width: 100%;
  position: relative;
  overflow: hidden;
}

.calendar-card::before {
  content: '';
  position: absolute;
  top: 0;
  right: 0;
  width: 50%;
  height: 50%;
  background: radial-gradient(circle at top right, rgba(59, 130, 246, 0.08) 0%, rgba(255, 255, 255, 0) 60%);
  pointer-events: none;
}

.calendar-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 2rem;
  position: relative;
  z-index: 2;
}

.calendar-title {
  font-size: 1.75rem;
  font-weight: 800;
  margin-bottom: 0.25rem;
  color: var(--text-primary);
  letter-spacing: -0.02em;
}

.calendar-month {
  color: var(--text-secondary);
  font-size: 1rem;
  font-weight: 500;
}

.calendar-nav {
  display: flex;
  gap: 1rem;
}

.nav-btn {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--text-secondary);
  background: white;
  box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05);
  border: 1px solid var(--border-color);
}

.nav-btn:hover {
  color: var(--primary);
  border-color: var(--primary-light);
  box-shadow: 0 10px 15px -3px rgba(0,0,0,0.05);
  transform: translateY(-2px);
}

.calendar-grid {
  display: grid;
  grid-template-columns: repeat(7, minmax(0, 1fr));
  gap: 1rem;
  text-align: center;
  margin-bottom: 2rem;
}

.weekday {
  font-size: 0.85rem;
  font-weight: 700;
  color: var(--text-light);
  margin-bottom: 1rem;
  letter-spacing: 0.05em;
}

.day {
  aspect-ratio: 0.85;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: flex-start;
  padding-top: 15%;
  font-size: 1rem;
  font-weight: 700;
  border-radius: 1rem;
  color: var(--text-primary);
  border: 1px solid var(--border-color);
  position: relative;
  background: white;
  transition: all 0.2s ease;
}

.day-number {
  font-weight: 700;
}

.emoji-space {
  margin-top: auto;
  margin-bottom: 10%;
  min-height: 1.5rem;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.25rem;
}

.day:hover:not(.active):not(.prev-month) {
  border-color: var(--primary-light);
  transform: translateY(-2px);
  box-shadow: var(--shadow-sm);
  cursor: pointer;
}

.prev-month {
  color: #cbd5e1;
  border-color: transparent;
  background: transparent;
}

.day.has-data {
  background: var(--primary-light);
  border-color: transparent;
}

.day.filled-orange {
  background: #fff7ed;
  border-color: transparent;
}

.day.active {
  background: var(--primary);
  color: white;
  border-color: transparent;
  box-shadow: 0 10px 20px -5px rgba(59, 130, 246, 0.4);
  transform: scale(1.05);
  z-index: 2;
}



.floating-chat-centered {
  margin-bottom: 2rem;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 1.5rem;
}

.chat-icon {
  background: white;
  color: var(--primary);
  width: 60px;
  height: 60px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.05);
  flex-shrink: 0;
  border: 4px solid var(--bg-color);
  z-index: 2;
}

.chat-bubble {
  background: white;
  padding: 1.25rem 1.5rem;
  border-radius: 9999px;
  box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.05);
  position: relative;
}

.chat-bubble::before {
  content: '';
  position: absolute;
  left: -12px;
  top: 50%;
  transform: translateY(-50%);
  border-width: 12px 12px 12px 0;
  border-style: solid;
  border-color: transparent white transparent transparent;
}

.chat-bubble p {
  margin: 0;
  color: var(--text-primary);
  font-weight: 600;
  font-size: 0.95rem;
}

/* Editor Section Styles */
.editor-card {
  background: var(--card-bg);
  border-radius: 2rem;
  padding: 2.5rem 3rem;
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.08);
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  min-height: 600px;
}

.editor-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}

.editor-date {
  font-size: 1.35rem;
  font-weight: 800;
  color: var(--text-primary);
}

.btn-close {
  background: transparent;
  border: none;
  color: var(--text-light);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0.5rem;
  border-radius: 50%;
  transition: all 0.2s ease;
  margin-right: -0.5rem;
}

.btn-close:hover {
  background: var(--bg-color);
  color: var(--text-primary);
}

.editor-actions {
  margin-top: 1rem;
  display: flex;
  justify-content: flex-end;
  border-top: 1px dashed var(--border-color);
  padding-top: 1.5rem;
}

.btn-sm {
  padding: 0.4rem 1.2rem;
  font-size: 0.85rem;
}

.ai-analysis {
  background: var(--bg-color);
  border-radius: 1rem;
  padding: 1.25rem 1.5rem;
  margin-bottom: 2rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.ai-label {
  display: flex;
  align-items: center;
  gap: 0.65rem;
  font-weight: 700;
  font-size: 1.1rem;
  color: var(--primary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin-left: 30px;
}

.ai-icon {
  color: var(--primary);
}

.emotion-result {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  background: white;
  padding: 0.75rem 1rem;
  border-radius: 0.75rem;
  box-shadow: var(--shadow-sm);
  width: fit-content;
  margin-right: 30px;
}

.emotion-picker-wrapper {
  position: relative;
  margin-right: 30px;
}

.emotion-picker-wrapper .emotion-result {
  margin-right: 0;
}

.emotion-result.clickable {
  cursor: pointer;
  transition: all 0.2s ease;
}

.emotion-result.clickable:hover {
  background: var(--bg-color);
  transform: translateY(-2px);
}

.dropdown-icon {
  font-size: 0.7rem;
  color: var(--text-light);
  margin-left: 0.25rem;
}

.emotion-dropdown {
  position: absolute;
  top: calc(100% + 0.5rem);
  right: 0;
  background: white;
  border-radius: 1rem;
  box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.1);
  border: 1px solid var(--border-color);
  padding: 0.5rem;
  z-index: 10;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.25rem;
  min-width: 200px;
}

.emotion-option {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem 0.75rem;
  border-radius: 0.5rem;
  cursor: pointer;
  transition: all 0.2s ease;
  font-size: 0.95rem;
  font-weight: 600;
  color: var(--text-primary);
}

.emotion-option:hover {
  background: var(--primary-light);
}

.emotion-option.active {
  background: var(--primary-light);
  color: var(--primary);
}

.emoji-sm {
  font-size: 1.1rem;
}

.emoji {
  font-size: 1.5rem;
}

.emotion-text {
  font-weight: 700;
  color: var(--text-primary);
  font-size: 1.1rem;
}

.diary-textarea {
  flex: 1;
  width: 100%;
  border: none;
  resize: none;
  font-family: inherit;
  font-size: 1.1rem;
  color: var(--text-primary);
  line-height: 1.7;
  padding: 1rem 0;
  background: transparent;
  min-height: 320px;
}

.ai-response-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 1rem;
  min-height: 320px;
  padding: 1rem 0;
  overflow-y: auto;
}

.diary-textarea:focus {
  outline: none;
}

.diary-textarea::placeholder {
  color: var(--text-light);
  font-style: italic;
}

.doctor-action-wrapper {
  margin-top: 10px;
  padding: 1.05rem 1.5rem;
  background: linear-gradient(135deg, rgba(14, 165, 233, 0.06), rgba(99, 102, 241, 0.06));
  border-radius: 1rem;
  border: 1px solid rgba(99, 102, 241, 0.18);
}

.btn-doctor {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.6rem;
  padding: 0.9rem 1.75rem;
  background: linear-gradient(135deg, #0ea5e9 0%, #6366f1 100%);
  color: white;
  font-weight: 700;
  font-size: 1rem;
  border: none;
  border-radius: 0.85rem;
  cursor: pointer;
  box-shadow: 0 4px 14px rgba(99, 102, 241, 0.35);
  transition: all 0.2s ease;
}

.btn-doctor:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(99, 102, 241, 0.45);
}

.doctor-footer {
  display: flex;
  justify-content: flex-end;
  padding-top: 1rem;
  border-top: 1px solid var(--border-color);
  margin-top: 0.5rem;
}

.btn-close-doctor {
  padding: 0.6rem 1.75rem;
  background: transparent;
  color: var(--text-secondary);
  font-weight: 600;
  font-size: 0.95rem;
  border: 1px solid var(--border-color);
  border-radius: 0.75rem;
  cursor: pointer;
  transition: all 0.2s ease;
}

.btn-close-doctor:hover {
  background: var(--bg-color);
  color: var(--text-primary);
  border-color: var(--text-light);
}

.doctor-message-content p {
  margin: 0 0 1rem;
  line-height: 1.8;
  color: var(--text-primary);
  font-size: 0.97rem;
}

.doctor-message-content p:last-child {
  margin-bottom: 0;
}

.doctor-message-content strong {
  font-weight: 800;
  color: var(--text-primary);
}

.doctor-message-content ol {
  padding-left: 1.4rem;
  margin: 0 0 1rem;
}

.doctor-message-content li {
  margin-bottom: 0.85rem;
  line-height: 1.75;
  color: var(--text-primary);
  font-size: 0.97rem;
}

.doctor-message-content li:last-child {
  margin-bottom: 0;
}

@media (max-width: 1024px) {
  .page-layout {
    flex-direction: column;
    align-items: center;
    gap: 3rem;
  }
  
  .editor-card {
    min-height: 400px;
  }
}

@media (max-width: 768px) {
  .calendar-card, .editor-card {
    padding: 1.5rem;
  }
  
  .calendar-grid {
    gap: 0.5rem;
  }
  
  .day {
    font-size: 0.95rem;
    border-radius: 0.75rem;
  }
  
  .calendar-header {
    flex-direction: column;
    gap: 1rem;
  }

  
  .floating-chat-centered {
    flex-direction: column;
    text-align: center;
  }
  
  .chat-bubble::before {
    display: none;
  }
  
  .chat-bubble {
    border-radius: 20px;
  }
}
</style>
