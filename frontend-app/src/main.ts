import { createApp } from 'vue'
import { createI18n } from 'vue-i18n'
import './style.css'
import App from './App.vue'
import router from './router'
import { createPinia } from 'pinia'
import zhCN from './locales/zh-CN.json'
import enUS from './locales/en-US.json'
import deDE from './locales/de-DE.json'

function normalizeLocale(locale: string): string {
  if (!locale) return 'zh-CN'
  if (locale.startsWith('zh')) return 'zh-CN'
  if (locale.startsWith('en')) return 'en-US'
  if (locale.startsWith('de')) return 'de-DE'
  return 'en-US'
}

const startLocale = normalizeLocale(localStorage.getItem('preferred_locale') || 'zh-CN')

const messages = {
  'zh-CN': zhCN,
  'en-US': enUS,
  'de-DE': deDE
}

const i18n = createI18n({
  legacy: false,
  locale: startLocale,
  fallbackLocale: 'zh-CN',
  messages
})

const app = createApp(App)

app.use(i18n)
app.use(router)

const pinia = createPinia()
app.use(pinia)

app.mount('#app')
