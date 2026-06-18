<template>
  <div class="explorer-container">
    <div class="explorer-header">
      <div class="header-left">
        <div class="title-row">
          <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-search title-icon"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
          <h1 class="page-title">기억 탐험가</h1>
          <span class="diary-count">저장된 일기: {{ diaryCount }}개</span>
        </div>
        <p class="subtitle">과거의 일기 기록을 함께 탐험해봐요.</p>
      </div>
      <div class="header-right">
        <button class="reset-button" @click="resetChat">
          <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-refresh-cw"><path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/></svg>
          대화 초기화
        </button>
      </div>
    </div>

    <div class="chat-area" ref="chatArea">
      <div
        v-for="(msg, idx) in messages"
        :key="idx"
        class="message-group"
        :class="msg.role"
      >
        <div v-if="msg.role === 'bot'" class="avatar bot-avatar">
          <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-bot"><path d="M12 8V4H8"/><rect width="16" height="12" x="4" y="8" rx="2"/><path d="M2 14h2"/><path d="M20 14h2"/><path d="M15 13v2"/><path d="M9 13v2"/></svg>
        </div>
        <div class="messages">
          <div
            class="message bubble"
            :class="{ highlight: msg.highlight, 'user-bubble': msg.role === 'user' }"
          >{{ msg.text }}</div>
        </div>
      </div>

      <div v-if="isLoading" class="message-group bot">
        <div class="avatar bot-avatar">
          <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-bot"><path d="M12 8V4H8"/><rect width="16" height="12" x="4" y="8" rx="2"/><path d="M2 14h2"/><path d="M20 14h2"/><path d="M15 13v2"/><path d="M9 13v2"/></svg>
        </div>
        <div class="messages">
          <div class="message bubble loading-dots">
            <span></span><span></span><span></span>
          </div>
        </div>
      </div>
    </div>

    <div class="input-area">
      <div class="input-container">
        <div class="avatar bot-avatar-small">
          <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-bot"><path d="M12 8V4H8"/><rect width="16" height="12" x="4" y="8" rx="2"/><path d="M2 14h2"/><path d="M20 14h2"/><path d="M15 13v2"/><path d="M9 13v2"/></svg>
        </div>
        <input
          type="text"
          placeholder="기억을 떠올려볼까요?"
          class="chat-input"
          v-model="inputText"
          @keydown.enter="sendMessage"
          :disabled="isLoading"
        />
        <button class="send-button" @click="sendMessage" :disabled="isLoading">
          <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-arrow-up"><path d="m5 12 7-7 7 7"/><path d="M12 19V5"/></svg>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick } from 'vue'
import { useRoute } from 'vue-router'
import { authState } from '../lib/authClient'

const route = useRoute()

const INITIAL_MESSAGES = [
  { role: 'bot', text: '안녕하세요! 과거의 기억을 함께 찾아드릴게요. 😊' },
  { role: 'bot', text: '언제 어떤 일이 있었는지 자유롭게 말씀해주세요.' },
  { role: 'bot', text: "예) '작년 12월에 가족이랑 여행 갔던 거 기억나?'", highlight: true },
]

const messages = ref([...INITIAL_MESSAGES])
const inputText = ref('')
const isLoading = ref(false)
const diaryCount = ref(0)
const chatArea = ref(null)

const userId = computed(() => authState.user?.id)

const scrollToBottom = () => {
  nextTick(() => {
    if (chatArea.value) chatArea.value.scrollTop = chatArea.value.scrollHeight
  })
}

const sendMessage = async () => {
  const text = inputText.value.trim()
  if (!text || isLoading.value) return

  messages.value.push({ role: 'user', text })
  inputText.value = ''
  isLoading.value = true
  scrollToBottom()

  try {
    const res = await fetch(`http://localhost:8000/api/explorer/${userId.value}/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: text }),
    })
    const data = await res.json()
    messages.value.push({ role: 'bot', text: data.response })
  } catch {
    messages.value.push({ role: 'bot', text: '오류가 발생했습니다. 다시 시도해주세요.' })
  } finally {
    isLoading.value = false
    scrollToBottom()
  }
}

const resetChat = async () => {
  try {
    await fetch(`http://localhost:8000/api/explorer/${userId.value}/reset`, { method: 'POST' })
  } catch {
    // ignore reset errors
  }
  messages.value = [...INITIAL_MESSAGES]
}

onMounted(async () => {
  if (!userId.value) return
  try {
    const res = await fetch(`http://localhost:8000/api/diary/${userId.value}/count`)
    const data = await res.json()
    diaryCount.value = data.count
  } catch {
    // ignore count fetch errors
  }

  const queryPrompt = route.query.prompt
  if (queryPrompt) {
    inputText.value = queryPrompt
    sendMessage()
  }
})
</script>

<style scoped>
.explorer-container {
  max-width: 2400px;
  margin: 20px 120px;
  padding: 2rem auto;
  height: calc(100vh - 100px);
  display: flex;
  flex-direction: column;
}

.explorer-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 2rem;
}

.header-left {
  margin-left: 30px;
}

.title-row {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 0.5rem;
}

.title-icon {
  color: var(--primary);
}

.page-title {
  font-size: 1.5rem;
  font-weight: 700;
  margin: 0;
  color: var(--text-primary);
}

.diary-count {
  background-color: #e6f0fa;
  color: #0056b3;
  padding: 0.25rem 0.75rem;
  border-radius: 9999px;
  font-size: 0.85rem;
  font-weight: 600;
  margin-left: 0.5rem;
}

.subtitle {
  color: var(--text-secondary);
  margin: 0;
  font-size: 0.95rem;
}

.reset-button {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  background-color: #0056b3;
  color: white;
  border: none;
  padding: 0.6rem 1rem;
  border-radius: 9999px;
  font-weight: 600;
  font-size: 0.9rem;
  cursor: pointer;
  transition: background-color 0.2s;
  margin-right: 30px;
}
.reset-button:hover {
  background-color: #004494;
}

.chat-area {
  flex: 1;
  background-color: white;
  border-radius: 1rem;
  padding: 2rem;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  margin-bottom: 2rem;
}

.message-group {
  display: flex;
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.message-group.user {
  flex-direction: row-reverse;
}

.avatar {
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  flex-shrink: 0;
}

.bot-avatar {
  width: 40px;
  height: 40px;
  background-color: #e6f0fa;
  color: #0056b3;
}

.bot-avatar-small {
  width: 32px;
  height: 32px;
  background-color: #e6f0fa;
  color: #0056b3;
  margin-right: 0.75rem;
}

.messages {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.message-group.user .messages {
  align-items: flex-end;
}

.message.bubble {
  padding: 1rem 1.25rem;
  border-radius: 0.75rem;
  background-color: white;
  border: 1px solid #f0f0f0;
  color: var(--text-primary);
  font-size: 0.95rem;
  line-height: 1.5;
  max-width: 80%;
  box-shadow: 0 1px 2px rgba(0,0,0,0.02);
  white-space: pre-wrap;
}

.message.bubble.highlight {
  background-color: #f8fbff;
  border-color: #e6f0fa;
}

.message.bubble.user-bubble {
  background-color: #0056b3;
  color: white;
  border: none;
}

.loading-dots {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 1rem 1.25rem;
}

.loading-dots span {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background-color: #0056b3;
  animation: bounce 1.2s infinite ease-in-out;
}

.loading-dots span:nth-child(2) { animation-delay: 0.2s; }
.loading-dots span:nth-child(3) { animation-delay: 0.4s; }

@keyframes bounce {
  0%, 80%, 100% { transform: scale(0.6); opacity: 0.4; }
  40% { transform: scale(1); opacity: 1; }
}

.input-area {
  display: flex;
  justify-content: center;
  padding-bottom: 2rem;
}

.input-container {
  display: flex;
  align-items: center;
  background-color: white;
  padding: 0.5rem 0.5rem 0.5rem 1rem;
  border-radius: 9999px;
  width: 100%;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

.chat-input {
  flex: 1;
  border: none;
  outline: none;
  padding: 0.5rem;
  font-size: 1rem;
  font-family: inherit;
  color: var(--text-primary);
}

.chat-input::placeholder {
  color: #a0a0a0;
}

.chat-input:disabled {
  background-color: transparent;
}

.send-button {
  background-color: #0056b3;
  color: white;
  border: none;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: background-color 0.2s;
  flex-shrink: 0;
  margin-left: 0.5rem;
}

.send-button:hover {
  background-color: #004494;
}

.send-button:disabled {
  background-color: #a0a0a0;
  cursor: not-allowed;
}
</style>
