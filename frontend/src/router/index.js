import { createRouter, createWebHistory } from 'vue-router'
import { auth, cekSesi } from '@/stores/auth'

const router = createRouter({
  history: createWebHistory(),
  scrollBehavior: (to) => (to.hash ? { el: to.hash, top: 84, behavior: 'smooth' } : { top: 0 }),
  routes: [
    { path: '/login', component: () => import('@/views/LoginView.vue'), meta: { publik: true } },
    // landing di "/" untuk semua orang, juga yang sudah masuk; /paket = alamat lama
    { path: '/', component: () => import('@/views/PaketView.vue'), meta: { info: true } },
    { path: '/paket', redirect: (to) => ({ path: '/', hash: to.hash }) },
    { path: '/syarat', component: () => import('@/views/SyaratView.vue'), meta: { info: true } },
    { path: '/refund', component: () => import('@/views/RefundView.vue'), meta: { info: true } },
    { path: '/kontak', component: () => import('@/views/KontakView.vue'), meta: { info: true } },
    { path: '/lupa', component: () => import('@/views/LupaView.vue'), meta: { publik: true } },
    { path: '/daftar', component: () => import('@/views/DaftarView.vue'), meta: { publik: true } },
    // ujian berjalan memakai layar penuh tanpa sidebar
    { path: '/tryout', component: () => import('@/views/TryoutView.vue') },
    {
      // halaman aplikasi dengan sidebar; path anak absolut supaya alamatnya tetap /riwayat, /belajar, dst.
      path: '/app',
      redirect: '/beranda',
      component: () => import('@/layouts/AppLayout.vue'),
      children: [
        { path: '/beranda', component: () => import('@/views/BerandaView.vue') },
        { path: '/riwayat', component: () => import('@/views/RiwayatView.vue') },
        { path: '/hasil/:id', component: () => import('@/views/HasilView.vue') },
        { path: '/belajar', component: () => import('@/views/BelajarView.vue') },
        { path: '/belajar/:id', component: () => import('@/views/MateriView.vue') },
        { path: '/tampilan', component: () => import('@/views/TampilanView.vue') },
        { path: '/admin/pengguna', component: () => import('@/views/AdminView.vue'), meta: { admin: true } },
        { path: '/admin/laporan', component: () => import('@/views/AdminAgenView.vue'), props: { bagian: 'laporan' }, meta: { admin: true } },
        { path: '/admin/pesanan', component: () => import('@/views/AdminAgenView.vue'), props: { bagian: 'pesanan' }, meta: { admin: true } },
        { path: '/admin/agen', component: () => import('@/views/AdminAgenView.vue'), props: { bagian: 'agen' }, meta: { admin: true } },
        { path: '/admin/pencairan', component: () => import('@/views/AdminAgenView.vue'), props: { bagian: 'pencairan' }, meta: { admin: true } },
        { path: '/agen', component: () => import('@/views/AgenView.vue'), meta: { agen: true } },
      ],
    },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})

router.beforeEach(async (to) => {
  const user = await cekSesi()
  if (to.meta.info) return true // landing dan halaman informasi (syarat, refund, kontak) terbuka untuk semua
  if (to.meta.publik) return user ? '/beranda' : true
  if (!user) return { path: '/login', query: { lanjut: to.fullPath } }
  if (to.meta.admin && user.role !== 'admin') return '/beranda'
  if (to.meta.agen && user.role !== 'agen') return '/beranda'
})

window.addEventListener('auth:expired', () => {
  auth.user = null
  router.push('/login')
})

export default router
