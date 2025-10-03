<template>
  <el-header class="app-header">
    <div class="header-content">
      <div class="logo">
        <h2>常州灵动供应链管理有限公司</h2>
        <p class="logo-en">LINDEN SCM CO,.LTD</p>
      </div>
      
      <el-menu 
        mode="horizontal" 
        :default-active="activeMenu"
        router
        class="navigation"
      >
        <el-menu-item index="/">
          {{ $t('navigation.home') }}
        </el-menu-item>
        <el-menu-item index="/products">
          {{ $t('navigation.products') }}
        </el-menu-item>
        <el-menu-item index="/about">
          {{ $t('navigation.about') }}
        </el-menu-item>
        <el-menu-item index="/contact">
          {{ $t('navigation.contact') }}
        </el-menu-item>
      </el-menu>
      
      <div class="header-actions">
        <div v-if="isLoggedIn" class="user-info">
          <div class="user-profile" @click="goToUserCenter">
            <el-avatar 
              v-if="userAvatar" 
              :src="userAvatar" 
              :size="32" 
              class="user-avatar"
            />
            <el-avatar 
              v-else 
              :size="32" 
              class="user-avatar"
            >
              {{ userName.charAt(0).toUpperCase() }}
            </el-avatar>
            <span class="welcome-text">{{ userName }}</span>
          </div>
          <el-dropdown trigger="click" class="user-dropdown">
            <span class="el-dropdown-link">
              <el-icon><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item @click="logout">
                  <el-icon><SwitchButton /></el-icon>
                  退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
        
        <div v-else class="auth-buttons">
          <el-button link @click="goToLogin" class="auth-btn">
            {{ $t('auth.login.title') }}
          </el-button>
          <el-button type="primary" link @click="goToRegister" class="auth-btn">
            {{ $t('auth.register.title') }}
          </el-button>
        </div>
        
        <LanguageSwitcher />
        
        <el-button link @click="toggleCart" class="cart-btn">
          <el-icon><Document /></el-icon>
          <span class="cart-badge" v-if="cartCount > 0">{{ cartCount }}</span>
          <span class="cart-text">{{ $t('cart.purchaseOrder') }}</span>
        </el-button>
      </div>
    </div>
  </el-header>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Document, ArrowDown, SwitchButton } from '@element-plus/icons-vue'
import LanguageSwitcher from './LanguageSwitcher.vue'
import { useCartStore } from '@/stores/cart'
import { useAuthStore } from '@/stores/auth'
import { authService } from '@/services/auth'

const route = useRoute()
const router = useRouter()
const cartStore = useCartStore()
const authStore = useAuthStore()

const activeMenu = computed(() => route.path)
const cartCount = computed(() => cartStore.totalItems)
const isLoggedIn = computed(() => authStore.isLoggedIn)
const userName = computed(() => {
  const user = authStore.user
  if (!user) return ''
  
  // 直接显示username
  return user.username || ''
})
const userAvatar = computed(() => authStore.user?.avatar)

const toggleCart = () => {
  cartStore.isOpen = !cartStore.isOpen
}

const goToLogin = () => {
  router.push('/login')
}

const goToRegister = () => {
  router.push('/register')
}

const goToUserCenter = () => {
  router.push('/user')
}

const logout = async () => {
  try {
    await authService.logout()
    await authStore.clearAuth()
    router.push('/')
  } catch (error) {
    console.error('Logout failed:', error)
  }
}
</script>

<style scoped>
.app-header {
  background: var(--primary-black);
  border-bottom: 2px solid var(--primary-gold);
  height: 80px; /* Increased by 15% from 70px */
  display: flex;
  align-items: center;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 1000;
}

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
  max-width: 1400px; /* 增加最大宽度 */
  margin: 0 auto;
  padding: 0 1rem;
}

.logo {
  position: absolute;
  left: 0.5rem; /* 向左移动logo */
  top: 50%;
  transform: translateY(-50%);
  z-index: 1001;
}

.logo h2 {
  margin: 0;
  background: linear-gradient(
    135deg, 
    #000000 0%, 
    #1a1a1a 20%, 
    #333333 40%, 
    #d4af37 60%, 
    #b8860b 80%, 
    #000000 100%
  );
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  font-weight: 700;
  font-size: 0.96rem; /* 减少20% */
  letter-spacing: 1px;
  line-height: 1.2;
  text-shadow: 
    0 0 8px rgba(212, 175, 55, 0.3),
    0 0 16px rgba(184, 134, 11, 0.2),
    0 0 24px rgba(139, 69, 19, 0.1);
  position: relative;
  animation: 
    black-gold-shine 4s ease-in-out infinite,
    text-move-x 8s ease-in-out infinite alternate,
    text-move-y 6s ease-in-out infinite alternate;
}

.logo-en {
  margin: 0;
  background: linear-gradient(
    135deg, 
    #000000 0%, 
    #1a1a1a 20%, 
    #333333 40%, 
    #d4af37 60%, 
    #b8860b 80%, 
    #000000 100%
  );
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  font-size: 0.96rem; /* 减少20% */
  font-weight: 600;
  letter-spacing: 0.5px;
  text-shadow: 
    0 0 8px rgba(212, 175, 55, 0.3),
    0 0 16px rgba(184, 134, 11, 0.2),
    0 0 24px rgba(139, 69, 19, 0.1);
  position: relative;
  animation: 
    black-gold-shine 4s ease-in-out infinite alternate,
    text-move-x 7s ease-in-out infinite alternate-reverse,
    text-move-y 5s ease-in-out infinite alternate;
}

@keyframes black-gold-shine {
  0%, 100% {
    filter: brightness(0.8) contrast(1.2) hue-rotate(0deg);
    text-shadow: 
      0 0 8px rgba(212, 175, 55, 0.3),
      0 0 16px rgba(184, 134, 11, 0.2),
      0 0 24px rgba(139, 69, 19, 0.1);
  }
  25% {
    filter: brightness(1) contrast(1.4) hue-rotate(2deg);
    text-shadow: 
      0 0 12px rgba(212, 175, 55, 0.5),
      0 0 24px rgba(184, 134, 11, 0.3),
      0 0 36px rgba(139, 69, 19, 0.2),
      0 0 48px rgba(0, 0, 0, 0.1);
  }
  50% {
    filter: brightness(1.1) contrast(1.5) hue-rotate(-2deg);
    text-shadow: 
      0 0 16px rgba(212, 175, 55, 0.6),
      0 0 32px rgba(184, 134, 11, 0.4),
      0 0 48px rgba(139, 69, 19, 0.3),
      0 0 64px rgba(0, 0, 0, 0.2);
  }
  75% {
    filter: brightness(0.9) contrast(1.3) hue-rotate(1deg);
    text-shadow: 
      0 0 10px rgba(212, 175, 55, 0.4),
      0 0 20px rgba(184, 134, 11, 0.3),
      0 0 30px rgba(139, 69, 19, 0.2);
  }
}

@keyframes text-move-x {
  0%, 100% {
    transform: translateX(-3px);
  }
  50% {
    transform: translateX(3px);
  }
}

@keyframes text-move-y {
  0%, 100% {
    transform: translateY(-2px);
  }
  50% {
    transform: translateY(2px);
  }
}

/* Multi-directional spotlight effects */
.logo::before {
  content: '';
  position: absolute;
  top: -15px;
  left: -25px;
  right: -25px;
  bottom: -15px;
  background: radial-gradient(
    ellipse at 30% 30%,
    rgba(0, 0, 0, 0.2) 0%,
    rgba(212, 175, 55, 0.1) 30%,
    transparent 70%
  );
  z-index: -1;
  animation: spotlight-move-3d 12s ease-in-out infinite;
}

.logo::after {
  content: '';
  position: absolute;
  top: -15px;
  left: -25px;
  right: -25px;
  bottom: -15px;
  background: radial-gradient(
    ellipse at 70% 70%,
    rgba(212, 175, 55, 0.15) 0%,
    rgba(0, 0, 0, 0.1) 30%,
    transparent 70%
  );
  z-index: -1;
  animation: spotlight-move-3d-reverse 10s ease-in-out infinite;
}

@keyframes spotlight-move-3d {
  0% {
    transform: translate(-10px, -8px) scale(0.8);
    opacity: 0.6;
  }
  25% {
    transform: translate(15px, -5px) scale(1.1);
    opacity: 0.8;
  }
  50% {
    transform: translate(8px, 12px) scale(0.9);
    opacity: 0.7;
  }
  75% {
    transform: translate(-12px, 6px) scale(1.2);
    opacity: 0.9;
  }
  100% {
    transform: translate(-10px, -8px) scale(0.8);
    opacity: 0.6;
  }
}

@keyframes spotlight-move-3d-reverse {
  0% {
    transform: translate(10px, 8px) scale(1.2);
    opacity: 0.7;
  }
  25% {
    transform: translate(-15px, 5px) scale(0.9);
    opacity: 0.9;
  }
  50% {
    transform: translate(-8px, -12px) scale(1.1);
    opacity: 0.8;
  }
  75% {
    transform: translate(12px, -6px) scale(0.8);
    opacity: 0.6;
  }
  100% {
    transform: translate(10px, 8px) scale(1.2);
    opacity: 0.7;
  }
}

.navigation {
  border-bottom: none !important;
  flex: 1;
  justify-content: flex-start; /* 改为左对齐 */
  background: transparent !important;
  display: flex;
  margin-left: 160px; /* 减少左侧留白 */
  padding-left: 0.5rem; /* 减少左侧内边距 */
}

.navigation :deep(.el-menu--horizontal) {
  display: flex;
  justify-content: flex-start; /* 改为左对齐 */
  width: auto; /* 改为自动宽度 */
  gap: 0.75rem; /* 减少间距 */
}

.navigation :deep(.el-menu-item) {
  font-weight: 500;
  font-size: 0.85rem; /* 减小字体大小以适应长文本 */
  transition: all 0.3s ease;
  border-radius: 6px;
  margin: 0; /* 移除margin，使用gap控制间距 */
  color: var(--background-white) !important;
  white-space: nowrap;
  min-width: max-content; /* 确保任何语言都不会被截断 */
}

.navigation :deep(.el-menu-item:hover) {
  background: rgba(212, 175, 55, 0.1);
  color: var(--primary-gold) !important;
}

.navigation :deep(.el-menu-item.is-active) {
  background: var(--primary-gold);
  color: var(--primary-black) !important;
  border-radius: 6px;
  font-weight: 600;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 2.5rem; /* 增加间距为原来的5倍 */
  margin-left: auto; /* 将操作按钮推到最右侧 */
}

.cart-btn {
  position: relative;
  margin: 0;
  padding: 0.4rem;
  border-radius: 6px;
  transition: all 0.3s ease;
  font-size: 1.1rem;
}

.cart-badge {
  position: absolute;
  top: -5px;
  right: -5px;
  background: #f56c6c;
  color: white;
  border-radius: 50%;
  width: 18px;
  height: 18px;
  font-size: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
}

.auth-btn {
  margin: 0;
  padding: 0.4rem 0.8rem; /* 减小按钮尺寸 */
  font-weight: 500;
  border-radius: 6px;
  transition: all 0.3s ease;
  font-size: 0.9rem; /* 减小字体大小 */
}

.auth-btn:first-child {
  color: var(--background-white);
  border: 1px solid var(--primary-gold);
  background: transparent;
}

.auth-btn:first-child:hover {
  color: var(--primary-gold);
  border-color: var(--primary-gold);
  background: rgba(212, 175, 55, 0.1);
}

.auth-btn:last-child {
  background: var(--primary-gold);
  border: none;
  color: var(--primary-black);
  font-weight: 600;
}

.auth-btn:last-child:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(212, 175, 55, 0.3);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .header-content {
    padding: 0 0.5rem;
  }
  
  .logo h2 {
    font-size: 1.2rem;
  }
  
  .navigation {
    display: none;
  }
  
  .header-actions {
    gap: 0.5rem;
  }
  
  .auth-btn {
    padding: 0.4rem 0.8rem;
    font-size: 0.9rem;
  }
}

.user-info {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-right: 0.5rem;
  padding: 0.25rem 0.5rem;
  border-radius: 6px;
  transition: background-color 0.3s ease;
}

.user-info:hover {
  background: rgba(255, 255, 255, 0.1);
}

.user-profile {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  cursor: pointer;
  transition: opacity 0.3s ease;
}

.user-profile:hover {
  opacity: 0.8;
}

.user-avatar {
  flex-shrink: 0;
}

.user-dropdown {
  cursor: pointer;
  color: var(--primary-gold);
  display: flex;
  align-items: center;
}

.el-dropdown-link {
  display: flex;
  align-items: center;
}

.welcome-text {
  color: var(--primary-gold);
  font-size: 0.9rem;
  font-weight: 500;
}

.auth-buttons {
  display: flex;
  gap: 2.5rem; /* 增加间距为原来的5倍 */
}

@media (max-width: 480px) {
  .logo h2 {
    font-size: 1rem;
  }
  
  .auth-btn span {
    display: none;
  }
  
  .auth-btn:first-child::before {
    content: '登录';
  }
  
  .auth-btn:last-child::before {
    content: '注册';
  }
  
  .welcome-text {
    display: none;
  }
  
  .user-dropdown {
    display: none;
  }
}
</style>