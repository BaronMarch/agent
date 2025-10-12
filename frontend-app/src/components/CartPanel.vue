<template>
  <div class="cart-panel" :class="{ open: isOpen }">
    <div class="cart-header">
      <h3>{{ $t('cart.title') }}</h3>
      <el-button link @click="closePanel">
        <el-icon><Close /></el-icon>
      </el-button>
    </div>

    <div class="cart-content">
      <div v-if="items.length === 0" class="empty-cart">
        <el-icon><Document /></el-icon>
        <p>{{ $t('cart.empty') }}</p>
      </div>

      <div v-else class="cart-items">
        <div v-for="item in items" :key="item.product.id" class="cart-item">
          <div class="item-info">
            <h4>{{ item.product.name_zh }}</h4>
            <p class="item-specs" v-if="item.product.specifications_zh">
              {{ item.product.specifications_zh }}
            </p>
          </div>

          <div class="item-controls">
            <div class="quantity-control">
              <el-button 
                size="small" 
                @click="updateQuantity(item.product.id, item.quantity - 1)"
                :disabled="item.quantity <= 1"
              >
                -
              </el-button>
              <span class="quantity">{{ item.quantity }}</span>
              <el-button size="small" @click="updateQuantity(item.product.id, item.quantity + 1)">
                +
              </el-button>
            </div>

            <el-input
              v-model="item.notes"
              :placeholder="$t('cart.notesPlaceholder')"
              size="small"
              @change="updateNotes(item.product.id, item.notes || '')"
            />

            <el-button 
              type="danger" 
              link 
              @click="removeItem(item.product.id)"
              :title="$t('cart.remove')"
            >
              <el-icon><Delete /></el-icon>
            </el-button>
          </div>
        </div>
      </div>
    </div>

    <div v-if="items.length > 0" class="cart-actions">
      <el-button type="primary" @click="sendEmail" class="action-btn">
        <el-icon><Message /></el-icon>
        {{ $t('cart.sendEmail') }}
      </el-button>

      <el-button @click="copyToClipboard" class="action-btn">
        <el-icon><DocumentCopy /></el-icon>
        {{ $t('cart.copyContent') }}
      </el-button>

      <el-button @click="openMessageForm" class="action-btn">
        <el-icon><ChatDotRound /></el-icon>
        {{ $t('cart.leaveMessage') }}
      </el-button>

      <el-button type="danger" link @click="clearCart">
        {{ $t('cart.clearAll') }}
      </el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { storeToRefs } from 'pinia'
import { onMounted, onUnmounted } from 'vue'
import { useCartStore } from '@/stores/cart'
import { useRouter } from 'vue-router'
import { Close, Document, Delete, Message, ChatDotRound, DocumentCopy } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const cartStore = useCartStore()
const router = useRouter()
const { items, isOpen } = storeToRefs(cartStore)
const { removeItem, updateQuantity, updateNotes, clearCart, generateEmailContent } = cartStore

// 点击外部关闭购物车
const handleClickOutside = (event: MouseEvent) => {
  const cartPanel = document.querySelector('.cart-panel')
  const cartButton = document.querySelector('.cart-btn')
  
  if (isOpen.value && 
      cartPanel && 
      !cartPanel.contains(event.target as Node) &&
      cartButton &&
      !cartButton.contains(event.target as Node)) {
    closePanel()
  }
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
})

const closePanel = () => {
  cartStore.isOpen = false
}

const sendEmail = () => {
  const subject = '产品询价 - 灵动供应链管理有限公司'
  const body = generateEmailContent()
  const email = 'sales@lindensct.com'
  
  window.location.href = `mailto:${email}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`
}

const openMessageForm = () => {
  // 这里会触发打开留言表单，并将采购清单内容预填充
  // 需要与留言组件通信
  const messageContent = cartStore.generateMessageContent()
  const totalItems = items.value.reduce((total, item) => total + item.quantity, 0)
  
  // 使用localStorage存储采购清单内容
  localStorage.setItem('cartMessageContent', messageContent)
  localStorage.setItem('cartTotalItems', totalItems.toString())
  
  // 跳转到联系页面
  router.push('/contact')
  closePanel()
}

const copyToClipboard = async () => {
  const messageContent = cartStore.generateMessageContent()
  try {
    await navigator.clipboard.writeText(messageContent)
    ElMessage.success('采购清单内容已复制到剪贴板')
  } catch (error) {
    console.error('复制失败:', error)
    ElMessage.error('复制失败，请手动复制内容')
  }
}
</script>

<style scoped lang="scss">
.cart-panel {
  position: fixed;
  top: 0;
  right: -400px;
  width: 400px;
  height: 100vh;
  background: white;
  box-shadow: -2px 0 10px rgba(0, 0, 0, 0.1);
  transition: right 0.3s ease;
  z-index: 1000;
  display: flex;
  flex-direction: column;

  &.open {
    right: 0;
  }
}

.cart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  border-bottom: 1px solid #e5e7eb;
  background: #f8fafc;

  h3 {
    margin: 0;
    color: #1f2937;
  }
}

.cart-content {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
}

.empty-cart {
  text-align: center;
  color: #6b7280;
  padding: 60px 20px;

  .el-icon {
    font-size: 48px;
    margin-bottom: 16px;
    color: #d1d5db;
  }

  p {
    margin: 0;
    font-size: 14px;
  }
}

.cart-items {
  .cart-item {
    padding: 16px 0;
    border-bottom: 1px solid #f3f4f6;

    &:last-child {
      border-bottom: none;
    }
  }

  .item-info {
    h4 {
      margin: 0 0 8px 0;
      color: #1f2937;
      font-size: 14px;
      font-weight: 500;
    }

    .item-specs {
      margin: 0;
      color: #6b7280;
      font-size: 12px;
      line-height: 1.4;
    }
  }

  .item-controls {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-top: 12px;

    .quantity-control {
      display: flex;
      align-items: center;
      gap: 8px;

      .quantity {
        min-width: 30px;
        text-align: center;
        font-weight: 500;
      }
    }

    .el-input {
      flex: 1;
      min-width: 120px;
    }
  }
}

.cart-actions {
  padding: 20px;
  border-top: 1px solid #e5e7eb;
  display: flex;
  flex-direction: column;
  gap: 12px;

  .action-btn {
    width: 100%;
  }
}

@media (max-width: 768px) {
  .cart-panel {
    width: 100vw;
    right: -100vw;
  }
}
</style>