import apiClient from './api'

export interface ProductImage {
  id: number
  name: string
  file: string
  file_type: string
  created_at: string
}

export interface Product {
  id: number
  name_zh: string
  name_en: string
  slug: string
  description_zh: string
  description_en: string
  description_de?: string
  description_ru?: string
  specifications_zh: string
  specifications_en: string
  specifications_de?: string
  specifications_ru?: string
  main_image?: number
  main_image_data?: ProductImage
  gallery_images?: ProductImage[]
  price?: number
  is_featured: boolean
  is_active: boolean
  order: number
  category: number
  category_name: string
  created_at: string
  updated_at: string
  application_scenarios_zh?: string
  application_scenarios_en?: string
  application_scenarios_de?: string
  application_scenarios_ru?: string
}

export interface ProductCategory {
  id: number
  name_zh: string
  name_en: string
  slug: string
  description_zh: string
  description_en: string
  order: number
  is_active: boolean
  parent?: number | null
  children?: ProductCategory[]
}

export const productService = {
  async getProducts(): Promise<Product[]> {
    const response = await apiClient.get('/api/products/')
    return response.data
  },

  async getProduct(id: number): Promise<Product> {
    // Use getProductById which now handles the slug conversion
    return this.getProductById(id)
  },

  async getProductById(id: number): Promise<Product> {
    try {
      // 首先尝试直接通过ID访问（如果后端支持）
      const response = await apiClient.get(`/api/products/${id}/`)
      return response.data
    } catch (error) {
      // 如果直接访问失败，使用搜索功能
      const searchResponse = await apiClient.get('/api/products/', {
        params: { search: id.toString() }
      })
      
      const products = searchResponse.data
      const product = products.find((p: Product) => p.id === id)
      if (!product) {
        throw new Error(`Product with ID ${id} not found`)
      }
      return this.getProductBySlug(product.slug)
    }
  },

  async getProductBySlug(slug: string): Promise<Product> {
    const response = await apiClient.get(`/api/products/${slug}/`)
    return response.data
  },

  async getCategories(): Promise<ProductCategory[]> {
    const response = await apiClient.get('/api/product-categories/')
    return response.data
  },

  async getCategoryTree(): Promise<ProductCategory[]> {
    const response = await apiClient.get('/api/product-categories/tree/')
    return response.data
  },

  async getChildCategories(parentId?: number): Promise<ProductCategory[]> {
    const params = parentId ? { parent: parentId } : {}
    const response = await apiClient.get('/api/product-categories/', { params })
    return response.data
  },

  async searchProducts(query: string): Promise<Product[]> {
    const response = await apiClient.get('/api/products/', {
      params: { search: query }
    })
    return response.data
  },

  async getFeaturedProducts(): Promise<Product[]> {
    const response = await apiClient.get('/api/products/', {
      params: { is_featured: true }
    })
    return response.data
  },

  async updateProduct(idOrSlug: number | string, data: Partial<Product>): Promise<Product> {
    const response = await apiClient.patch(`/api/products/${idOrSlug}/`, data)
    return response.data
  }
}