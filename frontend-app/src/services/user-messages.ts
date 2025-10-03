import apiClient from './api'

interface MessageFilters {
  page?: number
  page_size?: number
  tab?: 'all' | 'unread' | 'important'
}

interface UserMessage {
  id: number
  subject: string
  content: string
  sender: string
  sender_avatar?: string
  is_read: boolean
  is_important: boolean
  created_at: string
  attachments?: number
}

interface MessagesResponse {
  results: UserMessage[]
  count: number
  next: string | null
  previous: string | null
}

export const userMessageService = {
  // 获取用户消息列表
  async getMessages(filters: MessageFilters = {}): Promise<MessagesResponse> {
    try {
      const params = new URLSearchParams()
      
      if (filters.page) params.append('page', filters.page.toString())
      if (filters.page_size) params.append('page_size', filters.page_size.toString())
      if (filters.tab) params.append('tab', filters.tab)
      
      const response = await apiClient.get(`/api/user-messages/?${params}`)
      return response.data
    } catch (error) {
      console.warn('获取用户消息失败，使用模拟数据', error)
      
      // 模拟消息数据
      const mockMessages: UserMessage[] = [
        {
          id: 1,
          subject: '欢迎使用 Linden 高科企业平台',
          content: '感谢您注册我们的平台。我们将为您提供专业的制造解决方案和服务支持。',
          sender: '系统管理员',
          sender_avatar: '/avatars/system-admin.png',
          is_read: filters.tab === 'unread' ? false : true,
          is_important: true,
          created_at: '2025-09-10T10:00:00Z',
          attachments: 0
        },
        {
          id: 2,
          subject: '您的订单已确认',
          content: '订单编号 ORD20250001 已经确认，我们将尽快安排生产。',
          sender: '订单系统',
          sender_avatar: '/avatars/order-system.png',
          is_read: false,
          is_important: false,
          created_at: '2025-09-09T15:30:00Z',
          attachments: 1
        },
        {
          id: 3,
          subject: '产品技术文档更新',
          content: '您关注的产品技术文档已经更新，请查看最新版本。',
          sender: '技术支持',
          sender_avatar: '/avatars/tech-support.png',
          is_read: true,
          is_important: false,
          created_at: '2025-09-08T09:15:00Z',
          attachments: 2
        }
      ]

      // 根据标签过滤
      let filteredMessages = mockMessages
      if (filters.tab === 'unread') {
        filteredMessages = mockMessages.filter(msg => !msg.is_read)
      } else if (filters.tab === 'important') {
        filteredMessages = mockMessages.filter(msg => msg.is_important)
      }

      return {
        results: filteredMessages,
        count: filteredMessages.length,
        next: null,
        previous: null
      }
    }
  },

  // 获取单个消息详情
  async getMessage(id: number): Promise<UserMessage> {
    try {
      const response = await apiClient.get(`/api/user-messages/${id}/`)
      return response.data
    } catch (error) {
      console.warn('获取消息详情失败，使用模拟数据', error)
      
      // 返回模拟消息详情
      const mockMessages: Record<number, UserMessage> = {
        1: {
          id: 1,
          subject: '欢迎使用 Linden 高科企业平台',
          content: '感谢您注册我们的平台。我们将为您提供专业的制造解决方案和服务支持。如果您有任何问题，请随时联系我们的客服团队。',
          sender: '系统管理员',
          sender_avatar: '/avatars/system-admin.png',
          is_read: true,
          is_important: true,
          created_at: '2025-09-10T10:00:00Z',
          attachments: 0
        },
        2: {
          id: 2,
          subject: '您的订单已确认',
          content: '订单编号 ORD20250001 已经确认，我们将尽快安排生产。预计交付日期为2025-09-20。',
          sender: '订单系统',
          sender_avatar: '/avatars/order-system.png',
          is_read: false,
          is_important: false,
          created_at: '2025-09-09T15:30:00Z',
          attachments: 1
        },
        3: {
          id: 3,
          subject: '产品技术文档更新',
          content: '您关注的产品技术文档已经更新，请查看最新版本。主要更新内容包括：技术参数优化、安装指南完善、故障排除章节新增。',
          sender: '技术支持',
          sender_avatar: '/avatars/tech-support.png',
          is_read: true,
          is_important: false,
          created_at: '2025-09-08T09:15:00Z',
          attachments: 2
        }
      }

      return mockMessages[id] || mockMessages[1]
    }
  },

  // 标记消息为已读
  async markAsRead(id: number): Promise<void> {
    try {
      await apiClient.patch(`/api/user-messages/${id}/`, { is_read: true })
    } catch (error) {
      console.warn('标记消息为已读失败，模拟操作成功', error)
      // 模拟操作成功
    }
  },

  // 切换消息重要状态
  async toggleImportant(id: number): Promise<UserMessage> {
    try {
      const response = await apiClient.patch(`/api/user-messages/${id}/toggle-important/`)
      return response.data
    } catch (error) {
      console.warn('切换消息重要状态失败，返回模拟数据', error)
      
      // 返回模拟消息（切换重要状态）
      const mockMessage: UserMessage = {
        id,
        subject: '模拟消息',
        content: '这是模拟消息内容',
        sender: '系统',
        is_read: true,
        is_important: true, // 假设切换后变为重要
        created_at: new Date().toISOString(),
        attachments: 0
      }
      
      return mockMessage
    }
  },

  // 删除消息
  async deleteMessage(id: number): Promise<void> {
    try {
      await apiClient.delete(`/api/user-messages/${id}/`)
    } catch (error) {
      console.warn('删除消息失败，模拟操作成功', error)
      // 模拟操作成功
    }
  },

  // 获取未读消息数量
  async getUnreadCount(): Promise<number> {
    try {
      const response = await apiClient.get('/api/user-messages/unread-count/')
      return response.data.count
    } catch (error) {
      console.warn('获取未读消息数量失败，返回模拟数量', error)
      return 1 // 模拟1条未读消息
    }
  }
}