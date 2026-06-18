<template>
  <div class="auth-container">
    <div class="auth-card">
      <h2 class="auth-title">{{ isLogin ? '로그인' : '회원가입' }}</h2>
      
      <div v-if="errorMessage" style="color: #ef4444; margin-bottom: 1rem; text-align: center; font-size: 0.9rem; padding: 0.5rem; background: #fef2f2; border-radius: 4px;">{{ errorMessage }}</div>
      <div v-if="successMessage" style="color: #10b981; margin-bottom: 1rem; text-align: center; font-size: 0.9rem; padding: 0.5rem; background: #ecfdf5; border-radius: 4px;">{{ successMessage }}</div>

      <form @submit.prevent="handleSubmit" class="auth-form">
        <div v-if="!isLogin" class="form-group">
          <label for="name">이름</label>
          <input type="text" id="name" v-model="formData.name" placeholder="이름을 입력하세요" required />
        </div>
        
        <div class="form-group">
          <label for="id">아이디</label>
          <input type="text" id="id" v-model="formData.id" placeholder="아이디를 입력하세요" required />
        </div>
        
        <div class="form-group">
          <label for="password">비밀번호</label>
          <input type="password" id="password" v-model="formData.password" placeholder="비밀번호를 입력하세요" required />
        </div>

        <button type="submit" class="btn btn-primary btn-block">
          {{ isLogin ? '로그인' : '회원가입' }}
        </button>
      </form>
      
      <div class="auth-toggle">
        <p v-if="isLogin">
          계정이 없으신가요? 
          <button @click="toggleAuth" class="toggle-btn">회원가입</button>
        </p>
        <p v-else>
          이미 계정이 있으신가요? 
          <button @click="toggleAuth" class="toggle-btn">로그인</button>
        </p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { authClient } from '../lib/authClient';

const router = useRouter();
const isLogin = ref(true);
const errorMessage = ref('');
const successMessage = ref('');

const formData = ref({
  name: '',
  id: '',
  password: ''
});

const toggleAuth = () => {
  isLogin.value = !isLogin.value;
  formData.value = { name: '', id: '', password: '' };
  errorMessage.value = '';
  successMessage.value = '';
};

const handleSubmit = async () => {
  errorMessage.value = '';
  successMessage.value = '';
  
  if (isLogin.value) {
    const { data, error } = await authClient.login(formData.value.id, formData.value.password);
    
    if (error) {
      errorMessage.value = '로그인 실패: ' + error.message;
    } else {
      successMessage.value = '로그인 성공! 메인 화면으로 이동합니다...';
      setTimeout(() => router.push('/'), 1000);
    }
  } else {
    const { data, error } = await authClient.signup(formData.value.id, formData.value.password, formData.value.name);

    if (error) {
      errorMessage.value = '회원가입 실패: ' + error.message;
    } else {
      successMessage.value = '회원가입 성공! 이제 로그인하실 수 있습니다.';
      toggleAuth();
    }
  }
};
</script>

<style scoped>
.auth-container {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: calc(100vh - 120px);
  padding: 2rem;
}

.auth-card {
  background-color: var(--card-bg);
  border-radius: 16px;
  box-shadow: var(--shadow-lg);
  padding: 2.5rem;
  width: 100%;
  max-width: 440px;
  border: 1px solid var(--border-color);
}

.auth-title {
  text-align: center;
  margin-bottom: 2rem;
  color: var(--text-primary);
  font-size: 1.75rem;
  font-weight: 700;
}

.auth-form {
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.form-group label {
  font-size: 0.9rem;
  font-weight: 500;
  color: var(--text-secondary);
}

.form-group input {
  padding: 0.75rem 1rem;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  font-size: 1rem;
  font-family: inherit;
  transition: all 0.2s ease;
  background-color: var(--bg-color);
}

.form-group input:focus {
  outline: none;
  border-color: var(--primary);
  box-shadow: 0 0 0 3px var(--primary-light);
  background-color: var(--white);
}

.btn-block {
  width: 100%;
  margin-top: 1rem;
  padding: 0.875rem;
  font-size: 1rem;
}

.auth-toggle {
  margin-top: 2rem;
  text-align: center;
  font-size: 0.95rem;
  color: var(--text-secondary);
}

.toggle-btn {
  color: var(--primary);
  font-weight: 600;
  padding: 0;
  margin-left: 0.4rem;
}

.toggle-btn:hover {
  color: var(--primary-hover);
  text-decoration: underline;
}
</style>
