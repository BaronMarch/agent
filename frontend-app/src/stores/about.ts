import { defineStore } from 'pinia'
import { ref } from 'vue'
import { aboutService } from '@/services/about'
import type { AboutContent } from '@/types/about'

export const useAboutStore = defineStore('about', () => {
  const aboutContent = ref<AboutContent[]>([])
  const loading = ref(false)
  const error = ref('')

  const fetchAboutContent = async () => {
    loading.value = true
    error.value = ''
    
    try {
      const response = await aboutService.getAboutContent()
      aboutContent.value = response.data
    } catch (err) {
      error.value = '获取关于页面内容失败'
      console.error('Failed to fetch about content:', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  return {
    aboutContent,
    loading,
    error,
    fetchAboutContent
  }
})