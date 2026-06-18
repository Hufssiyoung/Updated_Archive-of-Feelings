import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import ReflectionView from '../views/ReflectionView.vue'
import LoginView from '../views/LoginView.vue'
import ExplorerView from '../views/ExplorerView.vue'
import DoctorArchiveView from '../views/DoctorArchiveView.vue'
import FaqView from '../views/FaqView.vue'
import DashboardView from '../views/DashboardView.vue'
import PricingView from '../views/PricingView.vue'
import { authClient } from '../lib/authClient'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView
    },
    {
      path: '/personal_diary',
      name: 'personal_diary',
      component: ReflectionView,
      meta: { requiresAuth: true }
    },
    {
      path: '/login',
      name: 'login',
      component: LoginView
    },
    {
      path: '/explorer',
      name: 'explorer',
      component: ExplorerView,
      meta: { requiresAuth: true }
    },
    {
      path: '/doctor_archive',
      name: 'doctor_archive',
      component: DoctorArchiveView,
      meta: { requiresAuth: true }
    },
    {
      path: '/faq',
      name: 'faq',
      component: FaqView
    },
    {
      path: '/dashboard',
      name: 'dashboard',
      component: DashboardView,
      meta: { requiresAuth: true }
    },
    {
      path: '/pricing',
      name: 'pricing',
      component: PricingView,
      meta: { requiresAuth: true }
    }
  ],
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) {
      return savedPosition
    } else {
      return { top: 0 }
    }
  }
})

router.beforeEach((to, from, next) => {
  const { data: { session } } = authClient.getSession()

  if (to.meta.requiresAuth && !session) {
    next('/login')
  } else {
    next()
  }
})

export default router
