<script setup>
import { ref, computed, onMounted, watch } from 'vue';
import { useRouter } from 'vue-router';
import { 
  BarChart2, 
  TrendingUp, 
  Award, 
  Smile, 
  Flame, 
  Activity, 
  BookOpen, 
  ChevronDown, 
  ChevronUp, 
  ArrowRight,
  Info,
  CalendarDays
} from 'lucide-vue-next';
import { authState } from '../lib/authClient';

const router = useRouter();
const allDiaries = ref([]);
const isLoading = ref(true);
const selectedFilter = ref('30'); // '7', '30', 'all'
const expandedDiaries = ref({}); // { dateStr: boolean }

const emotionColors = {
  '기쁨': '#eab308', // Warm Gold/Yellow
  '설렘': '#f43f5e', // Vibrant Rose/Pink
  '놀라움': '#8b5cf6', // Indigo/Purple
  '평범함': '#64748b', // Slate Gray
  '슬픔': '#3b82f6', // Ocean Blue
  '두려움': '#06b6d4', // Cyan/Teal
  '분노': '#ef4444', // Fiery Red
  '불쾌함': '#f97316'  // Sunset Orange
};

const emotionEmoji = {
  '기쁨': '😊',
  '놀라움': '😮',
  '두려움': '😨',
  '분노': '😠',
  '불쾌함': '😒',
  '설렘': '🤩',
  '슬픔': '😢',
  '평범함': '😐'
};

const fetchDiaries = async () => {
  if (!authState.user?.id) return;
  try {
    const res = await fetch(`/api/diary/${authState.user.id}/all`);
    if (res.ok) {
      const data = await res.json();
      allDiaries.value = data.diaries || [];
    }
  } catch (e) {
    console.error('Failed to fetch diaries:', e);
  }
};

const fetchDoctorRecords = async () => {
  if (!authState.user?.id) return;
  try {
    const res = await fetch(`/api/diary/${authState.user.id}/doctor/archive`);
    if (res.ok) {
      const data = await res.json();
      doctorRecords.value = data.records || [];
    }
  } catch (e) {
    console.error('Failed to fetch doctor records:', e);
  }
};

const fetchDashboardData = async () => {
  isLoading.value = true;
  await Promise.all([fetchDiaries(), fetchDoctorRecords()]);
  isLoading.value = false;
};

onMounted(() => {
  if (!authState.user) {
    router.push('/login');
  } else {
    fetchDashboardData();
  }
});

// Helper for filtering by date
const filteredDiaries = computed(() => {
  if (selectedFilter.value === 'all') return allDiaries.value;
  
  const daysLimit = parseInt(selectedFilter.value, 10);
  const cutoffDate = new Date();
  cutoffDate.setDate(cutoffDate.getDate() - daysLimit);
  cutoffDate.setHours(0, 0, 0, 0);
  
  return allDiaries.value.filter(diary => {
    const entryDate = new Date(diary.date);
    return entryDate >= cutoffDate;
  });
});

// Summary Stats
const totalCount = computed(() => filteredDiaries.value.length);

const streakInfo = computed(() => {
  if (allDiaries.value.length === 0) return { current: 0, longest: 0 };
  
  // Extract unique dates sorted descending
  const dates = [...new Set(allDiaries.value.map(d => d.date))].sort((a, b) => new Date(b) - new Date(a));
  
  let currentStreak = 0;
  const today = new Date();
  today.setHours(0,0,0,0);
  const yesterday = new Date(today);
  yesterday.setDate(yesterday.getDate() - 1);
  
  const newestDate = new Date(dates[0]);
  newestDate.setHours(0,0,0,0);
  
  // If latest entry is today or yesterday, streak is active
  if (newestDate.getTime() === today.getTime() || newestDate.getTime() === yesterday.getTime()) {
    currentStreak = 1;
    for (let i = 0; i < dates.length - 1; i++) {
      const d1 = new Date(dates[i]);
      const d2 = new Date(dates[i+1]);
      d1.setHours(0,0,0,0);
      d2.setHours(0,0,0,0);
      
      const diffTime = Math.abs(d1 - d2);
      const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
      
      if (diffDays === 1) {
        currentStreak++;
      } else if (diffDays > 1) {
        break;
      }
    }
  }
  
  // Calculate longest streak
  const ascDates = [...new Set(allDiaries.value.map(d => d.date))].sort((a, b) => new Date(a) - new Date(b));
  let longestStreak = 0;
  let tempStreak = 0;
  let prevDate = null;
  
  for (let i = 0; i < ascDates.length; i++) {
    const curr = new Date(ascDates[i]);
    curr.setHours(0,0,0,0);
    
    if (!prevDate) {
      tempStreak = 1;
    } else {
      const diffTime = Math.abs(curr - prevDate);
      const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
      if (diffDays === 1) {
        tempStreak++;
      } else if (diffDays > 1) {
        if (tempStreak > longestStreak) {
          longestStreak = tempStreak;
        }
        tempStreak = 1;
      }
    }
    prevDate = curr;
  }
  if (tempStreak > longestStreak) {
    longestStreak = tempStreak;
  }
  
  return { current: currentStreak, longest: longestStreak };
});

const doctorRecords = ref([]);

const filteredDoctorRecords = computed(() => {
  if (selectedFilter.value === 'all') return doctorRecords.value;
  
  const daysLimit = parseInt(selectedFilter.value, 10);
  const cutoffDate = new Date();
  cutoffDate.setDate(cutoffDate.getDate() - daysLimit);
  cutoffDate.setHours(0, 0, 0, 0);
  
  return doctorRecords.value.filter(record => {
    const entryDate = new Date(record.date);
    return entryDate >= cutoffDate;
  });
});

const doctorInterventionsCount = computed(() => filteredDoctorRecords.value.length);

// Emotion Distribution calculations
const emotionStats = computed(() => {
  const diaries = filteredDiaries.value;
  const list = ['기쁨', '설렘', '놀라움', '평범함', '슬픔', '두려움', '분노', '불쾌함'];
  const counts = {};
  list.forEach(emo => counts[emo] = 0);
  
  diaries.forEach(d => {
    if (counts[d.emotion] !== undefined) {
      counts[d.emotion]++;
    } else {
      counts['평범함']++;
    }
  });
  
  return list.map(name => {
    const count = counts[name];
    const percentage = totalCount.value > 0 ? Math.round((count / totalCount.value) * 100) : 0;
    return {
      name,
      count,
      percentage,
      emoji: emotionEmoji[name],
      color: emotionColors[name]
    };
  }).sort((a, b) => b.count - a.count);
});

const dominantEmotionInfo = computed(() => {
  if (totalCount.value === 0) return { name: '데이터 없음', emoji: '❓', color: '#94a3b8' };
  const top = emotionStats.value[0];
  return {
    name: top.name,
    emoji: top.emoji,
    color: top.color
  };
});

// Positive / Neutral / Negative Ratio
const valenceRatio = computed(() => {
  const diaries = filteredDiaries.value;
  if (diaries.length === 0) return { positive: 0, neutral: 0, negative: 0 };
  
  let pos = 0, neu = 0, neg = 0;
  diaries.forEach(d => {
    if (['기쁨', '설렘', '놀라움'].includes(d.emotion)) {
      pos++;
    } else if (['평범함'].includes(d.emotion)) {
      neu++;
    } else {
      neg++;
    }
  });
  
  const total = diaries.length;
  return {
    positive: Math.round((pos / total) * 100),
    neutral: Math.round((neu / total) * 100),
    negative: Math.round((neg / total) * 100)
  };
});

// Weekly Rhythm (Diary count & dominant emotion by day of week)
const weeklyRhythm = computed(() => {
  const diaries = filteredDiaries.value;
  const daysOfWeek = ['일', '월', '화', '수', '목', '금', '토'];
  const rhythm = daysOfWeek.map((name, index) => ({
    name,
    index,
    count: 0,
    emotions: {}
  }));
  
  diaries.forEach(d => {
    const dateObj = new Date(d.date);
    const dayIndex = dateObj.getDay();
    rhythm[dayIndex].count++;
    
    if (!rhythm[dayIndex].emotions[d.emotion]) {
      rhythm[dayIndex].emotions[d.emotion] = 0;
    }
    rhythm[dayIndex].emotions[d.emotion]++;
  });
  
  // Find dominant emotion for each weekday
  const maxDayCount = Math.max(...rhythm.map(r => r.count), 1);
  
  return rhythm.map(r => {
    let dominant = '평범함';
    let maxVal = -1;
    Object.entries(r.emotions).forEach(([emo, cnt]) => {
      if (cnt > maxVal) {
        maxVal = cnt;
        dominant = emo;
      }
    });
    
    return {
      ...r,
      dominantEmotion: r.count > 0 ? dominant : null,
      emoji: r.count > 0 ? emotionEmoji[dominant] : '',
      color: r.count > 0 ? emotionColors[dominant] : '#e2e8f0',
      heightPercent: Math.round((r.count / maxDayCount) * 100)
    };
  });
});

// Toggle timeline item expansion
const toggleDiary = (date) => {
  expandedDiaries.value[date] = !expandedDiaries.value[date];
};

// Format Date string for display
const formatDate = (dateStr) => {
  const dateObj = new Date(dateStr);
  const month = dateObj.getMonth() + 1;
  const date = dateObj.getDate();
  const days = ['일', '월', '화', '수', '목', '금', '토'];
  const day = days[dateObj.getDay()];
  return `${month}월 ${date}일 (${day})`;
};



const navigateToPersonalDiary = () => {
  router.push('/personal_diary');
};

const valencePieChart = computed(() => {
  const { positive, neutral, negative } = valenceRatio.value;
  if (totalCount.value === 0) return '';
  
  // Create an SVG pie/donut chart slices using stroke-dasharray
  // Radius = 50, Circumference = 2 * PI * R ≈ 314
  const radius = 50;
  const circ = 2 * Math.PI * radius;
  
  const posStroke = (positive / 100) * circ;
  const neuStroke = (neutral / 100) * circ;
  const negStroke = (negative / 100) * circ;
  
  let currentOffset = 0;
  
  const posOffset = currentOffset;
  currentOffset -= posStroke;
  
  const neuOffset = currentOffset;
  currentOffset -= neuStroke;
  
  const negOffset = currentOffset;
  
  return {
    circ,
    positive: { stroke: posStroke, offset: posOffset },
    neutral: { stroke: neuStroke, offset: neuOffset },
    negative: { stroke: negStroke, offset: negOffset }
  };
});
</script>

<template>
  <main class="container">
    <div class="dashboard-page">
      
      <!-- Top Title and Filter -->
      <section class="dashboard-header flex justify-between items-center">
        <div>
          <h1 class="page-title flex items-center gap-2">
            <BarChart2 class="title-icon" :size="36" />
            감정 분석표
          </h1>
          <p class="page-subtitle">이 기록들은 당신의 마음 흐름을 비추는 거울입니다.</p>
        </div>
        
        <div class="filter-group">
          <button 
            @click="selectedFilter = '7'" 
            :class="{ active: selectedFilter === '7' }"
            class="filter-btn"
          >
            최근 7일
          </button>
          <button 
            @click="selectedFilter = '30'" 
            :class="{ active: selectedFilter === '30' }"
            class="filter-btn"
          >
            최근 30일
          </button>
          <button 
            @click="selectedFilter = 'all'" 
            :class="{ active: selectedFilter === 'all' }"
            class="filter-btn"
          >
            전체 기간
          </button>
        </div>
      </section>

      <!-- Loading State -->
      <div v-if="isLoading" class="loading-state">
        <div class="spinner"></div>
        <p>감정 데이터를 불러오는 중입니다...</p>
      </div>

      <!-- Empty State -->
      <div v-else-if="allDiaries.length === 0" class="empty-state">
        <div class="empty-icon-wrapper">
          <BookOpen :size="48" />
        </div>
        <h2>기록된 일기가 없습니다</h2>
        <p>감정 분석표를 작성하려면 먼저 오늘의 감정을 일기에 기록해 보세요.</p>
        <button class="btn btn-primary btn-lg" @click="navigateToPersonalDiary">
          첫 일기 작성하러 가기 <ArrowRight :size="18" />
        </button>
      </div>

      <!-- Main Dashboard Grid -->
      <div v-else class="dashboard-content">
        
        <!-- Summary Cards Grid -->
        <div class="stats-grid">
          
          <!-- Card 1: Total Diaries -->
          <div class="stat-card">
            <div class="card-header flex justify-between">
              <span class="card-label">분석된 일기</span>
              <BookOpen class="card-icon blue" :size="20" />
            </div>
            <div class="card-body">
              <h3 class="stat-value">{{ totalCount }}<span class="unit">개</span></h3>
              <p class="stat-desc">선택된 기간 내 총 일기 수</p>
            </div>
          </div>

          <!-- Card 2: Dominant Emotion -->
          <div class="stat-card">
            <div class="card-header flex justify-between">
              <span class="card-label">가장 빈번한 감정</span>
              <Smile class="card-icon gold" :size="20" />
            </div>
            <div class="card-body flex items-center gap-4">
              <div class="dominant-emoji-big" :style="{ backgroundColor: dominantEmotionInfo.color + '18' }">
                {{ dominantEmotionInfo.emoji }}
              </div>
              <div>
                <h3 
                  class="stat-value" 
                  :class="{ 'stat-value-long': dominantEmotionInfo.name.length > 3 }"
                  :style="{ color: dominantEmotionInfo.color }"
                >
                  {{ dominantEmotionInfo.name }}
                </h3>
                <p class="stat-desc">대표 감정 상태</p>
              </div>
            </div>
          </div>

          <!-- Card 3: Writing Streak -->
          <div class="stat-card">
            <div class="card-header flex justify-between">
              <span class="card-label">연속 작성 기록</span>
              <Flame class="card-icon orange" :size="20" />
            </div>
            <div class="card-body">
              <h3 class="stat-value text-orange">{{ streakInfo.current }}<span class="unit">일째</span></h3>
              <p class="stat-desc">최대 연속 기록: {{ streakInfo.longest }}일</p>
            </div>
          </div>

          <!-- Card 4: Doctor Interventions -->
          <div class="stat-card">
            <div class="card-header flex justify-between">
              <span class="card-label">주치의 개입 정도</span>
              <Activity class="card-icon purple" :size="20" />
            </div>
            <div class="card-body">
              <h3 class="stat-value text-purple">{{ doctorInterventionsCount }}<span class="unit">회</span></h3>
              <p class="stat-desc">처방 및 소견이 생성된 횟수</p>
            </div>
          </div>

        </div>

        <!-- Main Visual Analytics Area -->
        <div class="analytics-layout">
          
          <!-- Left: Charts & Patterns -->
          <div class="charts-column">
            
            <!-- Emotion Distribution Bar Chart -->
            <div class="visual-card">
              <h2 class="card-title flex items-center gap-2">
                <BarChart2 :size="22" class="text-primary" />
                감정 상세 분포
              </h2>
              <div class="bar-chart-container">
                <div v-for="stat in emotionStats" :key="stat.name" class="bar-item">
                  <div class="bar-info flex justify-between">
                    <span class="emo-label flex items-center gap-2">
                      <span class="emoji-indicator">{{ stat.emoji }}</span>
                      <span class="name">{{ stat.name }}</span>
                    </span>
                    <span class="count-percent font-bold">
                      {{ stat.count }}회 <span class="percent text-secondary">({{ stat.percentage }}%)</span>
                    </span>
                  </div>
                  <div class="progress-bar-bg">
                    <div 
                      class="progress-bar-fill" 
                      :style="{ width: stat.percentage + '%', backgroundColor: stat.color }"
                    ></div>
                  </div>
                </div>
              </div>
            </div>



          </div>

          <!-- Right: Pie chart and Counseling report -->
          <div class="reports-column">
            
            <!-- Donut Valence Balance -->
            <div class="visual-card">
              <h2 class="card-title flex items-center gap-2">
                <TrendingUp :size="22" class="text-primary" />
                마음 밸런스 비율
              </h2>
              
              <div class="balance-content flex items-center justify-around gap-8">
                <!-- SVG Donut Chart -->
                <div class="donut-svg-wrapper" v-if="totalCount > 0">
                  <svg width="150" height="150" viewBox="0 0 120 120">
                    <circle cx="60" cy="60" r="50" fill="transparent" stroke="#f1f5f9" stroke-width="14" />
                    <!-- Positive slice -->
                    <circle 
                      v-if="valenceRatio.positive > 0"
                      cx="60" cy="60" r="50" fill="transparent" 
                      stroke="#f43f5e" stroke-width="14" 
                      :stroke-dasharray="valencePieChart.circ" 
                      :stroke-dashoffset="valencePieChart.positive.offset" 
                      stroke-linecap="round"
                      transform="rotate(-90 60 60)"
                    />
                    <!-- Neutral slice -->
                    <circle 
                      v-if="valenceRatio.neutral > 0"
                      cx="60" cy="60" r="50" fill="transparent" 
                      stroke="#64748b" stroke-width="14" 
                      :stroke-dasharray="valencePieChart.circ" 
                      :stroke-dashoffset="valencePieChart.neutral.offset" 
                      stroke-linecap="round"
                      transform="rotate(-90 60 60)"
                    />
                    <!-- Negative slice -->
                    <circle 
                      v-if="valenceRatio.negative > 0"
                      cx="60" cy="60" r="50" fill="transparent" 
                      stroke="#3b82f6" stroke-width="14" 
                      :stroke-dasharray="valencePieChart.circ" 
                      :stroke-dashoffset="valencePieChart.negative.offset" 
                      stroke-linecap="round"
                      transform="rotate(-90 60 60)"
                    />
                    <!-- Inner Label -->
                    <text x="60" y="66" text-anchor="middle" font-weight="800" font-size="14" fill="#1e293b">
                      Balance
                    </text>
                  </svg>
                </div>

                <!-- Valence Indicators -->
                <div class="valence-legend" style="white-space: nowrap;">
                  <div class="legend-item flex items-center justify-between gap-4">
                    <span class="legend-color-dot positive"></span>
                    <span class="legend-label">긍정 (기쁨/설렘/놀람)</span>
                    <span class="legend-val font-bold">{{ valenceRatio.positive }}%</span>
                  </div>
                  <div class="legend-item flex items-center justify-between gap-4">
                    <span class="legend-color-dot neutral"></span>
                    <span class="legend-label">평범 (일상다반사)</span>
                    <span class="legend-val font-bold">{{ valenceRatio.neutral }}%</span>
                  </div>
                  <div class="legend-item flex items-center justify-between gap-4">
                    <span class="legend-color-dot negative"></span>
                    <span class="legend-label">부정 (슬픔/분노/불안 등)</span>
                    <span class="legend-val font-bold">{{ valenceRatio.negative }}%</span>
                  </div>
                </div>
              </div>
            </div>

            <!-- Weekly Rhythm Chart -->
            <div class="visual-card">
              <h2 class="card-title flex items-center gap-2">
                <CalendarDays :size="22" class="text-primary" />
                요일별 마음 주기
              </h2>
              <p class="card-subtitle">일기를 자주 기록한 요일과 그 요일의 대표 감정입니다.</p>
              
              <div class="weekly-rhythm-chart">
                <div v-for="day in weeklyRhythm" :key="day.index" class="rhythm-column">
                  <div class="rhythm-bar-wrapper">
                    <!-- Dynamic Tooltip -->
                    <div class="rhythm-tooltip" v-if="day.count > 0">
                      {{ day.count }}회 기록
                    </div>
                    <div 
                      class="rhythm-bar" 
                      :style="{ height: (day.count > 0 ? (day.heightPercent * 0.85 + 15) : 5) + '%', backgroundColor: day.color }"
                    >
                      <span class="rhythm-bar-emoji" v-if="day.count > 0">{{ day.emoji }}</span>
                    </div>
                  </div>
                  <div class="rhythm-day-label" :class="{ 'has-data': day.count > 0 }">{{ day.name }}</div>
                </div>
              </div>
            </div>

          </div>

        </div>

        <!-- Vertical Timeline Section -->
        <section class="timeline-section visual-card">
          <h2 class="card-title flex items-center gap-2">
            <Activity :size="22" class="text-primary" />
            감정 발자취 (타임라인)
          </h2>
          <p class="card-subtitle">날짜별 감정 변화와 간략한 일기 흐름을 돌아봅니다.</p>

          <div class="timeline-container">
            <div v-for="diary in [...filteredDiaries].reverse()" :key="diary.date" class="timeline-item">
              
              <!-- Left: Date and Indicator -->
              <div class="timeline-marker">
                <div class="marker-dot" :style="{ backgroundColor: emotionColors[diary.emotion] || '#e2e8f0' }">
                  {{ diary.emoji }}
                </div>
                <div class="marker-line"></div>
              </div>
              
              <!-- Right: Content Card -->
              <div class="timeline-content-card" :class="{ expanded: expandedDiaries[diary.date] }">
                <div 
                  class="timeline-card-header flex justify-between items-center clickable"
                  @click="toggleDiary(diary.date)"
                >
                  <div class="flex items-center gap-4">
                    <span class="timeline-date font-bold">{{ formatDate(diary.date) }}</span>
                    <span 
                      class="timeline-badge font-bold" 
                      :style="{ color: emotionColors[diary.emotion], backgroundColor: (emotionColors[diary.emotion] || '#64748b') + '15' }"
                    >
                      {{ diary.emotion }}
                    </span>
                  </div>
                  <div class="expand-icon-btn">
                    <ChevronDown v-if="!expandedDiaries[diary.date]" :size="18" />
                    <ChevronUp v-else :size="18" />
                  </div>
                </div>
                
                <div class="timeline-card-body" v-if="expandedDiaries[diary.date]">
                  <p class="diary-full-text">{{ diary.diary }}</p>
                </div>
                <div class="timeline-card-preview" v-else>
                  <p class="diary-preview-text">{{ diary.diary.length > 80 ? diary.diary.slice(0, 80) + '...' : diary.diary }}</p>
                </div>
              </div>

            </div>
          </div>
        </section>

      </div>
    </div>
  </main>
</template>

<style scoped>
.dashboard-page {
  padding: 2rem 0 6rem;
  background-color: transparent;
  min-height: calc(100vh - 120px);
}

.dashboard-header {
  margin-bottom: 2.5rem;
}

.page-title {
  font-size: 2.25rem;
  font-weight: 800;
  color: var(--text-primary);
  margin-bottom: 0.5rem;
  letter-spacing: -0.02em;
}

.title-icon {
  color: var(--primary);
}

.page-subtitle {
  color: var(--text-secondary);
  font-size: 1rem;
}

/* Filter Group */
.filter-group {
  display: flex;
  background-color: var(--white);
  border: 1px solid var(--border-color);
  padding: 0.25rem;
  border-radius: 9999px;
  box-shadow: var(--shadow-sm);
}

.filter-btn {
  padding: 0.5rem 1.25rem;
  font-size: 0.9rem;
  font-weight: 600;
  border-radius: 9999px;
  color: var(--text-secondary);
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
}

.filter-btn:hover {
  color: var(--text-primary);
}

.filter-btn.active {
  background-color: var(--primary);
  color: var(--white);
  box-shadow: 0 4px 10px rgba(59, 130, 246, 0.25);
}

/* Loading state */
.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 6rem 0;
  color: var(--text-secondary);
}

.spinner {
  width: 48px;
  height: 48px;
  border: 4px solid var(--border-color);
  border-top-color: var(--primary);
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 1.5rem;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* Empty state */
.empty-state {
  text-align: center;
  background-color: var(--white);
  border-radius: 2rem;
  padding: 5rem 3rem;
  box-shadow: var(--shadow-lg);
  max-width: 600px;
  margin: 2rem auto;
  border: 1px solid var(--border-color);
}

.empty-icon-wrapper {
  width: 96px;
  height: 96px;
  border-radius: 50%;
  background-color: var(--primary-light);
  color: var(--primary);
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 2rem;
}

.empty-state h2 {
  font-size: 1.75rem;
  font-weight: 800;
  margin-bottom: 1rem;
  color: var(--text-primary);
}

.empty-state p {
  color: var(--text-secondary);
  font-size: 1.05rem;
  margin-bottom: 2.5rem;
  line-height: 1.6;
}

.btn-lg {
  padding: 1rem 2rem;
  font-size: 1.1rem;
}

/* Dashboard Content Grid */
.dashboard-content {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

/* Stats Cards */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 1.5rem;
}

.stat-card {
  background-color: var(--white);
  border-radius: 1.5rem;
  padding: 1.5rem 1.75rem;
  border: 1px solid rgba(0, 0, 0, 0.05);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.02);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  overflow: hidden;
  position: relative;
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 25px rgba(0, 0, 0, 0.05);
  border-color: rgba(59, 130, 246, 0.15);
}

.card-label {
  font-size: 0.9rem;
  font-weight: 600;
  color: var(--text-secondary);
}

.card-icon {
  padding: 0.4rem;
  border-radius: 0.75rem;
}

.card-icon.blue { background-color: #eff6ff; color: #3b82f6; }
.card-icon.gold { background-color: #fef9c3; color: #eab308; }
.card-icon.orange { background-color: #fff7ed; color: #f97316; }
.card-icon.purple { background-color: #f5f3ff; color: #8b5cf6; }

.stat-value {
  font-size: 2.25rem;
  font-weight: 800;
  color: var(--text-primary);
  margin-top: 0.75rem;
  letter-spacing: -0.03em;
  display: flex;
  align-items: baseline;
  white-space: nowrap;
}

.stat-value.stat-value-long {
  font-size: 1.5rem;
}

.stat-value .unit {
  font-size: 1.1rem;
  font-weight: 700;
  color: var(--text-secondary);
  margin-left: 0.25rem;
}

.stat-desc {
  font-size: 0.85rem;
  color: var(--text-light);
  margin-top: 0.25rem;
}

.dominant-emoji-big {
  width: 56px;
  height: 56px;
  border-radius: 1rem;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 2rem;
  margin-top: 0.5rem;
}

.text-orange { color: #f97316; }
.text-purple { color: #8b5cf6; }

/* Visual Cards */
.visual-card {
  background-color: var(--white);
  border-radius: 1.75rem;
  padding: 2rem;
  border: 1px solid rgba(0, 0, 0, 0.04);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.02);
}

.card-title {
  font-size: 1.3rem;
  font-weight: 800;
  color: var(--text-primary);
  margin-bottom: 0.5rem;
  letter-spacing: -0.01em;
}

.card-subtitle {
  font-size: 0.9rem;
  color: var(--text-secondary);
  margin-bottom: 1.5rem;
}

/* Analytics Layout */
.analytics-layout {
  display: grid;
  grid-template-columns: 1.2fr 1fr;
  gap: 2rem;
}

.charts-column, .reports-column {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

/* Bar Chart styles */
.bar-chart-container {
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
  margin-top: 1rem;
}

.bar-item {
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
}

.bar-info {
  font-size: 0.95rem;
}

.emo-label {
  font-weight: 600;
}

.emoji-indicator {
  font-size: 1.2rem;
}

.progress-bar-bg {
  height: 10px;
  background-color: #f1f5f9;
  border-radius: 9999px;
  overflow: hidden;
  position: relative;
}

.progress-bar-fill {
  height: 100%;
  border-radius: 9999px;
  transition: width 1s cubic-bezier(0.4, 0, 0.2, 1);
}

/* Weekly Rhythm Column Chart */
.weekly-rhythm-chart {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 0.75rem;
  height: 180px;
  align-items: flex-end;
  margin-top: 1.5rem;
}

.rhythm-column {
  display: flex;
  flex-direction: column;
  align-items: center;
  height: 100%;
  justify-content: flex-end;
}

.rhythm-bar-wrapper {
  position: relative;
  width: 100%;
  height: 80%;
  display: flex;
  align-items: flex-end;
  justify-content: center;
}

.rhythm-bar {
  width: 80%;
  max-width: 32px;
  border-radius: 0.75rem 0.75rem 0 0;
  display: flex;
  align-items: flex-start;
  justify-content: center;
  padding-top: 4px;
  transition: all 0.5s ease;
  position: relative;
  cursor: pointer;
}

.rhythm-bar:hover {
  transform: scaleY(1.05);
}

.rhythm-bar-emoji {
  font-size: 0.9rem;
  background-color: var(--white);
  border-radius: 50%;
  width: 18px;
  height: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: var(--shadow-sm);
  position: absolute;
  top: -8px;
}

.rhythm-day-label {
  font-size: 0.85rem;
  font-weight: 700;
  color: var(--text-light);
  margin-top: 0.5rem;
}

.rhythm-day-label.has-data {
  color: var(--text-primary);
}

/* Donut Chart legend */
.valence-legend {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  flex-grow: 1;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  justify-content: space-between;
  width: 100%;
}

.legend-color-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  flex-shrink: 0;
}

.legend-color-dot.positive { background-color: #f43f5e; }
.legend-color-dot.neutral { background-color: #64748b; }
.legend-color-dot.negative { background-color: #3b82f6; }

.legend-label {
  font-size: 0.85rem;
  color: var(--text-secondary);
  margin-right: auto;
  white-space: nowrap;
}

.legend-val {
  font-size: 0.9rem;
  font-weight: 700;
  flex-shrink: 0;
}

/* Advisor Card */
.insight-advisor-card {
  background: linear-gradient(135deg, #ffffff 0%, #eff6ff 100%);
  border: 1px solid rgba(59, 130, 246, 0.1);
  position: relative;
  overflow: hidden;
}

.insight-advisor-card::before {
  content: '';
  position: absolute;
  top: -20px;
  left: -20px;
  width: 100px;
  height: 100px;
  background: radial-gradient(circle, rgba(59, 130, 246, 0.06) 0%, rgba(255, 255, 255, 0) 70%);
  border-radius: 50%;
}

.bot-avatar {
  font-size: 2.25rem;
  background-color: var(--white);
  border: 1px solid rgba(59, 130, 246, 0.15);
  border-radius: 1.25rem;
  width: 56px;
  height: 56px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: var(--shadow-md);
}

.advisor-title {
  font-size: 1.15rem;
  font-weight: 800;
  color: #1e3a8a;
  margin-bottom: 0.1rem;
}

.advisor-subtitle {
  font-size: 0.8rem;
  color: var(--text-secondary);
}

.advisor-body {
  margin-top: 1.5rem;
  background-color: rgba(255, 255, 255, 0.7);
  border-radius: 1rem;
  padding: 1.25rem;
  border: 1px solid rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(10px);
}

.advisor-text {
  font-size: 0.95rem;
  line-height: 1.7;
  color: #1e293b;
  font-weight: 500;
  white-space: pre-line;
}

/* Timeline section */
.timeline-section {
  width: 100%;
}

.timeline-container {
  display: flex;
  flex-direction: column;
  position: relative;
  margin-top: 2rem;
  padding-left: 1.5rem;
}

.timeline-item {
  display: flex;
  position: relative;
  padding-bottom: 2rem;
  gap: 2rem;
}

.timeline-item:last-child {
  padding-bottom: 0;
}

.timeline-item:last-child .marker-line {
  display: none;
}

.timeline-marker {
  display: flex;
  flex-direction: column;
  align-items: center;
  flex-shrink: 0;
  position: relative;
}

.marker-dot {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.25rem;
  z-index: 2;
  box-shadow: var(--shadow-sm);
  border: 2px solid var(--white);
  transition: transform 0.2s ease;
}

.timeline-item:hover .marker-dot {
  transform: scale(1.1);
}

.marker-line {
  width: 2px;
  background-color: var(--border-color);
  flex-grow: 1;
  position: absolute;
  top: 40px;
  bottom: -20px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 1;
}

.timeline-content-card {
  background-color: #f8fafc;
  border-radius: 1.25rem;
  border: 1px solid var(--border-color);
  flex-grow: 1;
  padding: 1.25rem 1.5rem;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.timeline-content-card:hover {
  background-color: var(--white);
  border-color: var(--primary-light);
  box-shadow: var(--shadow-md);
  transform: translateX(4px);
}

.timeline-content-card.expanded {
  background-color: var(--white);
  border-color: var(--primary-light);
  box-shadow: var(--shadow-md);
}

.timeline-date {
  font-size: 1rem;
  color: var(--text-primary);
}

.timeline-badge {
  font-size: 0.8rem;
  padding: 0.25rem 0.75rem;
  border-radius: 9999px;
}

.expand-icon-btn {
  color: var(--text-light);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  border-radius: 50%;
  transition: background-color 0.2s ease;
}

.timeline-content-card:hover .expand-icon-btn {
  background-color: #f1f5f9;
  color: var(--text-primary);
}

.timeline-card-preview {
  margin-top: 0.75rem;
}

.diary-preview-text {
  font-size: 0.95rem;
  color: var(--text-secondary);
  margin: 0;
  line-height: 1.5;
}

.timeline-card-body {
  margin-top: 1rem;
  padding-top: 1rem;
  border-top: 1px dashed var(--border-color);
  animation: slideDown 0.25s cubic-bezier(0.4, 0, 0.2, 1);
}

@keyframes slideDown {
  from { opacity: 0; transform: translateY(-5px); }
  to { opacity: 1; transform: translateY(0); }
}

.diary-full-text {
  font-size: 0.95rem;
  color: var(--text-primary);
  line-height: 1.6;
  white-space: pre-wrap;
  margin: 0;
}

.clickable {
  cursor: pointer;
}

/* Tooltip animation on hover */
.rhythm-tooltip {
  position: absolute;
  bottom: 105%;
  background-color: var(--text-primary);
  color: var(--white);
  font-size: 0.75rem;
  font-weight: 600;
  padding: 0.3rem 0.6rem;
  border-radius: 0.5rem;
  white-space: nowrap;
  opacity: 0;
  pointer-events: none;
  transform: translateY(4px);
  transition: all 0.2s ease;
  z-index: 10;
  box-shadow: var(--shadow-sm);
}

.rhythm-tooltip::before {
  content: '';
  position: absolute;
  top: 100%;
  left: 50%;
  transform: translateX(-50%);
  border-width: 4px;
  border-style: solid;
  border-color: var(--text-primary) transparent transparent transparent;
}

.rhythm-bar-wrapper:hover .rhythm-tooltip {
  opacity: 1;
  transform: translateY(0);
}

/* Responsive grid layout */
@media (max-width: 1024px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .analytics-layout {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 640px) {
  .stats-grid {
    grid-template-columns: 1fr;
  }
  
  .dashboard-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 1.5rem;
  }
  
  .filter-group {
    width: 100%;
    justify-content: space-between;
  }
  
  .filter-btn {
    flex: 1;
    text-align: center;
  }
}
</style>
