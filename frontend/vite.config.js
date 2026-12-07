import { fileURLToPath, URL } from 'node:url'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import Components from 'unplugin-vue-components/vite'
import { PrimeVueResolver } from '@primevue/auto-import-resolver'

export default defineConfig({
  plugins: [vue(), Components({ resolvers: [PrimeVueResolver()] })],
  resolve: { alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) } },
  // API_TARGET=http://127.0.0.1:8091 npm run dev  ->  pakai backend Laravel (default: backend Go di :8090)
  server: { proxy: { '/api': process.env.API_TARGET || 'http://localhost:8090', '/img': process.env.API_TARGET || 'http://localhost:8090' } },
})
