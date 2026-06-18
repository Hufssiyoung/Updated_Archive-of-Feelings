<script setup>
import { BookOpen } from 'lucide-vue-next';
import { onMounted, ref } from 'vue';

const tags = [
  { id: 1, text: '#극복해낸_슬픔', delay: '0s', duration: '12s', top: '15%', left: '20%', size: 0.9, rotate: -12, opacity: 0.85 },
  { id: 2, text: '#작은_성취감', delay: '2s', duration: '15s', top: '75%', left: '15%', size: 1.15, rotate: 8, opacity: 0.95 },
  { id: 3, text: '#2년전_오늘', delay: '4s', duration: '14s', top: '25%', left: '80%', size: 0.8, rotate: 18, opacity: 0.75 },
  { id: 4, text: '#그때의_나에게', delay: '1s', duration: '16s', top: '80%', left: '75%', size: 0.95, rotate: -8, opacity: 0.9 },
  { id: 5, text: '#혼자서_버텨냈던', delay: '3s', duration: '13s', top: '45%', left: '10%', size: 0.85, rotate: -6, opacity: 0.8 },
  { id: 6, text: '#AI가_분석한_감정', delay: '5s', duration: '17s', top: '55%', left: '85%', size: 1.25, rotate: 12, opacity: 1 },
  { id: 7, text: '#퇴근후_혼자만의_시간', delay: '0.5s', duration: '14s', top: '90%', left: '45%', size: 0.75, rotate: -15, opacity: 0.7 },
  { id: 8, text: '#번아웃이_왔던_그날', delay: '2.5s', duration: '15s', top: '10%', left: '60%', size: 1.05, rotate: 5, opacity: 0.95 },
  { id: 9, text: '#CBT_감정일기', delay: '1.5s', duration: '16s', top: '30%', left: '40%', size: 0.9, rotate: -5, opacity: 0.85 }
];

const cards = ref([]);

onMounted(() => {
  cards.value = tags;
});
</script>

<template>
  <div class="visual-container">
    <!-- Connection lines -->
    <svg class="connections" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="line-gradient" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="rgba(59, 130, 246, 0.5)" />
          <stop offset="100%" stop-color="rgba(59, 130, 246, 0.1)" />
        </linearGradient>
      </defs>
      <line 
        v-for="card in cards" 
        :key="`line-${card.id}`"
        x1="50%" y1="50%" 
        :x2="card.left" :y2="card.top" 
        class="connection-line"
      />
    </svg>

    <div class="central-node">
      <div class="glow-effect"></div>
      <div class="node-icon">
        <BookOpen :size="48" stroke-width="1.5" />
      </div>
      <p class="node-title">감정 도서관</p>
    </div>
    
    <div 
      v-for="card in cards" 
      :key="`card-${card.id}`"
      class="floating-wrapper"
      :style="{
        top: card.top,
        left: card.left,
        transform: `translate(-50%, -50%) scale(${card.size}) rotate(${card.rotate}deg)`,
        opacity: card.opacity,
        zIndex: card.size > 1 ? 10 : 5
      }"
    >
      <div class="card-animator" :style="{
        animationDelay: card.delay,
        animationDuration: card.duration
      }">
        <div class="card-content">
          <span class="emotion-tag">{{ card.text }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.visual-container {
  position: relative;
  width: 100%;
  max-width: 600px;
  height: 600px;
  display: flex;
  justify-content: center;
  align-items: center;
}

.connections {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 1;
  pointer-events: none;
}

.connection-line {
  stroke: url(#line-gradient);
  stroke-width: 1.5;
  stroke-dasharray: 6 6;
  animation: dash-flow 30s linear infinite;
  opacity: 0.6;
}

@keyframes dash-flow {
  to {
    stroke-dashoffset: -200;
  }
}

.central-node {
  position: relative;
  z-index: 20;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  animation: pulse-node 4s infinite alternate ease-in-out;
}

.glow-effect {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 180px;
  height: 180px;
  background: radial-gradient(circle, rgba(59, 130, 246, 0.4) 0%, rgba(99, 102, 241, 0.15) 50%, transparent 70%);
  border-radius: 50%;
  z-index: -1;
  animation: glow-pulse 3s infinite alternate ease-in-out;
}

.node-icon {
  background: rgba(255, 255, 255, 0.9);
  width: 90px;
  height: 90px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--primary);
  box-shadow: 0 10px 30px rgba(59, 130, 246, 0.5), inset 0 0 0 2px rgba(255, 255, 255, 0.8);
  border: 1px solid rgba(255, 255, 255, 1);
  backdrop-filter: blur(12px);
}

.node-title {
  margin-top: 1.2rem;
  font-weight: 800;
  font-size: 1.15rem;
  color: var(--text-primary);
  letter-spacing: 0.05em;
  background: rgba(255, 255, 255, 0.95);
  padding: 0.5rem 1.2rem;
  border-radius: 20px;
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(8px);
}

.floating-wrapper {
  position: absolute;
  transform-origin: center center;
  transition: opacity 0.3s ease;
}

.card-animator {
  animation-name: float-around;
  animation-timing-function: ease-in-out;
  animation-iteration-count: infinite;
  animation-direction: alternate;
}

.card-content {
  background: rgba(255, 255, 255, 0.4);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.7);
  border-radius: 50px;
  padding: 0.4rem;
  box-shadow: 0 12px 35px rgba(31, 38, 135, 0.15), inset 0 0 0 1px rgba(255, 255, 255, 0.5);
  transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
}

.emotion-tag {
  display: inline-block;
  background: linear-gradient(135deg, var(--primary) 0%, #2563eb 100%);
  color: white;
  padding: 0.7rem 1.4rem;
  border-radius: 50px;
  font-size: 1.1rem;
  font-weight: 700;
  letter-spacing: 0.02em;
  box-shadow: 0 4px 15px rgba(59, 130, 246, 0.4);
  white-space: nowrap;
}

.floating-wrapper:hover {
  z-index: 30 !important;
  opacity: 1 !important;
}

.floating-wrapper:hover .card-content {
  transform: scale(1.1);
  background: rgba(255, 255, 255, 0.7);
  border-color: rgba(255, 255, 255, 1);
  box-shadow: 0 15px 40px rgba(59, 130, 246, 0.25);
}

@keyframes float-around {
  0% {
    transform: translateY(0) translateX(0);
  }
  33% {
    transform: translateY(-20px) translateX(15px);
  }
  66% {
    transform: translateY(15px) translateX(-20px);
  }
  100% {
    transform: translateY(-10px) translateX(10px);
  }
}

@keyframes pulse-node {
  0% {
    transform: translateY(0);
  }
  100% {
    transform: translateY(-12px);
  }
}

@keyframes glow-pulse {
  0% {
    opacity: 0.6;
    transform: translate(-50%, -50%) scale(1);
  }
  100% {
    opacity: 1;
    transform: translate(-50%, -50%) scale(1.25);
  }
}

@media (max-width: 768px) {
  .visual-container {
    height: 450px;
    max-width: 100%;
  }
  
  .floating-wrapper {
    /* Scale down slightly for mobile */
    zoom: 0.8;
  }
}
</style>
