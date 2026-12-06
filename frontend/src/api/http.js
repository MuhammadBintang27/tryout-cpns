import axios from 'axios'

const http = axios.create({ baseURL: '/api' })
const data = (res) => res.data.data

// sesi habis / akun dinonaktifkan: kembali ke halaman login
http.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401 && !err.config.url.startsWith('/auth/')) window.dispatchEvent(new Event('auth:expired'))
    return Promise.reject(err)
  },
)

export const get = (url) => http.get(url).then(data)
export const post = (url, body) => http.post(url, body).then(data)
export const put = (url, body) => http.put(url, body).then(data)
export const del = (url) => http.delete(url).then(data)
export const errMsg = (e) => e.response?.data?.message || 'Tidak bisa terhubung ke server'
export const img = (path) => `/img/${path}`
