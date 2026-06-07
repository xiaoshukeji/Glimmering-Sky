import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', redirect: '/dashboard' },
  { path: '/dashboard', name: 'Dashboard', component: () => import('@/views/Dashboard.vue'), meta: { title: '首页 — 琳琅天穹' } },
  { path: '/ocr', name: 'OCR', component: () => import('@/views/OCRPage.vue'), meta: { title: 'OCR识别 — 琳琅天穹' } },
  { path: '/ai', name: 'AI', component: () => import('@/views/AIPage.vue'), meta: { title: 'AI增强 — 琳琅天穹' } },
  { path: '/history', name: 'History', component: () => import('@/views/HistoryPage.vue'), meta: { title: '历史记录 — 琳琅天穹' } },
  { path: '/settings', name: 'Settings', component: () => import('@/views/SettingsPage.vue'), meta: { title: '系统设置 — 琳琅天穹' } },
  { path: '/:pathMatch(.*)*', redirect: '/dashboard' },
]

const router = createRouter({ history: createWebHistory(), routes })

router.beforeEach((to, from, next) => {
  document.title = to.meta.title || '琳琅天穹 AI-OCR'
  next()
})

export default router
