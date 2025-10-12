import apiClient from './api'

interface LoginCredentials {
  username: string
  password: string
}

interface RegisterData {
  username: string
  email: string
  password: string
  first_name?: string
}

interface AuthResponse {
  message: string
  user: {
    id: number
    username: string
    email: string
    first_name: string
    last_name: string
    role: string
    phone?: string
    company?: string
    avatar?: string
    email_verified: boolean
    date_joined: string
    can_modify_username?: boolean
    next_username_modification_date?: string
  }
}

export const authService = {
  async login(credentials: LoginCredentials): Promise<AuthResponse> {
    const response = await apiClient.post('/api/users/login/', credentials)
    return response.data
  },

  async register(userData: RegisterData): Promise<AuthResponse> {
    const response = await apiClient.post('/api/users/register/', userData)
    return response.data
  },

  async logout(): Promise<void> {
    // 调用后端logout端点清除session
    try {
      await apiClient.post('/api/users/logout/')
    } catch (error) {
      console.warn('Logout API call failed, but continuing with client-side cleanup:', error)
    }
    // 清除客户端状态
    localStorage.removeItem('access_token')
  },

  async getCurrentUser(): Promise<AuthResponse['user']> {
    const response = await apiClient.get('/api/users/me/')
    return response.data
  }
}