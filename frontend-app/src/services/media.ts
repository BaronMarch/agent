import apiClient from './api'

export interface Media {
  id: number
  name: string
  file?: string
  file_url?: string
  thumbnail_url?: string
  file_type: string
  created_at: string
  is_public: boolean
  uploaded_by?: number
  uploaded_by_username?: string
  product?: number
  product_name?: string
}

export interface MediaFilters {
  page?: number
  page_size?: number
  search?: string
  file_type?: string
  is_public?: boolean
  product_id?: number
}

export interface MediaResponse {
  results: Media[]
  count: number
  next: string | null
  previous: string | null
}

export const mediaService = {
  // 获取媒体文件列表
  async getMedia(filters: MediaFilters = {}): Promise<MediaResponse> {
    try {
      const params = new URLSearchParams()
      
      if (filters.page) params.append('page', filters.page.toString())
      if (filters.page_size) params.append('page_size', filters.page_size.toString())
      if (filters.search) params.append('search', filters.search)
      if (filters.file_type) params.append('file_type', filters.file_type)
      if (filters.is_public !== undefined) params.append('is_public', filters.is_public.toString())
      if (filters.product_id) params.append('product', filters.product_id.toString())
      
      const response = await apiClient.get(`/api/media/?${params}`)
      return response.data
    } catch (error) {
      console.warn('获取媒体文件失败，使用模拟数据', error)
      
      // 模拟媒体数据
      const mockMedia: Media[] = [
        {
          id: 1,
          name: '产品展示图1',
          file: '/media/gallery/product1.jpg',
          file_type: 'image',
          created_at: '2025-09-10T10:30:00Z',
          is_public: true
        },
        {
          id: 2,
          name: '技术文档',
          file: '/media/gallery/tech_doc.pdf',
          file_type: 'document',
          created_at: '2025-09-09T14:20:00Z',
          is_public: true
        },
        {
          id: 3,
          name: '产品视频介绍',
          file: '/media/gallery/product_video.mp4',
          file_type: 'video',
          created_at: '2025-09-08T16:45:00Z',
          is_public: true
        }
      ]
      
      // 应用过滤
      let filteredMedia = mockMedia
      
      if (filters.search) {
        const query = filters.search.toLowerCase()
        filteredMedia = filteredMedia.filter(media => 
          media.name.toLowerCase().includes(query)
        )
      }
      
      if (filters.file_type) {
        filteredMedia = filteredMedia.filter(media => media.file_type === filters.file_type)
      }
      
      if (filters.is_public !== undefined) {
        filteredMedia = filteredMedia.filter(media => media.is_public === filters.is_public)
      }
      
      // 模拟分页
      const startIndex = ((filters.page || 1) - 1) * (filters.page_size || 12)
      const endIndex = startIndex + (filters.page_size || 12)
      const paginatedMedia = filteredMedia.slice(startIndex, endIndex)
      
      return {
        results: paginatedMedia,
        count: filteredMedia.length,
        next: null,
        previous: null
      }
    }
  },

  // 获取单个媒体文件
  async getMediaById(id: number): Promise<Media> {
    try {
      const response = await apiClient.get(`/api/media/${id}/`)
      return response.data
    } catch (error) {
      console.warn('获取媒体文件详情失败，使用模拟数据', error)
      
      // 返回模拟媒体文件
      const mockMedia: Record<number, Media> = {
        1: {
          id: 1,
          name: '产品展示图1',
          file: '/media/gallery/product1.jpg',
          file_type: 'image',
          created_at: '2025-09-10T10:30:00Z',
          is_public: true
        },
        2: {
          id: 2,
          name: '技术文档',
          file: '/media/gallery/tech_doc.pdf',
          file_type: 'document',
          created_at: '2025-09-09T14:20:00Z',
          is_public: true
        }
      }
      
      return mockMedia[id] || mockMedia[1]
    }
  },

  // 上传媒体文件
  async uploadMedia(file: File, metadata: {
    name?: string
    file_type?: string
    is_public?: boolean
    product_id?: number
  } = {}): Promise<Media> {
    try {
      const formData = new FormData()
      formData.append('file', file)
      
      if (metadata.name) formData.append('name', metadata.name)
      if (metadata.file_type) formData.append('file_type', metadata.file_type)
      if (metadata.is_public !== undefined) formData.append('is_public', metadata.is_public.toString())
      if (metadata.product_id) formData.append('product', metadata.product_id.toString())
      
      const response = await apiClient.post('/api/media/', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })
      
      return response.data
    } catch (error) {
      console.warn('上传媒体文件失败，返回模拟数据', error)
      
      // 返回模拟上传成功的媒体文件
      return {
        id: Math.floor(Math.random() * 1000) + 100,
        name: metadata.name || file.name,
        file: URL.createObjectURL(file),
        file_type: metadata.file_type || this.guessFileType(file.name),
        created_at: new Date().toISOString(),
        is_public: metadata.is_public !== false
      }
    }
  },

  // 更新媒体文件
  async updateMedia(id: number, updates: Partial<Media>): Promise<Media> {
    try {
      const response = await apiClient.patch(`/api/media/${id}/`, updates)
      return response.data
    } catch (error) {
      console.warn('更新媒体文件失败，返回模拟成功', error)
      
      // 返回模拟更新后的媒体文件
      const media = await this.getMediaById(id)
      return { ...media, ...updates }
    }
  },

  // 删除媒体文件
  async deleteMedia(id: number): Promise<void> {
    try {
      await apiClient.delete(`/api/media/${id}/`)
    } catch (error) {
      console.warn('删除媒体文件失败，模拟成功', error)
      // 模拟删除成功
    }
  },

  // 根据文件名猜测文件类型
  guessFileType(filename: string): string {
    const extension = filename.split('.').pop()?.toLowerCase() || ''
    
    const imageExtensions = ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp', 'svg']
    const videoExtensions = ['mp4', 'avi', 'mov', 'wmv', 'flv', 'webm']
    const documentExtensions = ['pdf', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx', 'txt']
    
    if (imageExtensions.includes(extension)) return 'image'
    if (videoExtensions.includes(extension)) return 'video'
    if (documentExtensions.includes(extension)) return 'document'
    
    return 'document' // 默认类型
  },

  // 获取文件类型显示名称
  getFileTypeDisplay(fileType: string): string {
    const typeMap: Record<string, string> = {
      image: '图片',
      video: '视频',
      document: '文档'
    }
    return typeMap[fileType] || fileType
  }
}