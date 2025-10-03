<template>
  <el-card class="product-card" :body-style="{ padding: '0' }" @click="handleCardClick">
    <div class="product-image" @click.stop="handleImageClick">
      <img 
        :src="getProductImage(props.product) || '/placeholder-product.jpg'" 
        :alt="props.product.name_zh"
        @error="handleImageError"
      />
      <div v-if="props.product.is_featured" class="featured-badge">
        <el-icon><Star /></el-icon>
        {{ t('products.featured') }}
      </div>
    </div>
    
    <div class="product-content">
      <h3 class="product-name">{{ currentLanguage === 'zh-CN' ? props.product.name_zh : props.product.name_en }}</h3>
      
      <p class="product-description">
        {{ currentLanguage === 'zh-CN' ? props.product.description_zh : props.product.description_en }}
      </p>
      
      <div v-if="props.product.price" class="product-price">
        {{ t('products.price') }}: ¥{{ props.product.price }}
      </div>
      
      <div class="product-actions">
        <el-button 
          type="primary" 
          size="small"
          @click="$emit('view-details', product)"
        >
          {{ t('products.viewDetails') }}
        </el-button>
        
        <el-button 
          size="small" 
          @click="$emit('contact-about', product)"
        >
          {{ t('products.contact') }}
        </el-button>
      </div>
    </div>
  </el-card>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { Star } from '@element-plus/icons-vue'
import { type Product } from '@/services/products'

interface Props {
  product: Product
}

const props = defineProps<Props>()
const { locale, t } = useI18n()
const router = useRouter()

const currentLanguage = computed(() => locale.value)

const getProductImage = (product: Product) => {
  // 优先使用主图数据
  if (product.main_image_data?.file) {
    return getFullImageUrl(product.main_image_data.file)
  }
  
  // 其次使用图库第一张图片
  if (product.gallery_images && product.gallery_images.length > 0) {
    return getFullImageUrl(product.gallery_images[0].file)
  }
  
  return null
}

const getFullImageUrl = (imagePath: string) => {
  if (!imagePath) return null
  
  if (imagePath.startsWith('http')) {
    return imagePath
  }
  
  return `http://localhost:8000${imagePath}`
}

const handleImageError = (event: Event) => {
  const img = event.target as HTMLImageElement
  img.src = '/placeholder-product.jpg'
}

const handleCardClick = () => {
  console.log('Card clicked, navigating to:', `/products/${props.product.slug}`)
  router.push(`/products/${props.product.slug}`)
}

const handleImageClick = (event: Event) => {
  console.log('Image clicked, navigating to:', `/products/${props.product.slug}`)
  event.stopPropagation()
  router.push(`/products/${props.product.slug}`)
}

defineEmits<{
  'view-details': [product: Product]
  'contact-about': [product: Product]
}>()
</script>

<style scoped>
.product-card {
  border: 1px solid var(--border-color);
  border-radius: 12px;
  overflow: hidden;
  transition: all 0.3s ease;
  height: 100%;
  display: flex;
  flex-direction: column;
  cursor: pointer;
}

.product-card:hover {
  border-color: var(--primary-gold);
  box-shadow: 0 8px 25px rgba(212, 175, 55, 0.15);
  transform: translateY(-4px);
}

.product-image {
  position: relative;
  height: 200px;
  overflow: hidden;
  cursor: pointer;
}

.product-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.product-card:hover .product-image img {
  transform: scale(1.05);
}

.featured-badge {
  position: absolute;
  top: 12px;
  right: 12px;
  background: var(--primary-gold);
  color: var(--primary-black);
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 0.8rem;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 4px;
}

.product-content {
  padding: 1.5rem;
  flex: 1;
  display: flex;
  flex-direction: column;
}

.product-name {
  margin: 0 0 0.5rem 0;
  font-size: 1.2rem;
  font-weight: 600;
  color: var(--text-primary);
  line-height: 1.4;
}

.product-description {
  margin: 0 0 1rem 0;
  color: var(--text-secondary);
  font-size: 0.9rem;
  line-height: 1.5;
  flex: 1;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.product-price {
  margin: 0 0 1rem 0;
  font-size: 1.1rem;
  font-weight: 600;
  color: var(--primary-gold);
}

.product-actions {
  display: flex;
  gap: 0.5rem;
  margin-top: auto;
}

.product-actions .el-button {
  flex: 1;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .product-image {
    height: 160px;
  }
  
  .product-content {
    padding: 1rem;
  }
  
  .product-name {
    font-size: 1.1rem;
  }
  
  .product-actions {
    flex-direction: column;
  }
}

@media (max-width: 480px) {
  .product-image {
    height: 140px;
  }
  
  .product-content {
    padding: 0.8rem;
  }
  
  .product-name {
    font-size: 1rem;
  }
  
  .product-description {
    -webkit-line-clamp: 2;
  }
}
</style>