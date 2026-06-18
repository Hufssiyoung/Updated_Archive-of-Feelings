<script setup>
import { useRouter } from 'vue-router';
import { ref } from 'vue';
import FeatureCard from '../components/FeatureCard.vue';
import EmotionLibraryVisual from '../components/EmotionLibraryVisual.vue';
import { ArrowRight, Bot, ChevronDown, ChevronUp } from 'lucide-vue-next';
import faqData from '../../../document/FAQ.json';

const router = useRouter();

const faqs = ref(faqData.slice(0, 4).map(faq => ({
  ...faq,
  question: faq.question.replace(/\s*\[cite: \d+\]/g, ''),
  answer: faq.answer.replace(/\s*\[cite: \d+\]/g, '')
})));
const activeFaq = ref(null);

const toggleFaq = (index) => {
  activeFaq.value = activeFaq.value === index ? null : index;
};

const features = [
  {
    iconName: 'Smile',
    title: '감정 분석',
    description: 'AI 분석을 통해 시간의 흐름에 따른 감정 변화를 한눈에 확인하세요.'
  },
  {
    iconName: 'Stethoscope',
    title: '감정 주치의',
    description: '당신의 감정을 이해하고, 더 나은 내일을 위한 조언을 얻으세요.'
  },
  {
    iconName: 'Compass',
    title: '기억 탐험가',
    description: '과거의 나를 만나고, 지나간 시간 속에서 나를 발견하세요.'
  }
];

const navigateToReflection = () => {
  router.push('/personal_diary');
};
</script>

<template>
  <main class="container">
    <section class="hero-section">
      <div class="hero-content">
        <div class="badge">당신만의 진정한 안식처 : YOUR PERSONAL MENTAL SANCTUARY</div>
        <h1 class="hero-title">
          모든 생각 속에서<br />
          <span class="text-primary">안정을 찾다</span>
        </h1>
        <p class="hero-subtitle">
          내면의 평화를 돕는 나만의 작은 공간에서 감정을 기록하고 자신을 돌아보세요.
        </p>
        <button class="btn btn-primary btn-lg" @click="navigateToReflection">
          여정 시작하기 <ArrowRight :size="18" />
        </button>
        
        <div class="floating-chat">
          <div class="chat-icon">
            <Bot :size="32" stroke-width="2" />
          </div>
          <div class="chat-bubble">
            <p>"안녕하세요! 오늘 당신의 하루는 어떠셨나요?"</p>
          </div>
        </div>
      </div>
      
      <div class="hero-visual">
        <EmotionLibraryVisual />
      </div>
    </section>
    
    <section class="features-section">
      <div class="features-grid">
        <FeatureCard 
          v-for="(feature, index) in features" 
          :key="index"
          :icon-name="feature.iconName"
          :title="feature.title"
          :description="feature.description"
        />
      </div>
    </section>
    
    <section class="faq-section">
      <div class="faq-container">
        <div class="faq-header">
          <h2 class="section-title">자주 묻는 질문(FAQ)</h2>
          <router-link to="/faq" class="view-all-link">전체보기 &gt;</router-link>
        </div>
        <div class="faq-list">
          <div 
            v-for="(faq, index) in faqs" 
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
.hero-section {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 4rem;
  align-items: center;
  padding: 4rem 0 6rem;
}

.hero-content {
  position: relative;
  max-width: 600px;
}

.badge {
  display: inline-block;
  background-color: var(--primary-light);
  color: var(--primary);
  padding: 0.5rem 1rem;
  border-radius: 9999px;
  font-size: 0.75rem;
  font-weight: 700;
  letter-spacing: 0.05em;
  margin-bottom: 2rem;
  text-transform: uppercase;
}

.hero-title {
  font-weight: 800;
  color: var(--text-primary);
}

.hero-subtitle {
  font-size: 1.15rem;
  color: var(--text-secondary);
  margin-bottom: 2.5rem;
  line-height: 1.6;
  max-width: 90%;
}

.btn-lg {
  padding: 1rem 2rem;
  font-size: 1.1rem;
}

.floating-chat {
  margin-top: 4rem;
  display: flex;
  align-items: center;
  gap: 1.5rem;
}

.chat-icon {
  background: white;
  color: var(--primary);
  width: 64px;
  height: 64px;
  border-radius: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.1);
  flex-shrink: 0;
}

.chat-bubble {
  background: white;
  padding: 1.25rem 1.5rem;
  border-radius: 0 20px 20px 20px;
  box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.05);
  position: relative;
}

.chat-bubble::before {
  content: '';
  position: absolute;
  left: -10px;
  top: 0;
  border-width: 0 15px 15px 0;
  border-style: solid;
  border-color: transparent white transparent transparent;
}

.chat-bubble p {
  margin: 0;
  font-style: italic;
  color: var(--text-primary);
  font-weight: 500;
  font-size: 0.95rem;
}

.hero-visual {
  display: flex;
  justify-content: flex-end;
  position: relative;
}

.hero-visual::before {
  content: '';
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 120%;
  height: 120%;
  background: radial-gradient(circle, rgba(59,130,246,0.08) 0%, rgba(255,255,255,0) 70%);
  z-index: -1;
}

.features-section {
  padding: 2rem 0 4rem;
}

.features-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 2rem;
}

.faq-section {
  padding: 4rem 0 6rem;
}

.faq-container {
  max-width: 800px;
  margin: 0 auto;
}

.faq-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  margin-bottom: 2rem;
}

.section-title {
  font-size: 1.8rem;
  font-weight: 800;
  color: var(--text-primary);
  margin: 0;
}

.view-all-link {
  color: var(--primary);
  font-weight: 600;
  text-decoration: none;
  font-size: 0.95rem;
}

.view-all-link:hover {
  text-decoration: underline;
}

.faq-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.faq-item {
  background: white;
  border: 1px solid rgba(0, 0, 0, 0.08);
  border-radius: 12px;
  overflow: hidden;
  transition: all 0.2s ease;
  cursor: pointer;
}

.faq-item:hover {
  border-color: var(--primary-light);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

.faq-item.active {
  border-color: var(--primary);
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.1);
}

.faq-question {
  padding: 1.5rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 700;
  font-size: 1.1rem;
  color: var(--text-primary);
}

.faq-icon {
  color: var(--text-secondary);
  flex-shrink: 0;
}

.faq-item.active .faq-icon {
  color: var(--primary);
}

.faq-answer {
  padding: 0 1.5rem 1.5rem;
  color: var(--text-secondary);
  font-size: 1rem;
  line-height: 1.6;
}

.faq-answer p {
  margin: 0;
}

@media (max-width: 1024px) {
  .hero-section {
    grid-template-columns: 1fr;
    gap: 3rem;
  }
  
  .hero-visual {
    justify-content: center;
    margin-top: 2rem;
  }
  
  .hero-title {
    font-size: 4rem;
  }
}

@media (max-width: 768px) {
  .features-grid {
    grid-template-columns: 1fr;
  }
  
  .hero-title {
    font-size: 3rem;
  }
}
</style>
