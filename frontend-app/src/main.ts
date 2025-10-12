import { createApp } from 'vue'
import { createI18n } from 'vue-i18n'
import './style.css'
import App from './App.vue'
import router from './router'
import { createPinia } from 'pinia'

function normalizeLocale(locale: string): string {
  if (!locale) return 'zh-CN'
  if (locale.startsWith('zh')) return 'zh-CN'
  if (locale.startsWith('en')) return 'en-US'
  if (locale.startsWith('de')) return 'de-DE'
  if (locale.startsWith('ru')) return 'ru-RU'
  return 'en-US'
}

const startLocale = normalizeLocale(localStorage.getItem('preferred_locale') || 'zh-CN')

async function loadMessages(locale: string) {
  const map: Record<string, string> = {
    'zh-CN': 'zh-CN',
    'en-US': 'en-US',
    'de-DE': 'de-DE',
    'ru-RU': 'ru-RU'
  }
  const key = map[locale] || 'en-US'
  const mod = await import(`./locales/${key}.json`)
  return mod.default || mod
}

async function bootstrap() {
  const startMessages = await loadMessages(startLocale)
  const i18n = createI18n({
    legacy: false,
    locale: startLocale,
    fallbackLocale: 'en-US',
    messages: {
      [startLocale]: startMessages
    }
  })

  const app = createApp(App)

  // 注册i18n
  app.use(i18n)

  // 注册路由
  app.use(router)

  // 注册Pinia
  const pinia = createPinia()
  app.use(pinia)

  app.mount('#app')
}

bootstrap()
