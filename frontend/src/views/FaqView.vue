<script setup>
import { ref, computed, onMounted } from 'vue';
import { useRoute } from 'vue-router';
import { Search, ChevronDown, ChevronUp, Lock, CreditCard, PenTool, Cpu } from 'lucide-vue-next';
import faqDataRaw from '../../../document/FAQ.json';

const faqData = faqDataRaw.map(faq => ({
  ...faq,
  question: faq.question.replace(/\s*\[cite: \d+\]/g, ''),
  answer: faq.answer.replace(/\s*\[cite: \d+\]/g, '')
}));

const route = useRoute();
const searchQuery = ref('');
const activeCategory = ref(null);
const activeFaq = ref(null);

onMounted(() => {
  if (route.query.search) {
    searchQuery.value = String(route.query.search);
  }
  if (route.query.category) {
    activeCategory.value = String(route.query.category);
  }
});

const categories = [
  { id: '계정 및 보안', icon: Lock, en: 'Security', ko: '계정 및 보안' },
  { id: '결제 및 플랜', icon: CreditCard, en: 'Billing', ko: '결제 및 플랜' },
  { id: '다이어리 작성', icon: PenTool, en: 'Writing', ko: '다이어리 작성' },
  { id: '기억 탐험 기술', icon: Cpu, en: 'AI Tech', ko: '기억 탐험 기술' }
];

const filteredFaqs = computed(() => {
  return faqData.filter(faq => {
    const matchesCategory = activeCategory.value ? faq.category === activeCategory.value : true;
    const matchesSearch = faq.question.toLowerCase().includes(searchQuery.value.toLowerCase()) || 
                          faq.answer.toLowerCase().includes(searchQuery.value.toLowerCase());
    return matchesCategory && matchesSearch;
  });
});

const toggleCategory = (categoryId) => {
  if (activeCategory.value === categoryId) {
    activeCategory.value = null;
  } else {
    activeCategory.value = categoryId;
  }
  activeFaq.value = null; // Reset open accordion
};

const toggleFaq = (index) => {
  activeFaq.value = activeFaq.value === index ? null : index;
};
</script>

<template>
  <main class="faq-page">
    <section class="faq-header-section">
      <h1 class="page-title">무엇을 도와드릴까요?</h1>
      <p class="page-subtitle">자주 묻는 질문들을 확인해보세요.</p>
      
      <div class="search-container">
        <Search class="search-icon" :size="20" />
        <input 
          v-model="searchQuery" 
          type="text" 
          class="search-input" 
          placeholder="검색어를 입력하세요..."
        />
      </div>
    </section>

    <section class="categories-section">
      <div class="categories-grid">
        <div 
          v-for="cat in categories" 
          :key="cat.id" 
          class="category-card"
          :class="{ active: activeCategory === cat.id }"
          @click="toggleCategory(cat.id)"
        >
          <div class="icon-wrapper">
            <component :is="cat.icon" :size="24" />
          </div>
          <div class="category-text">
            <span class="cat-en">{{ cat.en }}</span>
            <span class="cat-ko">{{ cat.ko }}</span>
          </div>
        </div>
      </div>
    </section>

    <section class="faq-list-section">
      <div class="faq-container">
        <div class="faq-list-header">
          <h2 class="section-title">자주 묻는 질문(FAQ)</h2>
        </div>
        
        <div v-if="filteredFaqs.length === 0" class="no-results">
          검색 결과가 없습니다.
        </div>
        
        <div v-else class="faq-list">
          <div 
            v-for="(faq, index) in filteredFaqs" 
            :key="index"
            class="faq-item"
            :class="{ active: activeFaq === index }"
            @click="toggleFaq(index)"
          >
            <div class="faq-question">
              <span>{{ faq.question }}</span>
              <ChevronUp v-if="activeFaq === index" :size="20" class="faq-icon" />
              <ChevronDown v-else :size="20" class="faq-icon" />
            </div>
            <div class="faq-answer" v-if="activeFaq === index">
              <p>{{ faq.answer }}</p>
            </div>
          </div>
        </div>
      </div>
    </section>
  </main>
</template>

<style scoped>
.faq-page {
  padding: 4rem 2rem 6rem;
  background-color: #fafafa;
  min-height: calc(100vh - 80px);
}

.faq-header-section {
  text-align: center;
  margin-bottom: 4rem;
}

.page-title {
  font-size: 2.5rem;
  font-weight: 800;
  color: #1e3a8a; /* Dark blue from the image */
  margin-bottom: 1rem;
}

.page-subtitle {
  font-size: 1.1rem;
  color: var(--text-secondary);
  margin-bottom: 2.5rem;
}

.search-container {
  max-width: 600px;
  margin: 0 auto;
  position: relative;
}

.search-icon {
  position: absolute;
  left: 1.5rem;
  top: 50%;
  transform: translateY(-50%);
  color: var(--text-secondary);
}

.search-input {
  width: 100%;
  padding: 1.2rem 1.5rem 1.2rem 3.5rem;
  font-size: 1rem;
  border: 1px solid var(--border-color);
  border-radius: 12px;
  background: white;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
  box-sizing: border-box;
  font-family: inherit;
}

.search-input:focus {
  outline: none;
  border-color: var(--primary);
  box-shadow: 0 0 0 3px var(--primary-light);
}

.categories-section {
  max-width: 1000px;
  margin: 0 auto 4rem;
}

.categories-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 1.5rem;
}

.category-card {
  background: white;
  border-radius: 16px;
  padding: 2rem 1.5rem;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  cursor: pointer;
  border: 2px solid transparent;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.03);
  transition: all 0.2s ease;
}

.category-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.05);
}

.category-card.active {
  border-color: var(--primary);
  background-color: var(--primary-light);
}

.icon-wrapper {
  width: 56px;
  height: 56px;
  border-radius: 50%;
  background-color: #eff6ff; /* Light blue */
  color: #3b82f6;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 1.2rem;
}

.category-card.active .icon-wrapper {
  background-color: white;
}

.category-text {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.cat-en {
  font-size: 0.8rem;
  font-weight: 700;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.cat-ko {
  font-size: 1.05rem;
  font-weight: 700;
  color: var(--text-primary);
}

.category-card.active .cat-ko {
  color: var(--primary);
}

.faq-list-section {
  max-width: 1000px;
  margin: 0 auto;
}

.faq-container {
  width: 100%;
}

.faq-list-header {
  margin-bottom: 2rem;
}

.section-title {
  font-size: 1.8rem;
  font-weight: 800;
  color: var(--text-primary);
  margin: 0;
}

.no-results {
  text-align: center;
  padding: 4rem;
  background: white;
  border-radius: 12px;
  color: var(--text-secondary);
  font-size: 1.1rem;
}

.faq-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.faq-item {
  background: white;
  border: 1px solid rgba(0, 0, 0, 0.05);
  border-radius: 12px;
  overflow: hidden;
  transition: all 0.2s ease;
  cursor: pointer;
}

.faq-item:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

.faq-item.active {
  border-color: var(--primary-light);
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.08);
}

.faq-question {
  padding: 1.5rem 2rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 600;
  font-size: 1.1rem;
  color: var(--text-primary);
}

.faq-icon {
  color: #3b82f6; /* Blue chevron */
  flex-shrink: 0;
}

.faq-answer {
  padding: 0 2rem 1.5rem;
  color: var(--text-secondary);
  font-size: 1rem;
  line-height: 1.6;
}

.faq-answer p {
  margin: 0;
}

@media (max-width: 768px) {
  .categories-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .page-title {
    font-size: 2rem;
  }
}
</style>
