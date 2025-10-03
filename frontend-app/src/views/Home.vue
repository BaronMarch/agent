<template>
  <div class="home">
    <el-container>
      <el-main>
        <!-- 轮播 Banner -->
        <HeroCarousel />
        
      </el-main>
    </el-container>
  </div>
</template>

<script setup lang="ts">
import HeroCarousel from '@/components/HeroCarousel.vue'
</script>

<style scoped>
.home {
  min-height: calc(100vh - var(--header-height));
  background: var(--bg-page);
}

.value-section {
  padding: var(--spacing-xxl) var(--spacing-md);
  max-width: var(--content-max-width);
  margin: 0 auto;
}

.section-header {
  text-align: center;
  margin-bottom: var(--spacing-xl);
}

.section-header h2 {
  font-size: 2.5rem;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: var(--spacing-md);
}

.section-description {
  font-size: 1.2rem;
  color: var(--text-secondary);
  max-width: 600px;
  margin: 0 auto;
  line-height: 1.6;
}

.features {
  margin-top: var(--spacing-xl);
}

.feature-card {
  height: auto;
  text-align: center;
  border: none;
  border-radius: var(--border-radius-lg);
  box-shadow: var(--shadow-lg);
  transition: var(--transition-base);
  background: white;
  padding: var(--spacing-lg);
  margin-bottom: var(--spacing-md);
}

.feature-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-xl);
}

.feature-card :deep(.el-card__header) {
  border-bottom: none;
  padding-bottom: 0;
}

.feature-card h3 {
  margin: 0 0 var(--spacing-sm) 0;
  color: var(--primary-color);
  font-weight: 600;
  font-size: 1.2rem;
}

.feature-card p {
  color: var(--text-regular);
  margin-bottom: var(--spacing-md);
  line-height: 1.6;
}

.feature-card .el-button {
  background: linear-gradient(135deg, #d4af37, #f8e3a1);
  border: none;
  border-radius: var(--border-radius);
  padding: var(--spacing-sm) var(--spacing-lg);
  font-weight: 500;
  transition: var(--transition-base);
  box-shadow: 0 2px 8px rgba(212, 175, 55, 0.3);
}

.feature-card .el-button:hover {
  transform: translateY(-1px);
  box-shadow: var(--shadow-md);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .hero-section {
    padding: var(--spacing-xl) var(--spacing-sm);
  }
  
  .hero-section h1 {
    font-size: 2rem;
  }
  
  .description {
    font-size: 1.1rem;
  }
  
  .features {
    margin-top: -var(--spacing-lg);
  }
  
  .el-col {
    margin-bottom: var(--spacing-md);
  }
}

@media (max-width: 480px) {
  .hero-section h1 {
    font-size: 1.8rem;
  }
  
  .description {
    font-size: 1rem;
  }
  
  .feature-card {
    padding: var(--spacing-md);
  }
}
</style>