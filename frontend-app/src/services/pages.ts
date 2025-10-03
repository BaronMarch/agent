import apiClient from './api'

interface PageContent {
  id: number
  title: string
  content: string
  slug: string
  language: string
  meta_description?: string
  meta_keywords?: string
}

export const pageService = {
  async getPage(slug: string, language: string = 'zh-CN'): Promise<PageContent> {
    const response = await apiClient.get(`/api/pages/${slug}/`, {
      params: { language }
    })
    return response.data
  },

  async getHomePage(language: string = 'zh-CN'): Promise<PageContent> {
    return this.getPage('home', language)
  },

  async getAboutPage(language: string = 'zh-CN'): Promise<PageContent> {
    return this.getPage('about', language)
  },

  async getContactPage(language: string = 'zh-CN'): Promise<PageContent> {
    return this.getPage('contact', language)
  }
}