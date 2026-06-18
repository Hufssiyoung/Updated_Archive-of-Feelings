import { reactive } from 'vue';

const AUTH_KEY = 'diary_user_session';

export const authState = reactive({
  user: JSON.parse(localStorage.getItem(AUTH_KEY)) || null
});

export const authClient = {
  async login(id, password) {
    try {
      const response = await fetch('http://localhost:8000/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id, password })
      });
      const data = await response.json();
      if (data.status === 'success') {
        authState.user = data.user;
        localStorage.setItem(AUTH_KEY, JSON.stringify(data.user));
        return { data: { user: data.user }, error: null };
      } else {
        return { data: null, error: new Error(data.message) };
      }
    } catch (e) {
      return { data: null, error: e };
    }
  },
  
  async signup(id, password, name) {
    try {
      const response = await fetch('http://localhost:8000/api/auth/signup', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id, password, name })
      });
      const data = await response.json();
      if (data.status === 'success') {
        return { data: true, error: null };
      } else {
        return { data: null, error: new Error(data.message) };
      }
    } catch (e) {
      return { data: null, error: e };
    }
  },

  logout() {
    authState.user = null;
    localStorage.removeItem(AUTH_KEY);
  },

  getSession() {
    return { data: { session: authState.user ? { user: authState.user } : null } };
  }
};
