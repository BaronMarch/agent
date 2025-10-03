<template>
  <div class="product-detail">
    <el-container>
      <el-main>
        <!-- 面包屑导航 -->
        <BreadcrumbNav 
          :items="breadcrumbItems" 
          class="breadcrumb-nav"
        />
        
        <el-alert 
          :title="$t('common.loading')" 
          type="info"
          :closable="false"
          v-if="loading"
        />
        
        <el-empty 
          :description="$t('common.error')" 
          v-if="error"
        />
        
        <div class="product-detail-content" v-if="!loading && !error && product">
          <el-row :gutter="40">
            <!-- 产品图片 -->
            <el-col :span="12">
              <div class="product-image-container">
                <!-- 主图 -->
                <div class="main-image" v-if="(getProductMainImage(product) || hasGalleryImages) && !imageLoadError">
                  <div class="image-loading" v-if="imageLoading">
                    <el-icon class="loading-icon"><Picture /></el-icon>
                    <span>{{ $t('common.loading') }}</span>
                  </div>
                  <img 
                    :src="currentImage" 
                    :alt="getProductName(product)" 
                    @error="handleImageError" 
                    @load="handleImageLoad"
                    @loadstart="handleImageLoadStart"
                    v-show="!imageLoading"
                  />
                </div>
                <div class="image-placeholder" v-if="!getProductMainImage(product) && !hasGalleryImages">
                  <el-icon><Picture /></el-icon>
                  <p>{{ $t('products.noImage') }}</p>
                </div>
                
                <!-- 图库缩略图 -->
                <div class="gallery-thumbnails" v-if="hasGalleryImages">
                  <div 
                    v-for="(img, index) in product.gallery_images" 
                    :key="img.id"
                    class="thumbnail"
                    :class="{ active: currentImageIndex === index }"
                    @click="selectGalleryImage(index)"
                  >
                    <img :src="getFullImageUrl(img.file)" :alt="img.name" loading="lazy" />
                  </div>
                </div>
                
                <!-- 图片导航按钮 -->
                <div class="image-navigation" v-if="hasGalleryImages && product.gallery_images!.length > 1">
                  <el-button 
                    size="small" 
                    :disabled="currentImageIndex === 0"
                    @click="prevImage"
                  >
                    <el-icon><ArrowLeft /></el-icon>
                  </el-button>
                  <span class="image-counter">
                    {{ currentImageIndex + 1 }} / {{ product.gallery_images!.length }}
                  </span>
                  <el-button 
                    size="small" 
                    :disabled="currentImageIndex === product.gallery_images!.length - 1"
                    @click="nextImage"
                  >
                    <el-icon><ArrowRight /></el-icon>
                  </el-button>
                </div>
              </div>
            </el-col>
            
            <!-- 产品信息 -->
            <el-col :span="12">
              <div class="product-info">
                <h1 class="product-title">{{ getProductName(product) }}</h1>
                
                <div class="product-meta">
                  <el-tag 
                    type="primary" 
                    class="category-tag"
                  >
                    {{ product.category_name }}
                  </el-tag>
                  
                  <el-tag 
                    type="success" 
                    v-if="product.is_featured"
                    class="featured-tag"
                  >
                    {{ $t('products.featured') }}
                  </el-tag>
                </div>
                
                <div class="product-price" v-if="product.price">
                  <span class="price-label">{{ $t('products.price') }}:</span>
                  <span class="price-value">¥{{ product.price }}</span>
                </div>
                
                <div class="product-description">
                  <h3>{{ $t('products.description') }}</h3>
                  <p>{{ getProductDescription(product) }}</p>
                </div>
                
                <div class="product-specifications" v-if="getProductSpecificationsText(product)">
                  <h3>{{ $t('products.specificationsLabel') }}</h3>
                  <p>{{ getProductSpecificationsText(product) }}</p>
                </div>
                
                <div class="product-actions">
                  <el-button 
                    type="primary" 
                    size="large"
                    @click="addToCart"
                    class="cart-btn"
                  >
                    <el-icon><ShoppingCart /></el-icon>
                    {{ $t('cart.addToCart') }}
                  </el-button>
                  
                  <el-button 
                    type="primary" 
                    size="large"
                    @click="contactAboutProduct"
                    class="contact-btn"
                  >
                    {{ $t('contact.submit') }}
                  </el-button>
                  
                  <el-button 
                    type="default" 
                    size="large"
                    @click="goBack"
                  >
                    {{ $t('common.back') }}
                  </el-button>
                </div>
              </div>
            </el-col>
          </el-row>
          
          <!-- 相关产品 -->
          <div class="related-products" v-if="relatedProducts.length > 0">
            <h2>{{ $t('products.relatedProducts') }}</h2>
            <el-row :gutter="20">
              <el-col 
                :span="8" 
                v-for="relatedProduct in relatedProducts" 
                :key="relatedProduct.id"
              >
                <el-card 
                  class="related-product-card"
                  @click="viewProductDetail(relatedProduct)"
                >
                  <template #header>
                    <h4>{{ getProductName(relatedProduct) }}</h4>
                  </template>
                  <div class="related-product-image" v-if="getProductMainImage(relatedProduct)">
                    <img :src="getProductMainImage(relatedProduct)" :alt="getProductName(relatedProduct)" loading="lazy" />
                  </div>
                  <div class="related-image-placeholder" v-else>
                    <el-icon><Picture /></el-icon>
                  </div>
                  <p class="related-product-price" v-if="relatedProduct.price">
                    ¥{{ relatedProduct.price }}
                  </p>
                </el-card>
              </el-col>
            </el-row>
          </div>
        </div>
      </el-main>
    </el-container>
    
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Picture, ArrowLeft, ArrowRight, ShoppingCart } from '@element-plus/icons-vue'
import { productService, type Product, type ProductCategory, type ProductImage } from '@/services/products'
import { useI18n } from 'vue-i18n'
import BreadcrumbNav from '@/components/BreadcrumbNav.vue'
import { useCartStore } from '@/stores/cart'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const { locale } = useI18n()
const cartStore = useCartStore()

const product = ref<Product | null>(null)
const relatedProducts = ref<Product[]>([])
const categories = ref<ProductCategory[]>([])
const loading = ref(true)
const error = ref(false)
const imageLoadError = ref(false)
const imageLoading = ref(false)
const currentImageIndex = ref(0)

// 计算属性
const hasGalleryImages = computed(() => {
  return product.value?.gallery_images && product.value.gallery_images.length > 0
})

const currentImage = computed(() => {
  if (!product.value) return ''
  
  // 如果有图库图片，显示当前选中的图库图片
  if (hasGalleryImages.value && product.value.gallery_images) {
    const image = product.value.gallery_images[currentImageIndex.value]
    return image?.file ? getFullImageUrl(image.file) : ''
  }
  
  // 否则显示主图
  return getProductMainImage(product.value)
})


// 面包屑导航项
const breadcrumbItems = computed(() => [
  { title: 'Home', path: '/' },
  { title: 'Products', path: '/products' },
  { title: product.value ? getProductName(product.value) : 'Loading...' }
])

// 获取产品名称
const getProductName = (product: Product) => {
  if (locale.value === 'zh-CN') {
    return product.name_zh
  } else if (locale.value === 'de-DE') {
    return product.name_en // 德语使用英文名称
  } else if (locale.value === 'ru-RU') {
    return product.name_en // 俄语使用英文名称
  } else {
    return product.name_en
  }
}

// 获取产品描述
const getProductDescription = (product: Product) => {
  if (locale.value === 'zh-CN') {
    return product.description_zh
  } else if (locale.value === 'de-DE') {
    return product.description_de || product.description_en
  } else if (locale.value === 'ru-RU') {
    return product.description_ru || product.description_en
  } else {
    return product.description_en
  }
}

// 获取产品主图
const getProductMainImage = (product: Product) => {
  if (product.main_image_data && product.main_image_data.file) {
    return getFullImageUrl(product.main_image_data.file)
  }
  return ''
}


// 获取产品规格文本
const getProductSpecificationsText = (product: Product) => {
  let specsText
  if (locale.value === 'zh-CN') {
    specsText = product.specifications_zh
  } else if (locale.value === 'de-DE') {
    specsText = product.specifications_de || product.specifications_en
  } else if (locale.value === 'ru-RU') {
    specsText = product.specifications_ru || product.specifications_en
  } else {
    specsText = product.specifications_en
  }
  
  return specsText || ''
}


// 查看相关产品
const viewProductDetail = (product: Product) => {
  console.log('Navigating to product:', product.name_zh, 'slug:', product.slug)
  router.push({ name: 'ProductDetail', params: { slug: product.slug } })
}

// 联系关于产品
const contactAboutProduct = () => {
  router.push({ 
    name: 'Contact', 
    query: { product: product.value ? getProductName(product.value) : '' }
  })
}

// 处理图片加载错误
const handleImageError = () => {
  imageLoadError.value = true
  imageLoading.value = false
}

const handleImageLoad = () => {
  imageLoading.value = false
  imageLoadError.value = false
}

const handleImageLoadStart = () => {
  imageLoading.value = true
}

// 图片导航方法
const selectGalleryImage = (index: number) => {
  currentImageIndex.value = index
  preloadAdjacentImages()
}

// 预加载相邻图片
const preloadAdjacentImages = () => {
  if (!product.value?.gallery_images) return
  
  const images = product.value.gallery_images
  const currentIndex = currentImageIndex.value
  
  // 预加载前一张和后一张图片
  const indicesToPreload = []
  if (currentIndex > 0) indicesToPreload.push(currentIndex - 1)
  if (currentIndex < images.length - 1) indicesToPreload.push(currentIndex + 1)
  
  indicesToPreload.forEach(index => {
    const img = new Image()
    img.src = getFullImageUrl(images[index].file)
  })
}

const prevImage = () => {
  if (currentImageIndex.value > 0) {
    currentImageIndex.value--
    preloadAdjacentImages()
  }
}

const nextImage = () => {
  if (product.value?.gallery_images && 
      currentImageIndex.value < product.value.gallery_images.length - 1) {
    currentImageIndex.value++
    preloadAdjacentImages()
  }
}


// 添加到采购清单
const addToCart = () => {
  if (!product.value) return
  
  cartStore.addItem(product.value, 1)
  ElMessage.success({
    message: locale.value === 'zh-CN' ? '产品已加入采购清单' : 'Product added to cart',
    duration: 2000
  })
}

// 返回上一页
const goBack = () => {
  router.back()
}

// 获取完整图片URL
const getFullImageUrl = (imagePath: string | undefined) => {
  if (!imagePath) return ''
  
  // 如果已经是完整URL，直接返回
  if (imagePath.startsWith('http')) {
    return imagePath
  }
  
  // 如果是相对路径，添加后端基础URL
  return `http://localhost:8000${imagePath}`
}

// 加载产品详情
const loadProductDetail = async () => {
  try {
    loading.value = true
    const slug = route.params.slug as string
    
    // 直接使用slug获取产品详情
    const productData = await productService.getProductBySlug(slug)
    product.value = productData
    
    // 获取相关产品（同分类的其他产品）
    const allProducts = await productService.getProducts()
    relatedProducts.value = allProducts
      .filter(p => p.id !== productData.id && p.category === productData.category)
      .slice(0, 3)
    console.log('Related products:', relatedProducts.value.map(p => ({ name: p.name_zh, slug: p.slug, category: p.category })))

    // 获取分类数据
    categories.value = await productService.getCategories()
    
    loading.value = false
    
  } catch (err: any) {
    console.error('Error loading product detail:', err)
    
    // 如果通过slug访问失败，尝试通过ID访问（向后兼容）
    try {
      const productId = parseInt(route.params.slug as string)
      if (!isNaN(productId)) {
        const productData = await productService.getProductById(productId)
        product.value = productData
        
        // 获取相关产品
        const allProducts = await productService.getProducts()
        relatedProducts.value = allProducts
          .filter(p => p.id !== productData.id && p.category === productData.category)
          .slice(0, 3)

        categories.value = await productService.getCategories()
        loading.value = false
        error.value = false
        return
      }
    } catch (fallbackError) {
      console.error('Fallback ID access also failed:', fallbackError)
    }
    
    error.value = true
    loading.value = false
  }
}

onMounted(() => {
  loadProductDetail()
})
</script>

<style scoped>
.product-detail {
  min-height: 60vh;
}

.breadcrumb-nav {
  margin-bottom: 2rem;
}

.product-detail-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem 0;
}

/* 产品图片 */
.product-image-container {
  position: relative;
}

.main-image {
  height: 400px;
  overflow: hidden;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.main-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.image-placeholder {
  height: 400px;
  background: #f8f9fa;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  border-radius: 8px;
  color: #6c757d;
}

.image-placeholder .el-icon {
  font-size: 3rem;
  margin-bottom: 1rem;
}

/* 产品信息 */
.product-info {
  padding: 0 1rem;
}

.product-title {
  font-size: 2rem;
  margin-bottom: 1rem;
  color: #303133;
}

.product-meta {
  margin-bottom: 1.5rem;
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
}

.product-price {
  margin-bottom: 2rem;
  padding: 1rem;
  background: #f8f9fa;
  border-radius: 6px;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.price-label {
  font-weight: 500;
  color: #606266;
}

.price-value {
  font-size: 1.5rem;
  font-weight: bold;
  color: #f56c6c;
}

.product-description,
.product-specifications {
  margin-bottom: 2rem;
}

.product-description h3,
.product-specifications h3 {
  margin-bottom: 1rem;
  color: #303133;
}

.product-description p {
  color: #606266;
  line-height: 1.6;
  font-size: 1rem;
}

.product-actions {
  margin-top: 2rem;
  display: flex;
  gap: 1rem;
}

.contact-btn {
  flex: 2;
}

/* 相关产品 */
.related-products {
  margin-top: 4rem;
  padding-top: 2rem;
  border-top: 1px solid #e9ecef;
}

.related-products h2 {
  margin-bottom: 1.5rem;
  color: #303133;
}

.related-product-card {
  cursor: pointer;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.related-product-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.related-product-image {
  height: 120px;
  margin-bottom: 1rem;
  overflow: hidden;
  border-radius: 4px;
}

.related-product-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.related-image-placeholder {
  height: 120px;
  background: #f8f9fa;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 1rem;
  border-radius: 4px;
  color: #6c757d;
}

.related-product-price {
  font-weight: bold;
  color: #f56c6c;
  text-align: center;
  margin: 0;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .product-detail-content {
    padding: 1rem;
  }
  
  .product-title {
    font-size: 1.5rem;
  }
  
  .main-image,
  .image-placeholder {
    height: 300px;
  }
  
  .product-actions {
    flex-direction: column;
  }
  
  .related-product-card {
    margin-bottom: 1rem;
  }
}

@media (max-width: 480px) {
  .product-title {
    font-size: 1.25rem;
  }
  
  .main-image,
  .image-placeholder {
    height: 250px;
  }
  
  .price-value {
    font-size: 1.25rem;
  }
}

/* 图库样式 */
.gallery-thumbnails {
  display: flex;
  gap: 8px;
  margin-top: 12px;
  flex-wrap: wrap;
}

.thumbnail {
  width: 60px;
  height: 60px;
  border: 2px solid #ddd;
  border-radius: 4px;
  overflow: hidden;
  cursor: pointer;
  transition: border-color 0.2s ease;
}

.thumbnail:hover {
  border-color: #409eff;
}

.thumbnail.active {
  border-color: #409eff;
  border-width: 3px;
}

.thumbnail img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.image-navigation {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  margin-top: 12px;
}

.image-counter {
  font-size: 14px;
  color: #606266;
  font-weight: 500;
}

/* 画廊对话框样式 */
.gallery-dialog-content {
  text-align: center;
}

.gallery-main-image {
  margin-bottom: 20px;
}

.gallery-controls {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 20px;
  margin-bottom: 20px;
}

.gallery-counter {
  font-size: 16px;
  font-weight: 500;
  color: #303133;
}

.gallery-thumbnails-dialog {
  display: flex;
  gap: 8px;
  justify-content: center;
  flex-wrap: wrap;
  max-height: 120px;
  overflow-y: auto;
}

.thumbnail-dialog {
  width: 80px;
  height: 80px;
  border: 2px solid #ddd;
  border-radius: 4px;
  overflow: hidden;
  cursor: pointer;
  transition: border-color 0.2s ease;
}

.thumbnail-dialog:hover {
  border-color: #409eff;
}

.thumbnail-dialog.active {
  border-color: #409eff;
  border-width: 3px;
}

.thumbnail-dialog img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.thumbnail-actions {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  background: rgba(0, 0, 0, 0.7);
  padding: 4px;
  text-align: center;
}

.set-main-btn {
  width: 100%;
  padding: 2px 4px;
  font-size: 10px;
  line-height: 1;
}

.thumbnail-main-badge {
  position: absolute;
  top: 4px;
  right: 4px;
}

.thumbnail-dialog {
  position: relative;
}

.image-loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 300px;
  color: #999;
}

.loading-icon {
  font-size: 3rem;
  margin-bottom: 1rem;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

/* 图片切换过渡动画 */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>