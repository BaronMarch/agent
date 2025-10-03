<script setup lang="ts">
import { onMounted } from 'vue'
import AppHeader from './components/AppHeader.vue'
import BreadcrumbNav from './components/BreadcrumbNav.vue'
import CartPanel from './components/CartPanel.vue'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()

// 应用启动时检查认证状态
onMounted(() => {
  authStore.checkAuth()
})
</script>

<template>
  <el-config-provider>
    <div id="app">
      <AppHeader />
      <BreadcrumbNav />
      <el-main>
        <router-view />
      </el-main>
      <el-footer class="app-footer">
        <p>&copy; 2024 XXX High-Tech. {{ $t('app.description') }}</p>
      </el-footer>
      
      <!-- 采购清单面板 -->
      <CartPanel />
    </div>
  </el-config-provider>
</template>

<style scoped>
#app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--background-white);
  color: var(--text-primary);
  width: 100vw;
  max-width: 100%;
  margin: 0;
  padding: 0;
  overflow-x: hidden;
}

.el-main {
  background: transparent;
  padding: 80px 0 0 0; /* Add top padding for fixed header */
  flex: 1;
}

.app-footer {
  text-align: center;
  padding: 2rem 1rem;
  background: var(--primary-black);
  margin-top: auto;
  border-top: 2px solid var(--primary-gold);
  color: var(--background-white);
}

.app-footer p {
  margin: 0;
  font-size: 0.9rem;
}
</style>
