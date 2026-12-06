import { createRouter, createWebHistory } from 'vue-router'
import { auth, cekSesi } from '@/stores/auth'

const router = createRouter({
  history: createWebHistory(),
  scrollBehavior: () => ({ top: 0 }),
  routes: [
    { path: '/login', component: () => import('@/views/LoginView.vue'), meta: { publik: true } },
    // ujian berjalan memakai layar penuh tanpa sidebar
    { path: '/tryout', component: () => import('@/views/TryoutView.vue') },
    {
      path: '/',
      component: () => import('@/layouts/AppLayout.vue'),
      children: [
        { path: '', component: () => import('@/views/BerandaView.vue') },
        { path: 'riwayat', component: () => import('@/views/RiwayatView.vue') },
        { path: 'hasil/:id', component: () => import('@/views/HasilView.vue') },
        { path: 'belajar', component: () => import('@/views/BelajarView.vue') },
        { path: 'belajar/:id', component: () => import('@/views/MateriView.vue') },
        { path: 'tampilan', component: () => import('@/views/TampilanView.vue') },
        { path: 'admin/pengguna', component: () => import('@/views/AdminView.vue'), meta: { admin: true } },
      ],
    },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})

router.beforeEach(async (to) => {
  const user = await cekSesi()
  if (to.meta.publik) return user ? '/' : true
  if (!user) return { path: '/login', query: to.fullPath !== '/' ? { lanjut: to.fullPath } : {} }
  if (to.meta.admin && user.role !== 'admin') return '/'
})

window.addEventListener('auth:expired', () => {
  auth.user = null
  router.push('/login')
})

export default router
