import { defineStore } from 'pinia'

interface AppState {
  isLoading: boolean
  currentLocale: string
  theme: 'light' | 'dark'
}

export const useAppStore = defineStore('app', {
  state: (): AppState => ({
    isLoading: false,
    currentLocale: localStorage.getItem('preferred_locale') || 'zh-CN',
    theme: (localStorage.getItem('theme') as 'light' | 'dark') || 'light'
  }),
  
  getters: {
    loading: (state) => state.isLoading,
    locale: (state) => state.currentLocale
  },
  
  actions: {
    setLoading(loading: boolean) {
      this.isLoading = loading
    },
    
    setLocale(locale: string) {
      const allowed = ['zh-CN', 'en-US', 'de-DE']
      const normalized = allowed.includes(locale) ? locale : 'zh-CN'
      this.currentLocale = normalized
      localStorage.setItem('preferred_locale', normalized)
    },
    
    setTheme(theme: 'light' | 'dark') {
      this.theme = theme
      localStorage.setItem('theme', theme)
      document.documentElement.setAttribute('data-theme', theme)
    },
    
    toggleTheme() {
      const newTheme = this.theme === 'light' ? 'dark' : 'light'
      this.setTheme(newTheme)
    }
  }
})