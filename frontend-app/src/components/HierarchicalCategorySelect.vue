<template>
  <div class="hierarchical-category-select">
    <!-- 选择器触发按钮 -->
    <el-button 
      type="primary" 
      @click="dialogVisible = true"
      :icon="ArrowRight"
      class="trigger-button"
    >
      {{ selectedCategory ? getFullCategoryPath(selectedCategory) : ($t && $t('common.selectCategory') ? $t('common.selectCategory') : '选择分类') }}
    </el-button>

    <!-- 分类选择对话框 -->
    <el-dialog 
      v-model="dialogVisible" 
      :title="$t && $t('common.selectCategory') ? $t('common.selectCategory') : '选择分类'"
      width="600px"
      :close-on-click-modal="false"
    >
      <div class="category-dialog-content">
        <!-- 搜索框 -->
        <div class="search-section">
          <el-input
            v-model="searchQuery"
            :placeholder="$t('common.searchCategories')"
            clearable
            @input="handleSearch"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
        </div>

        <!-- 面包屑导航 -->
        <div class="breadcrumb" v-if="currentPath.length > 0">
          <el-breadcrumb separator="/">
            <el-breadcrumb-item 
              v-for="(category, index) in currentPath" 
              :key="category.id"
              @click="navigateToLevel(index)"
            >
              {{ getCategoryName(category) }}
            </el-breadcrumb-item>
          </el-breadcrumb>
        </div>

        <!-- 分类列表 -->
        <div class="category-list" v-loading="loading">
          <div 
            v-for="category in filteredCategories" 
            :key="category.id"
            class="category-item"
            :class="{ 
              'selected': isCategorySelected(category), 
              'has-children': hasChildren(category) 
            }"
            @click="selectCategory(category)"
          >
            <div class="category-content">
              <!-- 分类名称 -->
              <span class="category-name">{{ getCategoryName(category) }}</span>
              
              <!-- 子分类指示器 -->
              <el-icon 
                v-if="hasChildren(category)" 
                class="children-icon"
                @click.stop="navigateToCategory(category)"
              >
                <ArrowRight />
              </el-icon>
              
              <!-- 选择指示器 -->
              <el-icon 
                v-if="isCategorySelected(category)" 
                class="selected-icon"
              >
                <Check />
              </el-icon>
            </div>
          </div>

          <!-- 空状态 -->
          <div v-if="filteredCategories.length === 0" class="empty-state">
            <el-empty :description="$t('common.noCategoriesFound')" />
          </div>
        </div>
      </div>

      <template #footer>
        <div class="dialog-footer">
          <el-button @click="clearSelection">
            {{ $t('common.clear') }}
          </el-button>
          <el-button type="primary" @click="confirmSelection">
            {{ $t('common.confirm') }}
          </el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { debounce } from 'lodash-es'
import { Search, ArrowRight, Check } from '@element-plus/icons-vue'
import { useI18n } from 'vue-i18n'
import { productService, type ProductCategory } from '@/services/products'

const { locale } = useI18n()

interface Props {
  modelValue?: number | null
}

const props = withDefaults(defineProps<Props>(), {
  modelValue: null
})

const emit = defineEmits<{
  'update:modelValue': [value: number | null]
  'category-selected': [category: ProductCategory | null]
}>()

const dialogVisible = ref(false)
const loading = ref(false)
const searchQuery = ref('')
const categories = ref<ProductCategory[]>([])
const currentPath = ref<ProductCategory[]>([])
const selectedCategory = ref<ProductCategory | null>(null)
const selectedCategoryPath = ref<ProductCategory[]>([])

// 获取分类名称
const getCategoryName = (category: ProductCategory) => {
  return locale.value === 'zh-CN' ? category.name_zh : category.name_en
}

// 检查是否有子分类
const hasChildren = (category: ProductCategory) => {
  return category.children && category.children.length > 0
}

// 检查分类是否被选中
const isCategorySelected = (category: ProductCategory) => {
  return selectedCategory.value?.id === category.id
}

// 获取当前显示的分类列表
const currentCategories = computed(() => {
  if (currentPath.value.length === 0) {
    // 显示顶级分类
    return categories.value.filter(cat => !cat.parent)
  } else {
    // 显示当前选中分类的子分类
    const currentCategory = currentPath.value[currentPath.value.length - 1]
    return currentCategory.children || []
  }
})

// 过滤后的分类（支持搜索）
const filteredCategories = computed(() => {
  if (!searchQuery.value) {
    return currentCategories.value
  }
  
  const query = searchQuery.value.toLowerCase()
  return currentCategories.value.filter(category => {
    const nameZh = category.name_zh.toLowerCase()
    const nameEn = category.name_en.toLowerCase()
    const descZh = category.description_zh.toLowerCase()
    const descEn = category.description_en.toLowerCase()
    
    return nameZh.includes(query) || nameEn.includes(query) || 
           descZh.includes(query) || descEn.includes(query)
  })
})

// 获取完整分类路径字符串
const getFullCategoryPath = (category: ProductCategory | null): string => {
  if (!category) return ''
  
  // 查找分类的完整路径
  const findPath = (cat: ProductCategory, path: ProductCategory[] = []): ProductCategory[] => {
    path.unshift(cat)
    
    if (cat.parent) {
      const parent = categories.value.find(c => c.id === cat.parent)
      if (parent) {
        return findPath(parent, path)
      }
    }
    
    return path
  }
  
  const path = findPath(category)
  return path.map(cat => getCategoryName(cat)).join(' > ')
}

// 选择分类
const selectCategory = (category: ProductCategory) => {
  if (hasChildren(category)) {
    // 有子分类，导航到子分类
    navigateToCategory(category)
  } else {
    // 没有子分类，选择该分类
    selectedCategory.value = category
    selectedCategoryPath.value = [...currentPath.value, category]
  }
}

// 导航到分类
const navigateToCategory = (category: ProductCategory) => {
  currentPath.value.push(category)
  searchQuery.value = '' // 清除搜索
}

// 导航到指定层级
const navigateToLevel = (level: number) => {
  currentPath.value = currentPath.value.slice(0, level + 1)
}

// 处理搜索
const handleSearch = debounce(() => {
  // 搜索时重置到顶级分类
  if (searchQuery.value && currentPath.value.length > 0) {
    currentPath.value = []
  }
}, 300)

// 清空选择
const clearSelection = () => {
  selectedCategory.value = null
  selectedCategoryPath.value = []
  emit('update:modelValue', null)
  emit('category-selected', null)
}

// 确认选择
const confirmSelection = () => {
  if (selectedCategory.value) {
    emit('update:modelValue', selectedCategory.value.id)
    emit('category-selected', selectedCategory.value)
  }
  dialogVisible.value = false
}

// 加载分类数据
const loadCategories = async () => {
  loading.value = true
  try {
    categories.value = await productService.getCategoryTree()
    
    // 如果已有选中的分类，查找并设置路径
    if (props.modelValue) {
      const findCategory = (cats: ProductCategory[], id: number): ProductCategory | null => {
        for (const cat of cats) {
          if (cat.id === id) return cat
          if (cat.children) {
            const found = findCategory(cat.children, id)
            if (found) return found
          }
        }
        return null
      }
      
      const category = findCategory(categories.value, props.modelValue)
      if (category) {
        selectedCategory.value = category
        // 这里可以设置路径，但需要更复杂的逻辑来构建完整路径
      }
    }
  } catch (error) {
    console.error('Error loading categories:', error)
  } finally {
    loading.value = false
  }
}

// 监听对话框显示状态
watch(dialogVisible, (visible) => {
  if (visible) {
    loadCategories()
    currentPath.value = []
    searchQuery.value = ''
  }
})

// 监听props变化
watch(() => props.modelValue, (newValue) => {
  if (newValue && categories.value.length > 0) {
    const findCategory = (cats: ProductCategory[], id: number): ProductCategory | null => {
      for (const cat of cats) {
        if (cat.id === id) return cat
        if (cat.children) {
          const found = findCategory(cat.children, id)
          if (found) return found
        }
      }
      return null
    }
    
    selectedCategory.value = findCategory(categories.value, newValue) || null
  } else {
    selectedCategory.value = null
  }
})

onMounted(() => {
  if (props.modelValue) {
    loadCategories()
  }
})
</script>

<style scoped>
.hierarchical-category-select {
  display: inline-block;
}

.trigger-button {
  min-width: 200px;
  justify-content: space-between;
}

.category-dialog-content {
  min-height: 300px;
}

.search-section {
  margin-bottom: 16px;
}

.breadcrumb {
  margin-bottom: 16px;
  padding: 12px;
  background: #f8f9fa;
  border-radius: 4px;
}

.breadcrumb :deep(.el-breadcrumb__item) {
  cursor: pointer;
}

.breadcrumb :deep(.el-breadcrumb__item:hover) {
  color: #409eff;
}

.category-list {
  max-height: 300px;
  overflow-y: auto;
  border: 1px solid #e5e7eb;
  border-radius: 4px;
  padding: 8px;
}

.category-item {
  padding: 12px 16px;
  margin: 4px 0;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s ease;
  border: 1px solid transparent;
}

.category-item:hover {
  background-color: #f5f7fa;
  border-color: #e5e7eb;
}

.category-item.selected {
  background-color: #ecf5ff;
  border-color: #409eff;
}

.category-item.has-children {
  font-weight: 500;
}

.category-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.category-name {
  flex: 1;
  font-size: 14px;
}

.children-icon {
  color: #909399;
  cursor: pointer;
  transition: color 0.2s ease;
}

.children-icon:hover {
  color: #409eff;
}

.selected-icon {
  color: #67c23a;
  flex-shrink: 0;
}

.empty-state {
  padding: 40px 0;
  text-align: center;
}

.dialog-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .trigger-button {
    min-width: 150px;
  }
  
  .category-list {
    max-height: 250px;
  }
  
  .category-item {
    padding: 10px 12px;
  }
  
  .category-content {
    gap: 8px;
  }
}
</style>