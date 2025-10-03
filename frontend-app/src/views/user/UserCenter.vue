<template>
  <div class="user-center">
    <el-container>
      <el-aside width="250px" class="user-sidebar">
        <div class="user-profile">
          <el-avatar :size="80" :src="userStore.user?.avatar || '/avatars/default-avatar.png'" />
          <h3>{{ userStore.user?.name || userStore.user?.email }}</h3>
          <p class="user-role">{{ $t(`user.roles.${userStore.user?.role || 'customer'}`) }}</p>
        </div>
        
        <el-menu
          :default-active="activeMenu"
          class="user-menu"
          @select="handleMenuSelect"
        >
          <el-menu-item index="profile">
            <el-icon><User /></el-icon>
            <span>{{ $t('user.menu.profile') }}</span>
          </el-menu-item>
          <el-menu-item index="security">
            <el-icon><Lock /></el-icon>
            <span>{{ $t('user.menu.security') }}</span>
          </el-menu-item>
          <el-menu-item index="messages">
            <el-icon><Message /></el-icon>
            <span>{{ $t('user.menu.messages') }}</span>
          </el-menu-item>
        </el-menu>
      </el-aside>
      
      <el-main class="user-content">
        <router-view />
      </el-main>
    </el-container>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { User, Lock, Message } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const userStore = useAuthStore()

const activeMenu = computed(() => {
  return route.name?.toString().replace('User', '').toLowerCase() || 'profile'
})

const handleMenuSelect = (index: string) => {
  // 直接跳转到路径，而不是使用路由名
  router.push(`/user/${index}`)
}

onMounted(() => {
  if (!userStore.isAuthenticated) {
    router.push('/login')
  }
})
</script>

<style scoped>
.user-center {
  min-height: calc(100vh - var(--header-height));
  background: var(--bg-page);
}

.user-sidebar {
  background: white;
  border-right: 1px solid var(--border-color);
  padding: var(--spacing-lg);
}

.user-profile {
  text-align: center;
  margin-bottom: var(--spacing-xl);
  padding-bottom: var(--spacing-lg);
  border-bottom: 1px solid var(--border-color);
}

.user-profile h3 {
  margin: var(--spacing-md) 0 var(--spacing-xs);
  color: var(--text-primary);
  font-size: 1.2rem;
}

.user-role {
  color: var(--text-secondary);
  font-size: 0.9rem;
  margin: 0;
}

.user-menu {
  border: none;
}

.user-menu .el-menu-item {
  height: 48px;
  line-height: 48px;
  margin: var(--spacing-xs) 0;
  border-radius: var(--border-radius);
}

.user-menu .el-menu-item.is-active {
  background: linear-gradient(135deg, var(--primary-color), #79bbff);
  color: white !important;
}

.user-content {
  padding: var(--spacing-xl);
  background: white;
  margin: var(--spacing-xl);
  border-radius: var(--border-radius-lg);
  box-shadow: var(--shadow-lg);
}

@media (max-width: 768px) {
  .user-sidebar {
    width: 100% !important;
    border-right: none;
    border-bottom: 1px solid var(--border-color);
  }
  
  .user-content {
    margin: var(--spacing-md);
    padding: var(--spacing-lg);
  }
}
</style>