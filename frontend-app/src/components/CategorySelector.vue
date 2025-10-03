<template>
  <div class="category-selector">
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

    <!-- 分类树 -->
    <div class="category-tree" v-loading="loading">
      <div v-if="filteredCategories.length === 0" class="empty-state">
        <el-empty :description="$t('common.noCategoriesFound')" />
      </div>

      <div v-else>
        <!-- 面包屑导航 -->
        <div class="breadcrumb" v-if="breadcrumb.length > 1">
          <el-breadcrumb separator="/">
            <el-breadcrumb-item 
              v-for="(item, index) in breadcrumb" 
              :key="item.id"
              @click="navigateToCategory(item, index)"
              :class="{ 'current': index === breadcrumb.length - 1 }"
            >
              {{ getCategoryName(item) }}
            </el-breadcrumb-item>
          </el-breadcrumb>
        </div>

        <!-- 分类列表 -->
        <div class="category-list">
          <div 
            v-for="category in filteredCategories" 
            :key="category.id"
            class="category-item"
            :class="{ 
              'selected': isCategorySelected(category), 
              'has-children': category.children && category.children.length > 0 
            }"
            @click="handleCategoryClick(category)"
          >
            <div class="category-content">
              <!-- 展开/折叠图标 -->
              <el-icon 
                v-if="category.children && category.children.length > 0"
                class="expand-icon"
                @click.stop="toggleCategory(category)"
              >
                <ArrowRight v-if="!category.expanded" />
                <ArrowDown v-else />
              </el-icon>
              
              <!-- 分类名称 -->
              <span class="category-name">{{ getCategoryName(category) }}</span>
              
              <!-- 选择指示器 -->
              <el-icon 
                v-if="isCategorySelected(category)" 
                class="selected-icon"
              >
                <Check />
              </el-icon>
            </div>

            <!-- 子分类 -->
            <div 
              v-if="category.expanded && category.children && category.children.length > 0"
              class="children-list"
            >
              <CategorySelector
                :categories="category.children"
                :selected-category="selectedCategory"
                :level="level + 1"
                @category-selected="handleChildCategorySelected"
              />
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 选中的分类信息 -->
    <div v-if="selectedCategory" class="selected-info">
      <el-tag type="success" size="large">
        {{ $t('products.selectedCategory') }}: {{ getFullCategoryPath(selectedCategory) }}
      </el-tag>
      <el-button 
        type="danger" 
        size="small" 
        @click="clearSelection"
        class="clear-btn"
      >
        {{ $t('common.clear') }}
      </el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { debounce } from 'lodash-es'
import { Search, ArrowRight, ArrowDown, Check } from '@element-plus/icons-vue'
import { useI18n } from 'vue-i18n'
import type { ProductCategory, CategoryTreeNode } from '@/types/category'

const { locale } = useI18n()

interface Props {
  categories?: ProductCategory[]
  selectedCategory?: ProductCategory | null
  level?: number
  parentCategory?: ProductCategory | null
}

const props = withDefaults(defineProps<Props>(), {
  categories: () => [],
  selectedCategory: null,
  level: 0,
  parentCategory: null
})

const emit = defineEmits<{
  'category-selected': [category: ProductCategory | null, path: ProductCategory[]]
  'update:selectedCategory': [category: ProductCategory | null]
}>()

const loading = ref(false)
const searchQuery = ref('')
const internalCategories = ref<CategoryTreeNode[]>([])
const currentParent = ref<ProductCategory | null>(props.parentCategory)

// 将传入的分类转换为内部树节点结构
const transformToTreeNodes = (categories: ProductCategory[], level: number = 0, parent: CategoryTreeNode | null = null): CategoryTreeNode[] => {
  return categories.map(category => ({
    ...category,
    level,
    expanded: false,
    selected: false,
    children: category.children ? transformToTreeNodes(category.children, level + 1, null) : [],
    parentNode: parent
  }))
}

// 获取分类名称
const getCategoryName = (category: ProductCategory) => {
  return locale.value === 'zh-CN' ? category.name_zh : category.name_en
}

// 检查分类是否被选中
const isCategorySelected = (category: ProductCategory) => {
  return props.selectedCategory?.id === category.id
}

// 处理分类点击
const handleCategoryClick = (category: ProductCategory) => {
  if (category.children && category.children.length > 0) {
    // 如果有子分类，展开/折叠
    toggleCategory(category as CategoryTreeNode)
  } else {
    // 如果没有子分类，选择该分类
    selectCategory(category)
  }
}

// 切换分类展开状态
const toggleCategory = (category: CategoryTreeNode) => {
  const node = internalCategories.value.find(c => c.id === category.id)
  if (node) {
    node.expanded = !node.expanded
  }
}

// 选择分类
const selectCategory = (category: ProductCategory) => {
  const path = getCategoryPath(category)
  emit('category-selected', category, path)
  emit('update:selectedCategory', category)
}

// 处理子分类选择
const handleChildCategorySelected = (category: ProductCategory | null, path: ProductCategory[]) => {
  if (category) {
    const fullPath = [...getCategoryPath(props.parentCategory!), ...path]
    emit('category-selected', category, fullPath)
    emit('update:selectedCategory', category)
  }
}

// 获取分类路径
const getCategoryPath = (category: ProductCategory | null): ProductCategory[] => {
  if (!category) return []
  
  const path: ProductCategory[] = [category]
  let current = internalCategories.value.find(c => c.id === category.id)?.parentNode
  
  while (current) {
    path.unshift(current)
    current = current.parentNode
  }
  
  return path
}

// 获取完整分类路径字符串
const getFullCategoryPath = (category: ProductCategory | null): string => {
  if (!category) return ''
  
  const path = getCategoryPath(category)
  return path.map(cat => getCategoryName(cat)).join(' > ')
}

// 面包屑导航
const breadcrumb = computed(() => {
  if (!currentParent.value) return []
  
  const path = getCategoryPath(currentParent.value)
  return path
})

// 导航到分类
const navigateToCategory = (category: ProductCategory, index: number) => {
  if (index < breadcrumb.value.length - 1) {
    // 点击面包屑中的非最后一项，导航到该分类
    currentParent.value = category
    loadChildCategories()
  }
}

// 加载子分类
const loadChildCategories = async () => {
  loading.value = true
  try {
    // 这里可以调用API获取子分类，或者使用现有的分类数据
    // 目前我们使用props传入的分类数据
    if (props.categories.length > 0) {
      internalCategories.value = transformToTreeNodes(props.categories, props.level)
    }
  } catch (error) {
    console.error('Error loading categories:', error)
  } finally {
    loading.value = false
  }
}

// 处理搜索
const handleSearch = debounce(() => {
  // 搜索逻辑可以在需要时实现
}, 300)

// 清空选择
const clearSelection = () => {
  emit('category-selected', null, [])
  emit('update:selectedCategory', null)
}

// 过滤后的分类（支持搜索）
const filteredCategories = computed(() => {
  if (!searchQuery.value) {
    return internalCategories.value
  }
  
  const query = searchQuery.value.toLowerCase()
  return internalCategories.value.filter(category => {
    const nameZh = category.name_zh.toLowerCase()
    const nameEn = category.name_en.toLowerCase()
    const descZh = category.description_zh.toLowerCase()
    const descEn = category.description_en.toLowerCase()
    
    return nameZh.includes(query) || nameEn.includes(query) || 
           descZh.includes(query) || descEn.includes(query)
  })
})

// 监听分类数据变化
watch(() => props.categories, (newCategories) => {
  if (newCategories.length > 0) {
    internalCategories.value = transformToTreeNodes(newCategories, props.level)
  }
}, { immediate: true })

// 监听选中分类变化
watch(() => props.selectedCategory, (newSelected) => {
  // 更新内部选中状态
  internalCategories.value.forEach(category => {
    category.selected = newSelected?.id === category.id
  })
})

onMounted(() => {
  if (props.categories.length > 0) {
    internalCategories.value = transformToTreeNodes(props.categories, props.level)
  }
})
</script>

<style scoped>
.category-selector {
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 16px;
  background: white;
  max-height: 400px;
  overflow-y: auto;
}

.search-section {
  margin-bottom: 16px;
}

.breadcrumb {
  margin-bottom: 12px;
  padding: 8px 12px;
  background: #f8f9fa;
  border-radius: 4px;
}

.breadcrumb :deep(.el-breadcrumb__item) {
  cursor: pointer;
}

.breadcrumb :deep(.el-breadcrumb__item:hover) {
  color: #409eff;
}

.breadcrumb :deep(.el-breadcrumb__item.current) {
  color: #606266;
  cursor: default;
}

.category-list {
  margin-left: -8px;
}

.category-item {
  padding: 8px 12px;
  margin: 2px 0;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.category-item:hover {
  background-color: #f5f7fa;
}

.category-item.selected {
  background-color: #ecf5ff;
  border-left: 3px solid #409eff;
}

.category-item.has-children {
  font-weight: 500;
}

.category-content {
  display: flex;
  align-items: center;
  gap: 8px;
}

.expand-icon {
  color: #909399;
  cursor: pointer;
  transition: transform 0.2s ease;
}

.expand-icon:hover {
  color: #409eff;
}

.category-name {
  flex: 1;
  font-size: 14px;
}

.selected-icon {
  color: #67c23a;
}

.children-list {
  margin-left: 24px;
  border-left: 2px solid #e5e7eb;
  padding-left: 8px;
}

.empty-state {
  padding: 40px 0;
  text-align: center;
}

.selected-info {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid #e5e7eb;
  display: flex;
  align-items: center;
  gap: 12px;
}

.clear-btn {
  margin-left: auto;
}

/* 层级缩进 */
.category-item[data-level="1"] {
  margin-left: 8px;
}

.category-item[data-level="2"] {
  margin-left: 16px;
}

.category-item[data-level="3"] {
  margin-left: 24px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .category-selector {
    max-height: 300px;
  }
  
  .selected-info {
    flex-direction: column;
    align-items: stretch;
  }
  
  .clear-btn {
    margin-left: 0;
    align-self: flex-end;
  }
}
</style>