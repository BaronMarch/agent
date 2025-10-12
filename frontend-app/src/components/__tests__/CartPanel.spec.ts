import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest'
import { render, fireEvent, screen } from '@testing-library/vue'
import CartPanel from '@/components/CartPanel.vue'
import { createPinia, setActivePinia } from 'pinia'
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

const mockRouterPush = vi.fn()
vi.mock('vue-router', () => ({
  useRouter: () => ({
    push: mockRouterPush
  })
}))

beforeEach(() => {
  setActivePinia(createPinia())
  mockRouterPush.mockReset()
  localStorage.clear()
  vi.stubGlobal('ElMessage', {
    success: vi.fn(),
    error: vi.fn()
  })
})

afterEach(() => {
  vi.unstubAllGlobals()
  vi.clearAllMocks()
  localStorage.clear()
})

describe('CartPanel.vue', () => {
  it('navigates to contact page and persists cart summary when leaving message', async () => {
    const pinia = createPinia()
    setActivePinia(pinia)
    const cartStore = useCartStore()
    const authStore = useAuthStore()

    authStore.clearAuth()
    cartStore.items = [
      {
        product: {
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
        },
        quantity: 3,
        notes: '紧急采购'
      }
    ]
    cartStore.isOpen = true

    render(CartPanel, {
      global: {
        plugins: [pinia],
        stubs: {
          'el-button': {
            template: '<button v-bind="$attrs"><slot /></button>'
          },
          'el-icon': {
            template: '<span><slot /></span>'
          },
          'el-input': {
            inheritAttrs: false,
            props: ['modelValue', 'placeholder'],
            emits: ['update:modelValue', 'change'],
            template: '<input :value="modelValue" :placeholder="placeholder" @input="$emit(\'update:modelValue\', $event.target.value)" @change="$emit(\'change\', $event.target.value)" />'
          }
        },
        mocks: {
          $t: (key: string) => key
        }
      }
    })

    const leaveMessageButton = await screen.findByText('cart.leaveMessage')
    await fireEvent.click(leaveMessageButton)

    expect(mockRouterPush).toHaveBeenCalledWith('/contact')
    expect(localStorage.getItem('cartMessageContent')).toBeTruthy()
    expect(localStorage.getItem('cartTotalItems')).toBe('3')
    expect(cartStore.isOpen).toBe(false)
  })
})
