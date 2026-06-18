<script setup>
import { ref, onMounted, onBeforeUnmount, watch } from 'vue';
import { useRouter } from 'vue-router';
import { authClient, authState } from '../lib/authClient';

const router = useRouter();
const currentUser = ref(null);
const userName = ref('');
const showNameDialog = ref(false);
const newName = ref('');
const showDropdown = ref(false);

const toggleDropdown = (e) => {
  e.stopPropagation();
  showDropdown.value = !showDropdown.value;
};

const selectRename = () => {
  showDropdown.value = false;
  showNameDialog.value = true;
};

const selectUpgrade = () => {
  showDropdown.value = false;
  router.push('/pricing');
};

const handleDocumentClick = (e) => {
  if (showDropdown.value && !e.target.closest('.user-menu')) {
    showDropdown.value = false;
  }
};

onMounted(() => {
  document.addEventListener('click', handleDocumentClick);
  if (authState.user) {
    currentUser.value = authState.user;
    userName.value = authState.user.name || '사용자';
    newName.value = userName.value;
  }
});

onBeforeUnmount(() => {
  document.removeEventListener('click', handleDocumentClick);
});

watch(() => authState.user, (newUser) => {
  if (newUser) {
    currentUser.value = newUser;
    userName.value = newUser.name || '사용자';
  } else {
    currentUser.value = null;
    userName.value = '';
  }
});

const handleLogout = () => {
  authClient.logout();
  router.push('/login');
};

const updateName = async () => {
  if (!newName.value.trim()) return;
  userName.value = newName.value;
  showNameDialog.value = false;
  if (authState.user) {
    authState.user.name = newName.value;
    localStorage.setItem('diary_user_session', JSON.stringify(authState.user));
  }
};
</script>

<template>
  <header class="header">
    <router-link to="/" class="logo">
      <img src="../assets/logo.png" alt="로고" class="logo-img" />
      <span class="logo-text">감정 도서관</span>
    </router-link>
    
    <nav class="nav-links">
      <router-link to="/personal_diary">나의 일기</router-link>
      <router-link to="/explorer">기억 탐험가</router-link>
      <router-link to="/doctor_archive">감정 주치의</router-link>
      <router-link to="/dashboard">감정 분석표</router-link>
    </nav>
    
    <div class="auth-buttons">
      <div v-if="currentUser" class="user-menu" style="position: relative;">
        <button @click="toggleDropdown" class="btn btn-secondary">{{ userName }}</button>
        <button @click="handleLogout" class="btn btn-outline" style="margin-left:8px;">로그아웃</button>
        
        <!-- User Submenu Dropdown -->
        <div v-if="showDropdown" class="user-dropdown">
          <button @click="selectRename" class="dropdown-item">설정</button>
          <button @click="selectUpgrade" class="dropdown-item">요금제 업그레이드</button>
        </div>
      </div>
      <router-link v-else to="/login" class="btn btn-primary">로그인</router-link>
    </div>

    <!-- Name Change Dialog -->
    <div v-if="showNameDialog" class="dialog-overlay">
      <div class="dialog-content">
        <h3>이름 변경</h3>
        <input v-model="newName" type="text" placeholder="새로운 이름 입력" class="dialog-input" />
        <div class="dialog-actions">
          <button @click="showNameDialog = false" class="btn btn-outline">취소</button>
          <button @click="updateName" class="btn btn-primary">저장</button>
        </div>
      </div>
    </div>
  </header>
</template>

<style scoped>
.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 2rem 4rem;
  max-width: 1440px;
  margin: 0 auto;
  width: 100%;
  white-space: nowrap;
}

.logo {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  flex: 1;
}

.logo-img {
  height: 48px;
  width: auto;
  border-radius: 12px;
  object-fit: contain;
  background-color: #ffffff;
  padding: 4px;
  border: 1px solid rgba(0, 0, 0, 0.08);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

.logo-text {
  font-weight: 800;
  font-size: 1.25rem;
  letter-spacing: -0.02em;
  width: 150px;
}

.nav-links {
  display: flex;
  gap: 3rem;
  font-weight: 600;
  font-size: 1.25rem;
  color: var(--text-primary);
  justify-content: center;
  flex-shrink: 0;
}

.auth-buttons {
  display: flex;
  justify-content: flex-end;
  flex: 1;
}

.nav-links a:hover {
  color: var(--primary);
}

@media (max-width: 1500px) {
  .header {
    padding: 2rem 5vw;
  }
  .nav-links {
    gap: 2rem;
  }
}

@media (max-width: 1024px) {
  .header {
    padding: 2rem 2rem;
  }
  .nav-links {
    gap: 1rem;
    font-size: 1rem;
  }
}

.user-menu {
  display: flex;
  align-items: center;
}
.btn-secondary { background: var(--primary-light); color: var(--primary); border: none; padding: 0.6rem 1.2rem; border-radius: 8px; cursor: pointer; font-weight: 700; font-size: 0.95rem; }
.btn-outline { background: transparent; color: var(--text-primary); border: 1px solid var(--border-color); padding: 0.6rem 1.2rem; border-radius: 8px; cursor: pointer; font-weight: 600; font-size: 0.95rem; }
.btn-outline:hover { background: var(--bg-color); }
.user-dropdown {
  position: absolute;
  top: 100%;
  left: 0;
  margin-top: 8px;
  background-color: var(--card-bg);
  border: 1px solid var(--border-color);
  border-radius: 12px;
  box-shadow: var(--shadow-lg);
  padding: 8px;
  display: flex;
  flex-direction: column;
  gap: 4px;
  z-index: 100;
  min-width: 160px;
}
.dropdown-item {
  text-align: left;
  padding: 10px 16px;
  font-size: 0.95rem;
  font-weight: 600;
  color: var(--text-primary);
  border-radius: 8px;
  cursor: pointer;
  width: 100%;
  border: none;
  background: transparent;
  transition: all 0.2s ease;
}
.dropdown-item:hover {
  background-color: var(--primary-light);
  color: var(--primary);
}
.dialog-overlay { position: fixed; top: 0; left: 0; width: 100vw; height: 100vh; background: rgba(0,0,0,0.5); display: flex; align-items: center; justify-content: center; z-index: 1000; }
.dialog-content { background: var(--card-bg); padding: 2rem; border-radius: 12px; width: 320px; box-shadow: var(--shadow-lg); font-family: inherit; }
.dialog-content h3 { margin-top: 0; margin-bottom: 1.5rem; color: var(--text-primary); font-size: 1.25rem; font-weight: 800; }
.dialog-input { width: 100%; padding: 0.75rem 1rem; border: 1px solid var(--border-color); border-radius: 8px; margin-bottom: 1.5rem; font-family: inherit; font-size: 1rem; box-sizing: border-box; background: var(--bg-color); color: var(--text-primary); }
.dialog-input:focus { outline: none; border-color: var(--primary); box-shadow: 0 0 0 3px var(--primary-light); background: white; }
.dialog-actions { display: flex; justify-content: flex-end; gap: 0.75rem; }
</style>
