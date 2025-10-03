<template>
  <div class="breadcrumb-nav">
    <el-breadcrumb separator="/">
      <el-breadcrumb-item :to="{ path: '/' }">
        {{ $t('navigation.home') }}
      </el-breadcrumb-item>
      <el-breadcrumb-item 
        v-for="(item, index) in breadcrumbs" 
        :key="index"
        :to="item.path ? { path: item.path } : undefined"
      >
        {{ item.title }}
      </el-breadcrumb-item>
    </el-breadcrumb>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useI18n } from 'vue-i18n'

const route = useRoute()
const { t } = useI18n()

const breadcrumbs = computed(() => {
  const crumbs: Array<{ title: string; path?: string }> = []
  
  // 根据当前路由生成面包屑
  if (route.path === '/products') {
    crumbs.push({ title: t('navigation.products') })
  } else if (route.path === '/about') {
    crumbs.push({ title: t('navigation.about') })
  } else if (route.path === '/contact') {
    crumbs.push({ title: t('navigation.contact') })
  } else if (route.path.startsWith('/auth')) {
    crumbs.push({ 
      title: route.path.includes('login') ? t('auth.login.title') : t('auth.register.title') 
    })
  }
  
  return crumbs
})
</script>

<style scoped>
.breadcrumb-nav {
  padding: var(--spacing-md) 0;
  background: linear-gradient(90deg, rgba(212, 175, 55, 0.1), transparent);
  border-bottom: 1px solid var(--border-base);
}

.breadcrumb-nav :deep(.el-breadcrumb) {
  font-size: 14px;
}

.breadcrumb-nav :deep(.el-breadcrumb__item) {
  color: var(--text-regular);
}

.breadcrumb-nav :deep(.el-breadcrumb__item:last-child) {
  color: var(--primary-color);
  font-weight: 600;
}

.breadcrumb-nav :deep(.el-breadcrumb__separator) {
  color: var(--text-secondary);
  margin: 0 8px;
}

.breadcrumb-nav :deep(.el-breadcrumb__inner) {
  color: inherit;
  transition: var(--transition-base);
}

.breadcrumb-nav :deep(.el-breadcrumb__inner:hover) {
  color: var(--primary-color);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .breadcrumb-nav {
    padding: var(--spacing-sm) 0;
  }
  
  .breadcrumb-nav :deep(.el-breadcrumb) {
    font-size: 12px;
  }
}
</style>