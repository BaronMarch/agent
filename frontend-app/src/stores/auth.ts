import { defineStore } from 'pinia'

interface User {
  id: number
  email: string
  username: string
  name?: string
  avatar?: string
  role?: string
  phone?: string
  company?: string
  first_name?: string
  last_name?: string
  email_verified?: boolean
  date_joined?: string
  can_modify_username?: boolean
  next_username_modification_date?: string
}

interface AuthState {
  user: User | null
  isAuthenticated: boolean
}

export const useAuthStore = defineStore('auth', {
  state: (): AuthState => ({
    user: null,
    isAuthenticated: false
  }),
  
  getters: {
    currentUser: (state) => state.user,
    isLoggedIn: (state) => state.isAuthenticated
  },
  
  actions: {
    setUser(user: User) {
      this.user = user
      this.isAuthenticated = true
      localStorage.setItem('user_data', JSON.stringify(user))
    },
    
    clearAuth() {
      this.user = null
      this.isAuthenticated = false
      localStorage.removeItem('user_data')
      // Session认证，清除可能的旧token
      localStorage.removeItem('access_token')
    },
    
    async checkAuth() {
      try {
        // 尝试获取当前用户信息来验证session状态
        const apiUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000'
        const response = await fetch(`${apiUrl}/api/users/me/`, {
          credentials: 'include' // 包含cookie
        })
        
        if (response.ok) {
          const userData = await response.json()
          this.user = userData
          this.isAuthenticated = true
          // 保存用户数据到localStorage用于UI显示
          localStorage.setItem('user_data', JSON.stringify(userData))
        } else if (response.status === 401 || response.status === 403) {
          // 未认证或权限不足，这是正常情况，清理状态即可
          this.clearAuth()
        } else {
          // 其他错误，清理状态
          this.clearAuth()
        }
      } catch (error) {
        // 网络错误或其他异常，清理状态但不显示错误（这是正常情况）
        this.clearAuth()
      }
    }
  }
})