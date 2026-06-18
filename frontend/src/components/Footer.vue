<template>
  <footer class="footer">
    <div class="container footer-content">
      <div class="logo">
        <img src="../assets/logo.png" alt="로고" class="footer-logo-img" />
        <span class="logo-text-small">감정 도서관</span>
      </div>
      
      <p class="copyright">© 2026 감정 도서관. 당신의 마음의 평화를 위해 디자인되었습니다.</p>
      
      <div class="footer-links">
        <a href="#">개인정보처리방침</a>
        <a href="#">이용약관</a>
        <a href="#">연락처</a>
      </div>
    </div>
  </footer>
</template>

<style scoped>
.footer {
  border-top: 1px solid var(--border-color);
  padding: 2rem 0;
  margin-top: 4rem;
}

.footer-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 1rem;
}

.logo {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.footer-logo-img {
  height: 24px;
  width: auto;
  border-radius: 6px;
  object-fit: contain;
}

.logo-text-small {
  font-weight: 700;
  font-size: 1rem;
}

.copyright {
  color: var(--text-light);
  font-size: 0.875rem;
}

.footer-links {
  display: flex;
  gap: 1.5rem;
  font-size: 0.875rem;
  color: var(--text-secondary);
}

.footer-links a:hover {
  color: var(--primary);
}
</style>
