import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import { auth } from './stores/auth'
import './styles/main.css'

async function bootstrap() {
  if (auth.token) {
    try {
      await auth.refresh()
    } catch {
      auth.clear()
    }
  }

  window.addEventListener('auth-expired', () => {
    auth.clear()
    if (router.currentRoute.value.name !== 'login') {
      router.replace({ name: 'login' })
    }
  })

  createApp(App).use(router).mount('#app')
}

bootstrap()
