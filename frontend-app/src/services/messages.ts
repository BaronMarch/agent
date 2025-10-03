import apiClient from './api'

export interface Message {
  id?: number
  name: string
  email: string
  phone?: string
  company?: string
  content: string
  status?: 'pending' | 'approved' | 'rejected'
  ip_address?: string
  created_at?: string
}

export const messageService = {
  async createMessage(message: Message): Promise<Message> {
    const response = await apiClient.post('/api/messages/', message)
    return response.data
  },

  async getMessages(): Promise<Message[]> {
    const response = await apiClient.get('/api/messages/')
    return response.data
  },

  async getUserMessages(): Promise<Message[]> {
    const response = await apiClient.get('/api/user-messages/')
    return response.data
  },

  async getMessage(id: number): Promise<Message> {
    const response = await apiClient.get(`/api/messages/${id}/`)
    return response.data
  },

  async getUnreadCount(): Promise<number> {
    const response = await apiClient.get('/api/user-messages/unread_count/')
    return response.data.count
  }
}