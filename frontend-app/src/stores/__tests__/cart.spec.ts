import { describe, it, expect, beforeEach, vi } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useCartStore } from '@/stores/cart'
import { useAuthStore } from '@/stores/auth'

vi.mock('@/services/api', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    delete: vi.fn(),
    patch: vi.fn()
  }
}))

describe('useCartStore', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
  })

  const sampleProduct = {
    id: 1,
    name_zh: '产品A',
    name_en: 'Product A',
    slug: 'product-a',
    description_zh: '',
    description_en: '',
    description_de: '',
    description_ru: '',
    specifications_zh: '',
    specifications_en: '',
    specifications_de: '',
    specifications_ru: '',
    is_featured: false,
    is_active: true,
    order: 0,
    category: 1,
    category_name: 'Category',
    created_at: '',
    updated_at: ''
  }

  it('adds new item and persists to localStorage when user not logged in', async () => {
    const cartStore = useCartStore()
    const authStore = useAuthStore()
    authStore.clearAuth()

    await cartStore.addItem(sampleProduct, 2, '需要报价')

    expect(cartStore.items).toHaveLength(1)
    expect(cartStore.items[0].quantity).toBe(2)
    expect(cartStore.items[0].notes).toBe('需要报价')
    expect(cartStore.isOpen).toBe(true)

    const persisted = JSON.parse(localStorage.getItem('linden_cart') ?? '[]')
    expect(persisted).toHaveLength(1)
    expect(persisted[0].quantity).toBe(2)
  })

  it('merges quantity when adding duplicate product', async () => {
    const cartStore = useCartStore()
    const authStore = useAuthStore()
    authStore.clearAuth()

    await cartStore.addItem(sampleProduct, 1)
    await cartStore.addItem(sampleProduct, 3)

    expect(cartStore.items).toHaveLength(1)
    expect(cartStore.items[0].quantity).toBe(4)
  })

  it('updates totalItems computed property', async () => {
    const cartStore = useCartStore()
    const authStore = useAuthStore()
    authStore.clearAuth()

    await cartStore.addItem(sampleProduct, 1)
    await cartStore.addItem({ ...sampleProduct, id: 2, slug: 'product-b', name_en: 'Product B', name_zh: '产品B' }, 5)

    expect(cartStore.totalItems).toBe(6)
  })
})
