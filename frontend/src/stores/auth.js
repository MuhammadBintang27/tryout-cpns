import { reactive } from 'vue'
import { get, post } from '@/api/http'

// sesi ada di cookie httpOnly; di sini hanya data pengguna untuk tampilan & hak akses
export const auth = reactive({ user: null, dicek: false })

export async function cekSesi() {
  if (!auth.dicek) {
    auth.user = await get('/auth/me').catch(() => null)
    auth.dicek = true
  }
  return auth.user
}

export async function login(username, password) {
  auth.user = await post('/auth/login', { username, password })
  auth.dicek = true
}

export async function loginGoogle(credential) {
  auth.user = await post('/auth/google', { credential })
  auth.dicek = true
}

export async function logout() {
  await post('/auth/logout').catch(() => {})
  auth.user = null
}
