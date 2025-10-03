import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { useAppStore } from '@/stores/app'
import { useAuthStore } from '@/stores/auth'
import apiClient from '@/services/api'
import type { Product } from '@/services/products'

export interface CartItem {
  product: Product
  quantity: number
  notes?: string
}

// 服务器端购物车项接口
export interface ServerCartItem {
  id: number
  product: {
    id: number
    name_zh: string
    name_en: string
    slug: string
    price?: number
  }
  product_name_zh: string
  product_name_en: string
  product_slug: string
  product_price?: number
  quantity: number
  notes: string
  created_at: string
  updated_at: string
}

export const useCartStore = defineStore('cart', () => {
  const items = ref<CartItem[]>([])
  const isOpen = ref(false)

  // 从localStorage加载购物车
  const loadFromStorage = () => {
    const saved = localStorage.getItem('linden_cart')
    if (saved) {
      try {
        items.value = JSON.parse(saved)
      } catch (error) {
        console.error('Failed to load cart from storage:', error)
        items.value = []
      }
    }
    
    // 加载面板状态
    const panelState = localStorage.getItem('linden_cart_panel')
    if (panelState) {
      isOpen.value = JSON.parse(panelState)
    }
  }

  // 保存到localStorage
  const saveToStorage = () => {
    localStorage.setItem('linden_cart', JSON.stringify(items.value))
    localStorage.setItem('linden_cart_panel', JSON.stringify(isOpen.value))
  }

  // 从服务器加载购物车
  const loadFromServer = async () => {
    const authStore = useAuthStore()
    if (!authStore.isLoggedIn) {
      return
    }

    try {
      const response = await apiClient.get('/api/cart/')
      const serverItems = response.data as ServerCartItem[]
      
      // 转换服务器数据为本地格式
      const localItems: CartItem[] = serverItems.map(item => ({
        product: {
          id: item.product.id,
          name_zh: item.product_name_zh,
          name_en: item.product_name_en,
          slug: item.product_slug,
          price: item.product_price,
          description_zh: '',
          description_en: '',
          specifications_zh: '',
          specifications_en: '',
          application_scenarios_zh: '',
          application_scenarios_en: '',
          is_featured: false,
          is_active: true,
          order: 0,
          category: 0,
          category_name: '',
          created_at: '',
          updated_at: ''
        },
        quantity: item.quantity,
        notes: item.notes
      }))
      
      items.value = localItems
      saveToStorage() // 同时保存到本地作为备份
      
    } catch (error) {
      console.error('Failed to load cart from server:', error)
      // 如果服务器加载失败，保持本地数据
    }
  }

  // 同步本地购物车到服务器
  const syncToServer = async () => {
    const authStore = useAuthStore()
    if (!authStore.isLoggedIn || items.value.length === 0) {
      return
    }

    try {
      await apiClient.post('/api/cart/sync_from_local/', {
        items: items.value
      })
      console.log('Cart synced to server successfully')
    } catch (error) {
      console.error('Failed to sync cart to server:', error)
    }
  }

  // 合并本地和服务器购物车
  const mergeWithServer = async () => {
    const authStore = useAuthStore()
    if (!authStore.isLoggedIn) {
      return
    }

    try {
      const localItemsJson = JSON.stringify(items.value)
      const response = await apiClient.get(`/api/cart/merge_with_local/?local_items=${encodeURIComponent(localItemsJson)}`)
      const mergedItems = response.data as ServerCartItem[]
      
      // 转换合并后的数据为本地格式
      const localItems: CartItem[] = mergedItems.map(item => ({
        product: {
          id: item.product.id,
          name_zh: item.product_name_zh,
          name_en: item.product_name_en,
          slug: item.product_slug,
          price: item.product_price,
          description_zh: '',
          description_en: '',
          specifications_zh: '',
          specifications_en: '',
          application_scenarios_zh: '',
          application_scenarios_en: '',
          is_featured: false,
          is_active: true,
          order: 0,
          category: 0,
          category_name: '',
          created_at: '',
          updated_at: ''
        },
        quantity: item.quantity,
        notes: item.notes
      }))
      
      items.value = localItems
      saveToStorage()
      
    } catch (error) {
      console.error('Failed to merge cart with server:', error)
    }
  }

  // 添加产品到采购清单
  const addItem = async (product: Product, quantity: number = 1, notes?: string) => {
    const authStore = useAuthStore()
    
    const existingIndex = items.value.findIndex(item => item.product.id === product.id)
    
    if (existingIndex >= 0) {
      // 更新现有项目
      items.value[existingIndex].quantity += quantity
      if (notes) {
        items.value[existingIndex].notes = notes
      }
    } else {
      // 添加新项目
      items.value.push({
        product,
        quantity,
        notes
      })
    }
    
    saveToStorage()
    
    // 如果用户已登录，同步到服务器
    if (authStore.isLoggedIn) {
      try {
        // 先检查服务器是否已有此产品
        await syncToServer()
      } catch (error) {
        console.error('Failed to sync add item to server:', error)
      }
    }
    
    isOpen.value = true // 自动打开采购清单
  }

  // 从采购清单移除产品
  const removeItem = async (productId: number) => {
    const authStore = useAuthStore()
    
    items.value = items.value.filter(item => item.product.id !== productId)
    saveToStorage()
    
    // 如果用户已登录，从服务器删除
    if (authStore.isLoggedIn) {
      try {
        await apiClient.delete(`/api/cart/${productId}/`)
      } catch (error) {
        console.error('Failed to remove item from server:', error)
      }
    }
  }

  // 更新产品数量
  const updateQuantity = async (productId: number, quantity: number) => {
    const authStore = useAuthStore()
    const item = items.value.find(item => item.product.id === productId)
    
    if (item) {
      item.quantity = quantity
      if (quantity <= 0) {
        await removeItem(productId)
      } else {
        saveToStorage()
        
        // 如果用户已登录，更新服务器
        if (authStore.isLoggedIn) {
          try {
            await apiClient.patch(`/api/cart/${productId}/`, {
              quantity: quantity,
              notes: item.notes
            })
          } catch (error) {
            console.error('Failed to update quantity on server:', error)
          }
        }
      }
    }
  }

  // 更新产品备注
  const updateNotes = async (productId: number, notes: string) => {
    const authStore = useAuthStore()
    const item = items.value.find(item => item.product.id === productId)
    
    if (item) {
      item.notes = notes
      saveToStorage()
      
      // 如果用户已登录，更新服务器
      if (authStore.isLoggedIn) {
        try {
          await apiClient.patch(`/api/cart/${productId}/`, {
            quantity: item.quantity,
            notes: notes
          })
        } catch (error) {
          console.error('Failed to update notes on server:', error)
        }
      }
    }
  }

  // 清空采购清单
  const clearCart = async () => {
    const authStore = useAuthStore()
    
    // 先备份当前购物车内容，用于错误回滚
    const backupItems = [...items.value]
    
    // 如果用户已登录，先清空服务器购物车
    if (authStore.isLoggedIn) {
      try {
        // 获取所有购物车项并逐个删除
        const response = await apiClient.get('/api/cart/')
        const serverItems = response.data as ServerCartItem[]
        
        for (const item of serverItems) {
          await apiClient.delete(`/api/cart/${item.id}/`)
        }
        
        // 服务器清空成功后，再清空本地购物车
        items.value = []
        saveToStorage()
        
      } catch (error) {
        console.error('Failed to clear cart on server:', error)
        // 服务器清空失败，恢复本地购物车
        items.value = backupItems
        saveToStorage()
        throw new Error('无法清空服务器购物车，请检查网络连接')
      }
    } else {
      // 未登录用户直接清空本地购物车
      items.value = []
      saveToStorage()
    }
  }

  // 计算总项目数
  const totalItems = computed(() => {
    return items.value.reduce((total, item) => total + item.quantity, 0)
  })

  // 生成邮件内容
  const generateEmailContent = () => {
    let content = '尊敬的灵动供应链管理有限公司销售团队：\n\n'
    content += '我对以下产品感兴趣，请提供详细报价和技术支持：\n\n'
    
    items.value.forEach((item, index) => {
      content += `${index + 1}. 产品名称: ${item.product.name_zh}\n`
      content += `   数量: ${item.quantity}\n`
      if (item.notes) {
        content += `   备注: ${item.notes}\n`
      }
      content += '\n'
    })
    
    content += '请尽快与我联系，谢谢！\n\n'
    content += '此致\n敬礼'
    
    return content
  }

  // 生成留言内容
  const generateMessageContent = () => {
    // 使用app store获取当前语言，确保实时更新
    const appStore = useAppStore()
    const authStore = useAuthStore()
    const currentLocale = appStore.locale || 'zh-CN'
    
    let content = ''
    
    // 添加用户信息（如果已登录）
    if (authStore.isLoggedIn && authStore.user) {
      const user = authStore.user
      if (currentLocale.startsWith('zh')) {
        content += '客户信息：\n'
        content += `姓名：${user.first_name || user.name || ''}\n`
        content += `邮箱：${user.email || ''}\n`
        content += `电话：${user.phone || ''}\n`
        content += `公司：${user.company || ''}\n\n`
      } else if (currentLocale.startsWith('en')) {
        content += 'Customer Information:\n'
        content += `Name：${user.first_name || user.name || ''}\n`
        content += `Email：${user.email || ''}\n`
        content += `Phone：${user.phone || ''}\n`
        content += `Company：${user.company || ''}\n\n`
      } else if (currentLocale.startsWith('de')) {
        content += 'Kundeninformationen:\n'
        content += `Name：${user.first_name || user.name || ''}\n`
        content += `E-Mail：${user.email || ''}\n`
        content += `Telefon：${user.phone || ''}\n`
        content += `Firma：${user.company || ''}\n\n`
      } else if (currentLocale.startsWith('ru')) {
        content += 'Информация о клиенте:\n'
        content += `Имя：${user.first_name || user.name || ''}\n`
        content += `Email：${user.email || ''}\n`
        content += `Телефон：${user.phone || ''}\n`
        content += `Компания：${user.company || ''}\n\n`
      } else {
        content += 'Customer Information:\n'
        content += `Name：${user.first_name || user.name || ''}\n`
        content += `Email：${user.email || ''}\n`
        content += `Phone：${user.phone || ''}\n`
        content += `Company：${user.company || ''}\n\n`
      }
    }
    
    // 根据语言生成不同的消息内容
    if (currentLocale.startsWith('zh')) {
      content += '尊敬的灵动供应链管理有限公司销售团队：\n\n'
      content += '我希望对以下产品进行询价和订购：\n\n'
      
      // 产品清单表格格式
      content += '产品清单：\n'
      content += '┌' + '─'.repeat(60) + '┐\n'
      content += '│ 序号 │ 产品名称                 │ 数量 │ 备注          │\n'
      content += '├' + '─'.repeat(60) + '┤\n'
      
      items.value.forEach((item, index) => {
        const name = item.product.name_zh.length > 20 ? 
          item.product.name_zh.substring(0, 17) + '...' : 
          item.product.name_zh.padEnd(20, ' ')
        
        const quantity = item.quantity.toString().padEnd(4, ' ')
        const notes = (item.notes || '').length > 10 ? 
          (item.notes || '').substring(0, 7) + '...' : 
          (item.notes || '').padEnd(10, ' ')
        
        content += `│ ${(index + 1).toString().padEnd(4, ' ')} │ ${name} │ ${quantity} │ ${notes} │\n`
      })
      
      content += '└' + '─'.repeat(60) + '┘\n\n'
      
      // 计算总数量
      const totalQuantity = items.value.reduce((sum, item) => sum + item.quantity, 0)
      content += `总计: ${totalQuantity} 件产品\n\n`
      
      content += '请提供以下信息：\n'
      content += '1. 产品详细规格和技术参数\n'
      content += '2. 单价和总价报价\n'
      content += '3. 交货周期\n'
      content += '4. 最小起订量\n'
      content += '5. 付款方式和条款\n\n'
      
      content += '期待您的回复，谢谢！\n\n'
      content += '此致\n敬礼'
      
    } else if (currentLocale.startsWith('en')) {
      content += 'Dear Linden Supply Chain Management Sales Team:\n\n'
      content += 'I would like to request pricing and ordering information for the following products:\n\n'
      
      // Product list table format
      content += 'Product List:\n'
      content += '┌' + '─'.repeat(70) + '┐\n'
      content += '│ No. │ Product Name              │ Qty │ Notes         │\n'
      content += '├' + '─'.repeat(70) + '┤\n'
      
      items.value.forEach((item, index) => {
        const productName = item.product.name_en || item.product.name_zh
        const name = productName.length > 25 ? 
          productName.substring(0, 22) + '...' : 
          productName.padEnd(25, ' ')
        
        const quantity = item.quantity.toString().padEnd(3, ' ')
        const notes = (item.notes || '').length > 12 ? 
          (item.notes || '').substring(0, 9) + '...' : 
          (item.notes || '').padEnd(12, ' ')
        
        content += `│ ${(index + 1).toString().padEnd(3, ' ')} │ ${name} │ ${quantity} │ ${notes} │\n`
      })
      
      content += '└' + '─'.repeat(70) + '┘\n\n'
      
      // Calculate total quantity
      const totalQuantity = items.value.reduce((sum, item) => sum + item.quantity, 0)
      content += `Total: ${totalQuantity} products\n\n`
      
      content += 'Please provide the following information:\n'
      content += '1. Detailed product specifications and technical parameters\n'
      content += '2. Unit price and total quotation\n'
      content += '3. Delivery timeline\n'
      content += '4. Minimum order quantity\n'
      content += '5. Payment methods and terms\n\n'
      
      content += 'Looking forward to your reply. Thank you!\n\n'
      content += 'Best regards'
      
    } else if (currentLocale.startsWith('de')) {
      content += 'Sehr geehrtes Vertriebsteam der Linden Supply Chain Management GmbH:\n\n'
      content += 'Ich möchte Preise und Bestellinformationen für folgende Produkte anfordern:\n\n'
      
      // Produktliste Tabellenformat
      content += 'Produktliste:\n'
      content += '┌' + '─'.repeat(70) + '┐\n'
      content += '│ Nr. │ Produktname              │ Menge │ Notizen      │\n'
      content += '├' + '─'.repeat(70) + '┤\n'
      
      items.value.forEach((item, index) => {
        const productName = item.product.name_en || item.product.name_zh
        const name = productName.length > 25 ? 
          productName.substring(0, 22) + '...' : 
          productName.padEnd(25, ' ')
        
        const quantity = item.quantity.toString().padEnd(5, ' ')
        const notes = (item.notes || '').length > 10 ? 
          (item.notes || '').substring(0, 7) + '...' : 
          (item.notes || '').padEnd(10, ' ')
        
        content += `│ ${(index + 1).toString().padEnd(3, ' ')} │ ${name} │ ${quantity} │ ${notes} │\n`
      })
      
      content += '└' + '─'.repeat(70) + '┘\n\n'
      
      // Gesamtmenge berechnen
      const totalQuantity = items.value.reduce((sum, item) => sum + item.quantity, 0)
      content += `Gesamt: ${totalQuantity} Produkte\n\n`
      
      content += 'Bitte geben Sie folgende Informationen an:\n'
      content += '1. Detaillierte Produktspezifikationen und technische Parameter\n'
      content += '2. Einzelpreis und Gesamtangebot\n'
      content += '3. Lieferzeitraum\n'
      content += '4. Mindestbestellmenge\n'
      content += '5. Zahlungsmethoden und -bedingungen\n\n'
      
      content += 'Ich freue mich auf Ihre Antwort. Vielen Dank!\n\n'
      content += 'Mit freundlichen Grüßen'
      
    } else if (currentLocale.startsWith('ru')) {
      content += 'Уважаемая команда продаж Linden Supply Chain Management:\n\n'
      content += 'Я хотел бы запросить информацию о ценах и заказе следующих продуктов:\n\n'
      
      // Формат таблицы списка продуктов
      content += 'Список продуктов:\n'
      content += '┌' + '─'.repeat(70) + '┐\n'
      content += '│ №  │ Наименование продукта     │ Кол-во │ Примечания   │\n'
      content += '├' + '─'.repeat(70) + '┤\n'
      
      items.value.forEach((item, index) => {
        const productName = item.product.name_en || item.product.name_zh
        const name = productName.length > 25 ? 
          productName.substring(0, 22) + '...' : 
          productName.padEnd(25, ' ')
        
        const quantity = item.quantity.toString().padEnd(5, ' ')
        const notes = (item.notes || '').length > 10 ? 
          (item.notes || '').substring(0, 7) + '...' : 
          (item.notes || '').padEnd(10, ' ')
        
        content += `│ ${(index + 1).toString().padEnd(2, ' ')} │ ${name} │ ${quantity} │ ${notes} │\n`
      })
      
      content += '└' + '─'.repeat(70) + '┘\n\n'
      
      // Рассчитать общее количество
      const totalQuantity = items.value.reduce((sum, item) => sum + item.quantity, 0)
      content += `Всего: ${totalQuantity} продуктов\n\n`
      
      content += 'Пожалуйста, предоставьте следующую информацию:\n'
      content += '1. Подробные спецификации продуктов и технические параметры\n'
      content += '2. Цена за единицу и общее предложение\n'
      content += '3. Сроки поставки\n'
      content += '4. Минимальный объем заказа\n'
      content += '5. Способы оплаты и условия\n\n'
      
      content += 'С нетерпением жду вашего ответа. Спасибо!\n\n'
      content += 'С уважением'
    } else {
      // 默认使用英文
      content += 'Dear Linden Supply Chain Management Sales Team:\n\n'
      content += 'I would like to request pricing and ordering information for the following products:\n\n'
      
      // Product list table format
      content += 'Product List:\n'
      content += '┌' + '─'.repeat(70) + '┐\n'
      content += '│ No. │ Product Name              │ Qty │ Notes         │\n'
      content += '├' + '─'.repeat(70) + '┤\n'
      
      items.value.forEach((item, index) => {
        const productName = item.product.name_en || item.product.name_zh
        const name = productName.length > 25 ? 
          productName.substring(0, 22) + '...' : 
          productName.padEnd(25, ' ')
        
        const quantity = item.quantity.toString().padEnd(3, ' ')
        const notes = (item.notes || '').length > 12 ? 
          (item.notes || '').substring(0, 9) + '...' : 
          (item.notes || '').padEnd(12, ' ')
        
        content += `│ ${(index + 1).toString().padEnd(3, ' ')} │ ${name} │ ${quantity} │ ${notes} │\n`
      })
      
      content += '└' + '─'.repeat(70) + '┘\n\n'
      
      // Calculate total quantity
      const totalQuantity = items.value.reduce((sum, item) => sum + item.quantity, 0)
      content += `Total: ${totalQuantity} products\n\n`
      
      content += 'Please provide the following information:\n'
      content += '1. Detailed product specifications and technical parameters\n'
      content += '2. Unit price and total quotation\n'
      content += '3. Delivery timeline\n'
      content += '4. Minimum order quantity\n'
      content += '5. Payment methods and terms\n\n'
      
      content += 'Looking forward to your reply. Thank you!\n\n'
      content += 'Best regards'
    }
    
    return content
  }

  // 初始化时加载购物车
  loadFromStorage()

  // 监听登录状态变化
  const authStore = useAuthStore()
  authStore.$subscribe(async () => {
    if (authStore.isLoggedIn) {
      // 用户登录时：合并本地购物车和服务器购物车
      await mergeWithServer()
    } else {
      // 用户退出时：清空购物车
      await clearCart()
    }
  })

  // 页面加载时的智能同步策略
  const initializeCart = async () => {
    const authStore = useAuthStore()
    
    // 1. 首先加载本地购物车
    loadFromStorage()
    
    // 2. 如果用户已登录，进行智能同步
    if (authStore.isLoggedIn) {
      try {
        // 检查本地购物车是否有内容
        if (items.value.length > 0) {
          // 有本地购物车内容，尝试与服务器合并
          await mergeWithServer()
        } else {
          // 没有本地内容，从服务器加载
          await loadFromServer()
        }
      } catch (error) {
        console.error('Failed to initialize cart from server:', error)
        // 如果服务器同步失败，保持本地数据
      }
    }
  }

  // 立即执行初始化
  initializeCart()

  return {
    items,
    isOpen,
    totalItems,
    addItem,
    removeItem,
    updateQuantity,
    updateNotes,
    clearCart,
    generateEmailContent,
    generateMessageContent,
    loadFromServer,
    syncToServer,
    mergeWithServer,
    initializeCart
  }
})