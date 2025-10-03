<template>
  <div class="products">
    <el-container>
      <el-main>
        <div class="page-header">
          <h1>{{ t('products.title') }}</h1>
          <p class="description">{{ t('products.description') }}</p>
        </div>
        
        <el-alert 
          :title="t('common.loading')" 
          type="info"
          :closable="false"
          v-if="loading"
        />
        
        <el-empty 
          :description="t('common.error')" 
          v-if="error"
        />
        
        <div class="products-content" v-if="!loading && !error">
          <!-- 视图切换工具栏 -->
          <div class="view-toolbar">
            <el-row :gutter="20" align="middle">
              <el-col :span="6">
                <div class="view-toggle">
                  <el-button 
                    :type="currentView === 'category' ? 'primary' : 'default'"
                    @click="currentView = 'category'"
                    size="large"
                  >
                    <el-icon><Folder /></el-icon>
                    {{ t('products.viewByCategory') }}
                  </el-button>
                  <el-button 
                    :type="currentView === 'all' ? 'primary' : 'default'"
                    @click="currentView = 'all'"
                    size="large"
                  >
                    <el-icon><Grid /></el-icon>
                    {{ t('products.viewAllProducts') }}
                  </el-button>
                </div>
              </el-col>
              <el-col :span="6">
                <HierarchicalCategorySelect
                  v-model="selectedCategory"
                  @category-selected="handleCategorySelected"
                />
              </el-col>
              <el-col :span="6">
                <el-input 
                  v-model="searchQuery" 
                  :placeholder="t('products.search')"
                  @input="debouncedSearch"
                  clearable
                >
                  <template #prefix>
                    <el-icon><Search /></el-icon>
                  </template>
                </el-input>
              </el-col>
              <el-col :span="6" class="filter-actions">
                <el-checkbox v-model="showFeaturedOnly" @change="filterProducts">
                  {{ t('products.featured') }}
                </el-checkbox>
                <el-button type="primary" @click="resetFilters">
                  {{ t('common.reset') }}
                </el-button>
              </el-col>
            </el-row>
          </div>

          <!-- 产品统计 -->
          <div class="product-stats">
            <span>{{ t('products.totalProducts', { count: filteredProducts.length }) }}</span>
            <span v-if="selectedCategoryObj">
              | {{ t('products.filteredByCategory') }}: {{ getCategoryName(selectedCategoryObj) }}
            </span>
            <span v-if="searchQuery">
              | {{ t('products.searchResultsFor', { query: searchQuery }) }}
            </span>
            <span> | {{ t('products.currentView') }}: {{ currentView === 'category' ? t('products.viewByCategory') : t('products.viewAllProducts') }}</span>
          </div>

          <!-- 分类视图 -->
          <div v-if="currentView === 'category'" class="category-view">
            <div 
              v-for="category in groupedProductsByCategory" 
              :key="category.id"
              class="category-section"
            >
              <div class="category-header" @click="toggleCategory(category.id)">
                <h3>{{ getCategoryName(category) }}</h3>
                <span class="product-count">({{ category.products.length }} {{ t('products.products') }})</span>
                <el-icon class="expand-icon">
                  <ArrowDown v-if="expandedCategories[category.id]" />
                  <ArrowRight v-else />
                </el-icon>
              </div>
              
              <el-collapse-transition>
                <div v-show="expandedCategories[category.id]" class="category-products">
                  <el-row :gutter="20">
                    <el-col 
                      :span="8" 
                      v-for="product in category.products" 
                      :key="product.id"
                    >
                      <ProductCard :product="product" @view-details="viewProductDetails" />
                    </el-col>
                  </el-row>
                </div>
              </el-collapse-transition>
            </div>

            <!-- 未分类产品 -->
            <div v-if="uncategorizedProducts.length > 0" class="category-section">
              <div class="category-header" @click="toggleCategory('uncategorized')">
                <h3>{{ t('products.uncategorized') }}</h3>
                <span class="product-count">({{ uncategorizedProducts.length }} {{ t('products.products') }})</span>
                <el-icon class="expand-icon">
                  <ArrowDown v-if="expandedCategories.uncategorized" />
                  <ArrowRight v-else />
                </el-icon>
              </div>
              
              <el-collapse-transition>
                <div v-show="expandedCategories.uncategorized" class="category-products">
                  <el-row :gutter="20">
                    <el-col 
                      :span="8" 
                      v-for="product in uncategorizedProducts" 
                      :key="product.id"
                    >
                      <ProductCard :product="product" @view-details="viewProductDetails" />
                    </el-col>
                  </el-row>
                </div>
              </el-collapse-transition>
            </div>
          </div>

          <!-- 所有产品视图 -->
          <div v-else class="all-products-view">
            <el-row :gutter="20">
              <el-col 
                :span="8" 
                v-for="product in filteredProducts" 
                :key="product.id"
              >
                <ProductCard :product="product" @view-details="viewProductDetails" />
              </el-col>
            </el-row>
          </div>

          <!-- 空状态 -->
          <el-empty 
            :description="t('products.noProductsFound')" 
            v-if="filteredProducts.length === 0"
          />
        </div>
      </el-main>
    </el-container>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { debounce } from 'lodash-es'
import { Search, Folder, Grid, ArrowRight, ArrowDown } from '@element-plus/icons-vue'
import { productService, type Product, type ProductCategory } from '@/services/products'
import HierarchicalCategorySelect from '@/components/HierarchicalCategorySelect.vue'
import ProductCard from '@/components/ProductCard.vue'
import { useI18n } from 'vue-i18n'
// import { useAppStore } from '@/stores/app'

const { locale, t } = useI18n()
const router = useRouter()
// const appStore = useAppStore()

const products = ref<Product[]>([])
const categories = ref<ProductCategory[]>([])
const loading = ref(true)
const error = ref(false)
const selectedCategory = ref<number | null>(null)
const selectedCategoryObj = ref<ProductCategory | null>(null)
const searchQuery = ref('')
const showFeaturedOnly = ref(false)
const currentView = ref<'category' | 'all'>('all')
const expandedCategories = reactive<Record<string | number, boolean>>({})

// 获取分类名称
const getCategoryName = (category: { name_zh: string; name_en: string }) => {
  return locale.value === 'zh-CN' ? category.name_zh : category.name_en
}




// 按分类分组产品
const groupedProductsByCategory = computed(() => {
  const grouped: Array<{id: number, name_zh: string, name_en: string, products: Product[]}> = []
  
  categories.value.forEach(category => {
    const categoryProducts = filteredProducts.value.filter(product => product.category === category.id)
    if (categoryProducts.length > 0) {
      grouped.push({
        id: category.id,
        name_zh: category.name_zh,
        name_en: category.name_en,
        products: categoryProducts
      })
    }
  })
  
  return grouped
})

// 未分类产品
const uncategorizedProducts = computed(() => {
  return filteredProducts.value.filter(product => !product.category)
})

// 查看产品详情
const viewProductDetails = (product: Product) => {
  router.push(`/products/${product.slug}`)
}

// 切换分类展开状态
const toggleCategory = (categoryId: string | number) => {
  expandedCategories[categoryId] = !expandedCategories[categoryId]
}

// 过滤后的产品列表
const filteredProducts = computed(() => {
  return products.value.filter(product => {
    // 分类筛选
    if (selectedCategory.value && product.category !== selectedCategory.value) {
      return false
    }
    
    // 特色产品筛选
    if (showFeaturedOnly.value && !product.is_featured) {
      return false
    }
    
    // 搜索筛选
    if (searchQuery.value) {
      const query = searchQuery.value.toLowerCase()
      const nameZh = product.name_zh.toLowerCase()
      const nameEn = product.name_en.toLowerCase()
      const descZh = product.description_zh.toLowerCase()
      const descEn = product.description_en.toLowerCase()
      
      return nameZh.includes(query) || nameEn.includes(query) || 
             descZh.includes(query) || descEn.includes(query)
    }
    
    return true
  })
})

// 防抖搜索
const debouncedSearch = debounce(() => {
  filterProducts()
}, 300)

const filterProducts = () => {
  // 过滤逻辑已经在 computed 中实现，这里只是触发重新计算
  console.log('Filters applied:', { 
    category: selectedCategory.value, 
    search: searchQuery.value, 
    featured: showFeaturedOnly.value 
  })
}

const handleCategorySelected = (category: ProductCategory | null) => {
  selectedCategoryObj.value = category
  filterProducts()
}

const resetFilters = () => {
  selectedCategory.value = null
  selectedCategoryObj.value = null
  searchQuery.value = ''
  showFeaturedOnly.value = false
}


onMounted(async () => {
  try {
    console.log('Fetching products and categories from API...')
    
    // 并行获取产品和分类
    const [productsData, categoriesData] = await Promise.all([
      productService.getProducts(),
      productService.getCategories()
    ])
    
    console.log('Products received:', productsData)
    console.log('Categories received:', categoriesData)
    
    products.value = productsData
    categories.value = categoriesData
    
    // 将分类数据存储到全局状态
    // appStore.setProductCategories(categoriesData)
    
    loading.value = false
    
    console.log('Data loaded - products:', products.value.length, 'categories:', categories.value.length)
    
  } catch (err: any) {
    console.error('Error fetching data:', err)
    console.error('Error details:', err.response?.data || err.message)
    error.value = true
    loading.value = false
  }
})

// 注册组件
// Components are automatically registered in Vue 3 <script setup>
</script>

<style scoped>
.products {
  min-height: 60vh;
}

.page-header {
  text-align: center;
  padding: 2rem 0;
}

.page-header h1 {
  font-size: 2rem;
  margin-bottom: 1rem;
  color: #303133;
}

.description {
  color: #606266;
  font-size: 1.1rem;
}

.products-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem 0;
}

/* 筛选工具栏 */
.filter-toolbar {
  background: #f8f9fa;
  padding: 1.5rem;
  border-radius: 8px;
  margin-bottom: 1.5rem;
  border: 1px solid #e9ecef;
}

.filter-actions {
  display: flex;
  align-items: center;
  gap: 1rem;
  justify-content: flex-end;
}

/* 产品统计 */
.product-stats {
  margin-bottom: 1.5rem;
  padding: 0.5rem 0;
  color: #6c757d;
  font-size: 0.9rem;
  border-bottom: 1px solid #e9ecef;
}

.product-stats span {
  margin-right: 1rem;
}

/* 产品卡片 */
.product-card {
  min-height: 420px;
  margin-bottom: 20px;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
  display: flex;
  flex-direction: column;
}

.product-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.category-badge {
  display: inline-block;
  background: #e8f4fd;
  color: #1890ff;
  padding: 0.2rem 0.6rem;
  border-radius: 12px;
  font-size: 0.75rem;
  margin-left: 0.5rem;
}

.product-image {
  height: 160px;
  margin-bottom: 1rem;
  overflow: hidden;
  border-radius: 4px;
}

.product-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.product-image-placeholder {
  height: 120px;
  background: #f8f9fa;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 1rem;
  border-radius: 4px;
  color: #6c757d;
}

.product-image-placeholder .el-icon {
  font-size: 2rem;
}

.product-description {
  color: #6c757d;
  font-size: 0.9rem;
  line-height: 1.4;
  margin-bottom: 1rem;
  display: -webkit-box;
  -webkit-line-clamp: 4;
  -webkit-box-orient: vertical;
  overflow: hidden;
  flex-grow: 1;
}

.product-price {
  font-weight: bold;
  color: #f56c6c;
  margin: 10px 0;
  font-size: 1.1rem;
}

.product-actions {
  display: flex;
  gap: 0.5rem;
  margin-top: auto;
  padding-top: 1rem;
}

.product-actions .el-button {
  flex: 1;
}

/* Gold theme buttons */
.product-actions .el-button--primary {
  background: linear-gradient(135deg, #d4af37, #f8e3a1);
  border: none;
  color: #333;
  font-weight: 500;
  box-shadow: 0 2px 8px rgba(212, 175, 55, 0.3);
}

.product-actions .el-button--primary:hover {
  background: linear-gradient(135deg, #c19c30, #e6d291);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(212, 175, 55, 0.4);
}

.product-actions .el-button--success {
  background: linear-gradient(135deg, #28a745, #6cda82);
  border: none;
  color: white;
  font-weight: 500;
  box-shadow: 0 2px 8px rgba(40, 167, 69, 0.3);
}

.product-actions .el-button--success:hover {
  background: linear-gradient(135deg, #218838, #5cb85c);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(40, 167, 69, 0.4);
}

/* 视图切换工具栏 */
.view-toolbar {
  background: #f8f9fa;
  padding: 1.5rem;
  border-radius: 8px;
  margin-bottom: 1.5rem;
  border: 1px solid #e9ecef;
}

.view-toggle {
  display: flex;
  gap: 0.5rem;
}

.view-toggle .el-button {
  flex: 1;
}

/* 分类视图 */
.category-view {
  margin-top: 1.5rem;
}

.category-section {
  margin-bottom: 1.5rem;
  border: 1px solid #e9ecef;
  border-radius: 8px;
  overflow: hidden;
}

.category-header {
  background: #f8f9fa;
  padding: 1rem 1.5rem;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: space-between;
  transition: background-color 0.2s ease;
}

.category-header:hover {
  background: #e9ecef;
}

.category-header h3 {
  margin: 0;
  font-size: 1.2rem;
  color: #303133;
  flex: 1;
}

.product-count {
  color: #6c757d;
  font-size: 0.9rem;
  margin: 0 1rem;
}

.expand-icon {
  color: #6c757d;
  transition: transform 0.2s ease;
}

.category-products {
  padding: 1.5rem;
  background: white;
}

/* 所有产品视图 */
.all-products-view {
  margin-top: 1.5rem;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .view-toolbar .el-col {
    margin-bottom: 1rem;
  }
  
  .view-toggle {
    flex-direction: column;
  }
  
  .filter-actions {
    justify-content: flex-start;
  }
  
  .category-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 0.5rem;
  }
  
  .product-count {
    margin: 0;
  }
  
  .product-card {
    height: auto;
  }
  
  .product-actions {
    flex-direction: column;
  }
}

@media (max-width: 480px) {
  .page-header h1 {
    font-size: 1.5rem;
  }
  
  .description {
    font-size: 1rem;
  }
  
  .view-toolbar {
    padding: 1rem;
  }
  
  .category-header {
    padding: 0.75rem 1rem;
  }
  
  .category-header h3 {
    font-size: 1.1rem;
  }
}

.gold-button {
  background: linear-gradient(135deg, #d4af37, #f8e3a1);
  border: none;
  color: #333;
  font-weight: 600;
}

.gold-button:hover {
  background: linear-gradient(135deg, #c19b2e, #e6d291);
  color: #000;
}

.gold-button:active {
  background: linear-gradient(135deg, #b08c27, #d4c285);
}
</style>
