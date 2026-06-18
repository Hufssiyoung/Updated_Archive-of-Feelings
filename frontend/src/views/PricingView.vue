<script setup>
import { ref, computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { Check, Sparkles } from 'lucide-vue-next';
import { authState } from '../lib/authClient';

const router = useRouter();
const billingCycle = ref('monthly'); // 'monthly' or 'annual'
const isSubscribing = ref(false);

const isSubscribed = computed(() => {
  return authState.user && (authState.user.is_subscription === 'monthly' || authState.user.is_subscription === 'annual');
});

const handleUpgrade = async (plan) => {
  if (!authState.user) {
    router.push('/login');
    return;
  }
  isSubscribing.value = true;
  try {
    const res = await fetch(`http://localhost:8000/api/users/${authState.user.id}/subscribe`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ plan }),
    });
    if (res.ok) {
      const data = await res.json();
      if (data.status === 'success') {
        // Update user session in authState and localStorage
        authState.user = data.user;
        localStorage.setItem('diary_user_session', JSON.stringify(data.user));
      } else {
        alert(data.message || '업그레이드 중 오류가 발생했습니다.');
      }
    } else {
      alert('서버와 통신하는 중 오류가 발생했습니다.');
    }
  } catch (e) {
    console.error(e);
    alert('오류가 발생했습니다.');
  } finally {
    isSubscribing.value = false;
  }
};

const goToFaq = (searchKeyword) => {
  router.push({ path: '/faq', query: { search: searchKeyword } });
};
</script>

<template>
  <main class="container">
    <div class="pricing-page">
      <div class="pricing-header">
        <p class="pricing-label">요금제</p>
        <h1 class="pricing-title">나에게 맞는 플랜을 선택하세요</h1>
        <p class="pricing-subtitle">무료로 시작하고, 필요할 때 업그레이드하세요</p>
      </div>

      <!-- Billing cycle toggle -->
      <div class="toggle-container">
        <div class="toggle-wrapper">
          <button 
            @click="billingCycle = 'monthly'" 
            :class="{ active: billingCycle === 'monthly' }"
            class="toggle-btn"
          >
            월간
          </button>
          <button 
            @click="billingCycle = 'annual'" 
            :class="{ active: billingCycle === 'annual' }"
            class="toggle-btn"
          >
            연간 
            <span class="discount-badge">40% 할인</span>
          </button>
        </div>
      </div>

      <!-- Pricing Cards -->
      <div class="cards-grid">
        <!-- Free Plan -->
        <div class="pricing-card">
          <div class="card-top">
            <p class="plan-name">무료</p>
            <h2 class="plan-price">₩0</h2>
            <p class="plan-period">영원히 무료</p>
          </div>

          <div class="card-features">
            <p class="features-title">포함된 기능</p>
            <ul class="features-list">
              <li>
                <Check class="icon-check" :size="16" />
                <span>감정 일기 작성</span>
              </li>
              <li>
                <Check class="icon-check" :size="16" />
                <span>AI 감정 자동 분류</span>
              </li>
              <li>
                <Check class="icon-check" :size="16" />
                <span>감정 캘린더</span>
              </li>
              <li>
                <Check class="icon-check" :size="16" />
                <span>감정 분석 대시보드</span>
              </li>
            </ul>
          </div>
        </div>

        <!-- Premium Plan -->
        <div class="pricing-card premium-card">
          <div class="popular-badge">가장 인기</div>
          
          <div class="card-top">
            <p class="plan-name">프리미엄</p>
            <div class="price-row">
              <h2 class="plan-price">
                {{ billingCycle === 'monthly' ? '₩9,900' : '₩5,000' }}
              </h2>
              <span class="plan-period">/월</span>
            </div>
            <p class="price-subtext">
              {{ billingCycle === 'annual' ? '연 ₩60,000 청구' : '&nbsp;' }}
            </p>
          </div>

          <div v-if="isSubscribed" class="subscription-status-container">
            <button 
              class="btn btn-premium active-subscription" 
              disabled
            >
              요금제를 사용중입니다.
            </button>
            <p v-if="authState.user && authState.user.is_subscription === 'monthly'" class="monthly-upgrade-hint">
              연간 결제 시 40% 더 저렴합니다.
            </p>
          </div>
          <button 
            v-else 
            @click="handleUpgrade(billingCycle)" 
            :disabled="isSubscribing"
            class="btn btn-premium"
          >
            {{ isSubscribing ? '처리 중...' : '14일 무료로 시작' }}
          </button>
          <p class="card-footer-text">신용카드 필요 없음 · 언제든 취소 가능</p>

          <div class="card-features">
            <p class="features-title">무료 기능 전부 + 추가</p>
            <ul class="features-list premium-list">
              <li>
                <Sparkles class="icon-sparkle" :size="16" />
                <div>
                  <p class="feature-title">AI 친근한 상담가</p>
                  <p class="feature-desc">나의 즐거운 하루를 함께 즐길 AI 상담 친구</p>
                </div>
              </li>
              <li>
                <Sparkles class="icon-sparkle" :size="16" />
                <div>
                  <p class="feature-title">AI 감정 주치의</p>
                  <p class="feature-desc">나의 슬픈 기억을 공감하고 조언해줄 AI 주치의</p>
                </div>
              </li>
              <li>
                <Sparkles class="icon-sparkle" :size="16" />
                <div>
                  <p class="feature-title">기억 탐험형 챗봇</p>
                  <p class="feature-desc">나의 감정 기록을 함께 돌아보는 챗봇</p>
                </div>
              </li>
              <li>
                <Sparkles class="icon-sparkle" :size="16" />
                <div>
                  <p class="feature-title">다이어리 커스터마이징</p>
                  <p class="feature-desc">테마와 스티커로 나만의 다이어리 꾸미기</p>
                </div>
              </li>
            </ul>
          </div>
        </div>
      </div>

      <!-- FAQ footer prompts -->
      <div class="pricing-faq">
        <p class="faq-text">궁금한 점이 있으신가요?</p>
        <div class="faq-buttons">
          <button @click="goToFaq('무료')" class="btn btn-faq">
            무료 vs 프리미엄 차이점 ↗
          </button>
          <button @click="goToFaq('연간')" class="btn btn-faq">
            연간 플랜이 더 유리한 이유 ↗
          </button>
        </div>
      </div>
    </div>
  </main>
</template>

<style scoped>
.pricing-page {
  padding: 3rem 0 6rem;
  max-width: 900px;
  margin: 0 auto;
}

.pricing-header {
  text-align: center;
  margin-bottom: 2.5rem;
}

.pricing-label {
  font-size: 0.85rem;
  color: var(--text-secondary);
  font-weight: 600;
  margin-bottom: 0.5rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.pricing-title {
  font-size: 2.25rem;
  font-weight: 800;
  color: var(--text-primary);
  margin-bottom: 0.75rem;
  letter-spacing: -0.02em;
}

.pricing-subtitle {
  font-size: 1.05rem;
  color: var(--text-secondary);
}

/* Billing Toggle */
.toggle-container {
  display: flex;
  justify-content: center;
  margin-bottom: 3rem;
}

.toggle-wrapper {
  display: flex;
  background-color: #f1f5f9;
  border-radius: 9999px;
  padding: 4px;
  border: 1px solid var(--border-color);
  gap: 4px;
}

.toggle-btn {
  padding: 0.5rem 1.5rem;
  font-size: 0.9rem;
  font-weight: 600;
  border-radius: 9999px;
  color: var(--text-secondary);
  background: transparent;
  border: none;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 6px;
  transition: all 0.25s ease;
}

.toggle-btn.active {
  background-color: var(--white);
  color: var(--text-primary);
  box-shadow: var(--shadow-sm);
}

.discount-badge {
  font-size: 0.7rem;
  background-color: #EAF3DE;
  color: #3B6D11;
  padding: 2px 8px;
  border-radius: 9999px;
  font-weight: 700;
}

/* Cards Grid */
.cards-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 2rem;
  max-width: 760px;
  margin: 0 auto 3rem;
}

.pricing-card {
  background-color: var(--white);
  border: 1px solid var(--border-color);
  border-radius: 1.25rem;
  padding: 2rem;
  display: flex;
  flex-direction: column;
  box-shadow: var(--shadow-md);
  position: relative;
  transition: transform 0.2s, box-shadow 0.2s;
}

.pricing-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-lg);
}

.premium-card {
  border: 2.5px solid #534AB7;
}

.popular-badge {
  position: absolute;
  top: -12px;
  left: 50%;
  transform: translateX(-50%);
  background-color: #534AB7;
  color: #EEEDFE;
  font-size: 0.75rem;
  font-weight: 700;
  padding: 4px 14px;
  border-radius: 9999px;
  white-space: nowrap;
  letter-spacing: 0.02em;
}

.card-top {
  margin-bottom: 1.5rem;
}

.plan-name {
  font-size: 0.9rem;
  font-weight: 700;
  color: var(--text-secondary);
  margin-bottom: 0.5rem;
}

.price-row {
  display: flex;
  align-items: baseline;
  gap: 4px;
}

.plan-price {
  font-size: 2.5rem;
  font-weight: 800;
  color: var(--text-primary);
  line-height: 1;
}

.plan-period {
  font-size: 0.95rem;
  color: var(--text-secondary);
  font-weight: 600;
}

.price-subtext {
  font-size: 0.85rem;
  color: var(--text-secondary);
  margin-top: 4px;
  height: 20px;
}

.btn-free {
  width: 100%;
  padding: 0.8rem;
  border-radius: 10px;
  font-size: 0.95rem;
  font-weight: 700;
  color: var(--text-secondary);
  background-color: #f1f5f9;
  border: 1px solid var(--border-color);
  cursor: default;
  margin-bottom: 1.5rem;
}

.btn-premium {
  width: 100%;
  padding: 0.8rem;
  border-radius: 10px;
  font-size: 0.95rem;
  font-weight: 700;
  color: #ffffff;
  background-color: #534AB7;
  border: none;
  cursor: pointer;
  margin-bottom: 6px;
  box-shadow: 0 4px 12px rgba(83, 74, 183, 0.25);
  transition: all 0.2s ease;
}

.btn-premium:hover:not(:disabled) {
  background-color: #423a9d;
  transform: translateY(-1px);
  box-shadow: 0 6px 16px rgba(83, 74, 183, 0.35);
}

.btn-premium.active-subscription {
  background-color: #e2e8f0;
  color: #64748b;
  cursor: default;
  box-shadow: none;
  border: 1px solid var(--border-color);
}

.subscription-status-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 100%;
  margin-bottom: 6px;
}

.monthly-upgrade-hint {
  font-size: 0.75rem;
  color: #534AB7;
  font-weight: 700;
  margin-top: 4px;
  text-align: center;
}

.card-footer-text {
  font-size: 0.75rem;
  color: var(--text-secondary);
  text-align: center;
  margin-bottom: 1.5rem;
}

.card-features {
  border-top: 1px solid var(--border-color);
  padding-top: 1.5rem;
  flex: 1;
}

.features-title {
  font-size: 0.85rem;
  color: var(--text-secondary);
  font-weight: 700;
  margin-bottom: 1rem;
}

.features-list {
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: 0.85rem;
}

.features-list li {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  font-size: 0.9rem;
  color: var(--text-primary);
  line-height: 1.4;
}

.icon-check {
  color: #3b82f6;
  flex-shrink: 0;
  margin-top: 2px;
}

.icon-sparkle {
  color: #534AB7;
  flex-shrink: 0;
  margin-top: 2px;
}

.feature-title {
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 2px;
}

.feature-desc {
  font-size: 0.8rem;
  color: var(--text-secondary);
}

/* FAQ Footer Section */
.pricing-faq {
  text-align: center;
  margin-top: 4rem;
}

.faq-text {
  font-size: 0.9rem;
  color: var(--text-secondary);
  margin-bottom: 0.75rem;
}

.faq-buttons {
  display: flex;
  justify-content: center;
  gap: 12px;
  flex-wrap: wrap;
}

.btn-faq {
  font-size: 0.85rem;
  padding: 0.6rem 1.2rem;
  background-color: var(--white);
  border: 1px solid var(--border-color);
  color: var(--text-primary);
  font-weight: 600;
  border-radius: 10px;
  box-shadow: var(--shadow-sm);
  transition: all 0.2s ease;
}

.btn-faq:hover {
  background-color: #f8fafc;
  border-color: #cbd5e1;
  transform: translateY(-1px);
}

@media (max-width: 640px) {
  .cards-grid {
    grid-template-columns: 1fr;
    gap: 1.5rem;
  }
}
</style>
