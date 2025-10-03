import { createApp } from 'vue'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import { createI18n } from 'vue-i18n'
import './style.css'
import App from './App.vue'
import router from './router'
import { createPinia } from 'pinia'

// 导入语言包
import zhCN from './locales/zh-CN.json'
import enUS from './locales/en-US.json'
import deDE from './locales/de-DE.json'
import ruRU from './locales/ru-RU.json'

// 创建i18n实例
const i18n = createI18n({
  legacy: false,
  locale: localStorage.getItem('preferred_locale') || 'zh-CN',
  fallbackLocale: 'en-US',
  messages: {
    'zh-CN': zhCN,
    'zh': zhCN,
    'en-US': enUS,
    'en': enUS,
    'de-DE': deDE,
    'de': deDE,
    'ru-RU': ruRU,
    'ru': ruRU
  }
})

const app = createApp(App)

// 注册Element Plus
app.use(ElementPlus)

// 注册i18n
app.use(i18n)

// 注册路由
app.use(router)

// 注册Pinia
const pinia = createPinia()
app.use(pinia)

// 注册所有图标
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}

app.mount('#app')
