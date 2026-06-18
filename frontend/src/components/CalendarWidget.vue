<script setup>
import { ref, onMounted } from 'vue';
import { ChevronLeft, ChevronRight, BarChart2 } from 'lucide-vue-next';
import { authState } from '../lib/authClient';

const userName = ref('사용자');

onMounted(() => {
  if (authState.user?.name) {
    userName.value = authState.user.name;
  }
});
</script>

<template>
  <div class="calendar-widget">
    <div class="calendar-header">
      <div>
        <h3 class="calendar-title">{{ userName }}님의 기록</h3>
        <p class="calendar-month">2023년 10월</p>
      </div>
      <div class="calendar-nav">
        <button class="nav-btn"><ChevronLeft :size="16" /></button>
        <button class="nav-btn"><ChevronRight :size="16" /></button>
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
      
      <!-- Empties for previous month -->
      <div class="day prev-month" v-for="d in [28, 29, 30]" :key="'prev'+d">
        <span class="day-number">{{ d }}</span>
        <div class="emoji-space"></div>
      </div>
      
      <!-- Dates -->
      <div class="day" v-for="d in 18" :key="'curr'+d">
        <span class="day-number">{{ d }}</span>
        <div class="emoji-space"></div>
      </div>
    </div>
    
    <div class="calendar-footer">
      <div class="avatars">
        <div class="avatar avatar-1">
          <svg viewBox="0 0 24 24" fill="none" class="avatar-svg"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>
        </div>
        <div class="avatar avatar-2">
          <svg viewBox="0 0 24 24" fill="none" class="avatar-svg"><circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/><path d="M8 14s1.5 2 4 2 4-2 4-2" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><line x1="9" y1="9" x2="9.01" y2="9" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><line x1="15" y1="9" x2="15.01" y2="9" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
        </div>
      </div>
      <span class="social-text">오늘 12명의 친구가 일기를 기록했어요</span>
      <div class="chart-icon">
        <BarChart2 :size="18" />
      </div>
    </div>
  </div>
</template>

<style scoped>
.calendar-widget {
  background: var(--card-bg);
  border-radius: 1.5rem;
  padding: 2rem;
  box-shadow: 0 20px 40px -10px rgba(0, 0, 0, 0.08);
  width: 100%;
  max-width: 480px;
}

.calendar-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 1.5rem;
}

.calendar-title {
  font-size: 1.35rem;
  font-weight: 700;
  margin-bottom: 0.25rem;
  color: var(--text-primary);
}

.calendar-month {
  color: var(--text-secondary);
  font-size: 0.9rem;
  font-weight: 500;
}

.calendar-nav {
  display: flex;
  gap: 0.5rem;
}

.nav-btn {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--text-secondary);
  background: transparent;
}

.nav-btn:hover {
  background: var(--bg-color);
  color: var(--text-primary);
}

.calendar-grid {
  display: grid;
  grid-template-columns: repeat(7, minmax(0, 1fr));
  gap: 0.5rem;
  text-align: center;
  margin-bottom: 2rem;
}

.weekday {
  font-size: 0.75rem;
  font-weight: 700;
  color: var(--text-light);
  margin-bottom: 1rem;
}

.day {
  aspect-ratio: 0.85;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: flex-start;
  padding-top: 15%;
  font-size: 0.9rem;
  font-weight: 600;
  border-radius: 0.75rem;
  color: var(--text-primary);
  border: 1px solid transparent;
  position: relative;
}

.day-number {
  font-weight: 600;
}

.emoji-space {
  margin-top: auto;
  margin-bottom: 10%;
  min-height: 1.25rem;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.1rem;
}

.day:hover:not(.active) {
  background: var(--bg-color);
  cursor: pointer;
}

.prev-month {
  color: var(--border-color);
}

.day.has-data {
  background: var(--primary-light);
  border-radius: 1rem;
}

.day.active {
  background: var(--primary);
  color: white;
  border-radius: 1rem;
  box-shadow: 0 4px 10px rgba(59, 130, 246, 0.3);
}



.calendar-footer {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding-top: 1.5rem;
  border-top: 1px solid var(--bg-color);
}

.avatars {
  display: flex;
}

.avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  border: 2px solid white;
  background-color: #64748b;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.avatar-1 { background-color: #94a3b8; z-index: 2; }
.avatar-2 { background-color: #64748b; margin-left: -12px; z-index: 1; }

.avatar-svg {
  width: 16px;
  height: 16px;
}

.social-text {
  font-size: 0.8rem;
  color: var(--text-secondary);
  font-weight: 600;
  flex: 1;
}

.chart-icon {
  color: var(--primary);
  background: var(--primary-light);
  width: 32px;
  height: 32px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
}
</style>
