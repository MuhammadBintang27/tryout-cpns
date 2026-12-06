import { createApp } from 'vue'
import PrimeVue from 'primevue/config'
import ConfirmationService from 'primevue/confirmationservice'
import ToastService from 'primevue/toastservice'
import '@fontsource-variable/plus-jakarta-sans'
import '@fontsource-variable/fraunces'
import 'primeicons/primeicons.css'
import '@/assets/main.css'
import App from './App.vue'
import router from './router'
import { ikatConfig, muatTema } from '@/utils/tema'

const app = createApp(App)
  .use(router)
  .use(PrimeVue, { ripple: false, theme: { preset: muatTema(), options: { darkModeSelector: '.app-dark', cssLayer: false } } })
  .use(ConfirmationService)
  .use(ToastService)
ikatConfig(app.config.globalProperties.$primevue.config)
app.mount('#app')
