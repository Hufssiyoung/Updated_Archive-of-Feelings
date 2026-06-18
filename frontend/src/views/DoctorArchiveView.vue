<template>
  <div class="archive-container">
    <div class="archive-header">
      <h1 class="page-title">감정 진단 보관함</h1>
      <p class="subtitle">AI가 진단한 당신의 소중한 감정 진단들이 보관되어 있습니다. <br>AI 의사의 처방을 통해 내면의 성장을 확인하고 조언을 잘 수행하고 있는지 판단해보세요.</p>
    </div>

    <div class="controls-section">
      <div class="filter-tabs">
        <button 
          v-for="filter in filters" 
          :key="filter"
          @click="currentFilter = filter"
          :class="['filter-tab', { active: currentFilter === filter }]"
        >
          {{ filter }}
        </button>
      </div>
    </div>

    <div v-if="loading" class="loading-state">
      기록을 불러오는 중입니다...
    </div>
    
    <div v-else-if="filteredRecords.length === 0" class="empty-state">
      보관된 감정 기록이 없습니다.
    </div>

    <div v-else class="cards-grid">
      <div v-for="record in filteredRecords" :key="record.date" class="volume-card">
        <div class="card-header">
          <div class="volume-info">
            <div class="volume-header-row">
              <span class="score-label" v-if="record.score !== undefined && record.score !== null">부정적 점수 : {{ (record.score * 100).toFixed(2) }}</span>
            </div>
            <h2 class="date-title">{{ record.date }}</h2>
          </div>
          <div class="icon-wrapper">
            <span class="emoji-icon">{{ record.emoji }}</span>
          </div>
        </div>
        
        <div class="card-content">
          <div class="expandable-section">
            <div class="section-header" @click="toggleSection(record, 'empathy')">
              <span class="section-title text-primary">공감 메시지</span>
              <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" :class="{'rotate-180': record.showEmpathy}" class="lucide lucide-chevron-down transition-transform"><path d="m6 9 6 6 6-6"/></svg>
            </div>
            <div v-if="record.showEmpathy" class="section-body" v-html="renderMarkdown(record.empathy_message)"></div>
          </div>
          
          <div class="expandable-section">
            <div class="section-header" @click="toggleSection(record, 'advice')">
              <span class="section-title text-primary">처방 (조언)</span>
              <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" :class="{'rotate-180': record.showAdvice}" class="lucide lucide-chevron-down transition-transform"><path d="m6 9 6 6 6-6"/></svg>
            </div>
            <div v-if="record.showAdvice" class="section-body" v-html="renderMarkdown(record.advice_message)"></div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue';
import { authClient, authState } from '../lib/authClient';

const records = ref([]);
const loading = ref(true);
const filters = ['전체 기록', '분노', '슬픔', '두려움', '불쾌함'];
const currentFilter = ref('전체 기록');

const fetchRecords = async () => {
  if (!authState.user) return;
  
  loading.value = true;
  try {
    const response = await fetch(`/api/diary/${authState.user.id}/doctor/archive`);
    if (response.ok) {
      const data = await response.json();
      records.value = data.records.map(r => ({
        ...r,
        showEmpathy: false,
        showAdvice: false
      }));
    }
  } catch (error) {
    console.error("Failed to fetch doctor archive:", error);
  } finally {
    loading.value = false;
  }
};

onMounted(() => {
  if (authState.user) {
    fetchRecords();
  }
});

const toggleSection = (record, section) => {
  if (section === 'empathy') {
    record.showEmpathy = !record.showEmpathy;
  } else if (section === 'advice') {
    record.showAdvice = !record.showAdvice;
  }
};

const filteredRecords = computed(() => {
  if (currentFilter.value === '전체 기록') {
    return records.value;
  }
  return records.value.filter(r => r.dominant_emotion === currentFilter.value);
});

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
</script>

<style scoped>
.archive-container {
  max-width: 1400px;
  margin: 0 auto;
  padding: 4rem 2rem;
}

.archive-header {
  margin-bottom: 3rem;
}

.page-title {
  font-size: 2rem;
  font-weight: 800;
  color: #1a202c;
  margin-bottom: 0.5rem;
}

.subtitle {
  color: #718096;
  font-size: 1rem;
}

.controls-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}

.filter-tabs {
  display: flex;
  gap: 0.5rem;
}

.filter-tab {
  padding: 0.5rem 1.25rem;
  border-radius: 9999px;
  font-size: 0.9rem;
  font-weight: 600;
  color: #4a5568;
  background-color: #f7fafc;
  border: 1px solid transparent;
  cursor: pointer;
  transition: all 0.2s;
}

.filter-tab:hover {
  background-color: #edf2f7;
}

.filter-tab.active {
  background-color: #0056b3;
  color: white;
}

.sort-dropdown {
  display: flex;
  align-items: center;
  gap: 0.25rem;
  font-size: 0.9rem;
  color: #718096;
  cursor: pointer;
}

.loading-state, .empty-state {
  text-align: center;
  padding: 4rem;
  color: #718096;
  background: white;
  border-radius: 12px;
  border: 1px solid #edf2f7;
}

.cards-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(400px, 1fr));
  gap: 1.5rem;
  align-items: start;
}

.volume-card {
  background-color: white;
  border-radius: 12px;
  border: 1px solid #edf2f7;
  padding: 2rem;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.02);
  display: flex;
  flex-direction: column;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 2rem;
}

.volume-header-row {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.volume-label {
  font-size: 0.8rem;
  font-weight: 600;
  color: #a0aec0;
  letter-spacing: 0.05em;
}

.score-label {
  font-size: 0.75rem;
  font-weight: 500;
  color: #e53e3e;
  background-color: #fff5f5;
  padding: 0.1rem 0.4rem;
  border-radius: 4px;
}

.date-title {
  font-size: 1.75rem;
  font-weight: 700;
  color: #1a202c;
  margin-top: 0.25rem;
}

.icon-wrapper {
  width: 44px;
  height: 44px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #f7fafc;
  border: 1px solid #edf2f7;
}

.emoji-icon {
  font-size: 1.5rem;
}

.card-content {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  flex: 1;
}

.expandable-section {
  border: 1px solid #edf2f7;
  border-radius: 8px;
  overflow: hidden;
  transition: all 0.2s;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem;
  cursor: pointer;
  background-color: white;
}

.section-header:hover {
  background-color: #f7fafc;
}

.section-title {
  font-size: 0.9rem;
  font-weight: 600;
  color: #3182ce;
}

.section-header svg {
  color: #a0aec0;
  transition: transform 0.3s ease;
}

.rotate-180 {
  transform: rotate(180deg);
}

.section-body {
  padding: 1.25rem 1rem;
  font-size: 0.95rem;
  color: #4a5568;
  line-height: 1.7;
  border-top: 1px solid #edf2f7;
  background-color: #f8fafc;
}

.section-body :deep(p) {
  margin: 0 0 1rem;
}
.section-body :deep(p:last-child) {
  margin-bottom: 0;
}
.section-body :deep(strong) {
  font-weight: 700;
  color: #2d3748;
}
.section-body :deep(ol) {
  padding-left: 1.2rem;
  margin: 0 0 1rem;
}
.section-body :deep(li) {
  margin-bottom: 0.5rem;
}
.section-body :deep(li:last-child) {
  margin-bottom: 0;
}
</style>
