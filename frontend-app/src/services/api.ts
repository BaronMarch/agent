import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
console.log('API Base URL:', API_BASE_URL)

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
  withCredentials: true, // 启用cookie传输，用于Session认证
})

// 请求拦截器
apiClient.interceptors.request.use((config) => {
  // 添加CSRF token（如果使用Session认证）
  const csrfToken = document.cookie.match(/csrftoken=([^;]+)/)?.[1]
  if (csrfToken) {
    config.headers['X-CSRFToken'] = csrfToken
  }
  return config
})

// 响应拦截器
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // 处理认证失败
      localStorage.removeItem('access_token')
      localStorage.removeItem('user_data') // 清理用户数据
      // 不要在登录页面跳转，避免循环重定向
      if (window.location.pathname !== '/login') {
        window.location.href = '/'
      }
    }
    return Promise.reject(error)
  }
)

export default apiClient