import { createApp } from 'vue'
import PrimeVue from 'primevue/config'
import ConfirmationService from 'primevue/confirmationservice'
import ToastService from 'primevue/toastservice'
import { definePreset } from '@primeuix/themes'
import Aura from '@primeuix/themes/aura'
import '@fontsource-variable/plus-jakarta-sans'
import 'primeicons/primeicons.css'
import '@/assets/main.css'
import App from './App.vue'
import router from './router'

const preset = definePreset(Aura, {
  semantic: {
    primary: Object.fromEntries([50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 950].map((n) => [n, `{blue.${n}}`])),
  },
})

createApp(App)
  .use(router)
  .use(PrimeVue, { ripple: true, theme: { preset, options: { darkModeSelector: '.app-dark', cssLayer: false } } })
  .use(ConfirmationService)
  .use(ToastService)
  .mount('#app')
