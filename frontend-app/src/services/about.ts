import { apiClient } from './api'
import type { AboutContent } from '@/types/about'

export const aboutService = {
  async getAboutContent(): Promise<{ data: AboutContent[] }> {
    const response = await apiClient.get('/api/about/')
    return { data: response.data }
  }
}