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
      this.currentLocale = locale
      localStorage.setItem('preferred_locale', locale)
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