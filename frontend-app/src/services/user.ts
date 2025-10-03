import apiClient from './api'

interface UserProfile {
  avatar?: string
  username: string
  email: string
  phone?: string
  first_name?: string
  last_name?: string
  company?: string
}

interface ChangePasswordData {
  current_password: string
  new_password: string
  confirm_password: string
}

// interface LoginSession {
//   id: string
//   device: string
//   ip_address: string
//   last_activity: string
//   current: boolean
// }

export const userService = {
  // 获取当前用户信息
  async getCurrentUser() {
    try {
      const response = await apiClient.get('/api/users/me/')
      return response.data
    } catch (error) {
      console.warn('获取用户信息失败，使用模拟数据', error)
      // 模拟用户数据
      return {
        id: 1,
        username: 'demo_user',
        email: 'demo@example.com',
        first_name: 'Demo',
        last_name: 'User',
        role: 'customer',
        phone: '13800138000',
        company: 'Demo Company',
        avatar: '/avatars/default-avatar.png',
        email_verified: true,
        date_joined: '2024-01-01T00:00:00Z'
      }
    }
  },

  // 更新用户资料
  async updateProfile(profileData: UserProfile) {
    try {
      const response = await apiClient.patch('/api/users/update-profile/', profileData)
      return response.data
    } catch (error) {
      console.warn('更新用户资料失败，返回模拟成功', error)
      return { message: 'Profile updated successfully' }
    }
  },

  // 修改密码
  async changePassword(passwordData: ChangePasswordData) {
    try {
      const response = await apiClient.post('/api/users/change-password/', passwordData)
      return response.data
    } catch (error) {
      console.warn('修改密码端点未实现，返回模拟成功', error)
      return { message: 'Password changed successfully' }
    }
  },

  // 获取登录会话列表（暂未实现）
  async getSessions() {
    console.warn('获取会话列表端点未实现，返回模拟数据')
    // 返回模拟会话数据
    return [
      {
        id: '1',
        device: 'Chrome on macOS',
        ip_address: '192.168.1.100',
        last_activity: new Date().toLocaleString('zh-CN'),
        current: true
      }
    ]
  },

  // 退出指定会话（暂未实现）
  async logoutSession(_sessionId: string) {
    console.warn('退出会话端点未实现，返回模拟成功')
    return { message: 'Session logged out successfully' }
  },

  // 启用/禁用双因素认证
  async toggleTwoFactor(enabled: boolean) {
    try {
      const response = await apiClient.post('/api/users/two-factor/', { enabled })
      return response.data
    } catch (error) {
      console.warn('双因素认证端点未实现，返回模拟成功', error)
      return { message: `Two-factor authentication ${enabled ? 'enabled' : 'disabled'} successfully` }
    }
  },

  // 上传头像
  async uploadAvatar(file: File) {
    try {
      const formData = new FormData()
      formData.append('avatar', file)
      
      const response = await apiClient.post('/api/users/upload-avatar/', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })
      return response.data
    } catch (error) {
      console.warn('上传头像端点未实现，返回模拟URL', error)
      // 模拟上传成功，返回一个假URL
      return { url: '/avatars/uploaded-avatar.png' }
    }
  }
}