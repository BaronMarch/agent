<template>
  <div class="image-gallery-select">
    <el-button 
      type="primary" 
      @click="showGalleryDialog = true"
      :loading="loading"
    >
      <el-icon><Picture /></el-icon>
      {{ $t('products.selectFromGallery') }}
    </el-button>

    <el-dialog 
      v-model="showGalleryDialog" 
      :title="$t('products.imageGallerySelect')"
      width="80%"
      top="5vh"
    >
      <div class="gallery-select-content">
        <!-- 搜索和过滤 -->
        <div class="gallery-controls">
          <el-input
            v-model="searchQuery"
            :placeholder="$t('common.search')"
            clearable
            style="width: 300px; margin-right: 16px;"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
          
          <el-select 
            v-model="fileTypeFilter" 
            :placeholder="$t('products.filterByType')"
            style="width: 150px;"
            clearable
          >
            <el-option 
              v-for="type in fileTypes" 
              :key="type.value" 
              :label="type.label" 
              :value="type.value"
            />
          </el-select>
        </div>

        <!-- 图片网格 -->
        <div class="gallery-grid">
          <div 
            v-for="image in filteredImages" 
            :key="image.id"
            class="gallery-item"
            :class="{ selected: isSelected(image) }"
            @click="toggleSelection(image)"
          >
            <div class="image-container">
              <img 
                :src="getImageUrl(image)" 
                :alt="image.name"
                @error="handleImageError"
              />
              <div class="image-overlay">
                <el-checkbox 
                  :model-value="isSelected(image)" 
                  @click.stop
                />
                <span class="image-name">{{ image.name }}</span>
              </div>
            </div>
            <div class="image-meta">
              <el-tag size="small" :type="getFileTypeTagType(image.file_type)">
                {{ getFileTypeDisplay(image.file_type) }}
              </el-tag>
              <span class="image-date">{{ formatDate(image.created_at) }}</span>
            </div>
          </div>
        </div>

        <!-- 分页 -->
        <div class="gallery-pagination" v-if="totalPages > 1">
          <el-pagination
            v-model:current-page="currentPage"
            v-model:page-size="pageSize"
            :page-sizes="[12, 24, 48, 96]"
            :total="totalImages"
            layout="total, sizes, prev, pager, next"
            background
          />
        </div>

        <!-- 空状态 -->
        <div class="gallery-empty" v-if="!loading && filteredImages.length === 0">
          <el-empty :description="$t('products.noImagesFound')" />
        </div>

        <!-- 加载状态 -->
        <div class="gallery-loading" v-if="loading">
          <el-skeleton :rows="6" animated />
        </div>
      </div>

      <template #footer>
        <div class="dialog-footer">
          <span class="selected-count">
            {{ $t('products.selectedCount', { count: selectedImages.length }) }}
          </span>
          <div>
            <el-button @click="showGalleryDialog = false">
              {{ $t('common.cancel') }}
            </el-button>
            <el-button 
              type="primary" 
              @click="confirmSelection"
              :disabled="selectedImages.length === 0"
            >
              {{ $t('common.confirm') }}
            </el-button>
          </div>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { Picture, Search } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { useI18n } from 'vue-i18n'
import { mediaService, type Media } from '@/services/media'

const { t: $t } = useI18n()

const props = defineProps<{
  modelValue?: Media[]
  multiple?: boolean
  maxSelection?: number
}>()

const emit = defineEmits<{
  'update:modelValue': [value: Media[]]
}>()

const showGalleryDialog = ref(false)
const loading = ref(false)
const images = ref<Media[]>([])
const selectedImages = ref<Media[]>([])
const searchQuery = ref('')
const fileTypeFilter = ref('')
const currentPage = ref(1)
const pageSize = ref(12)
const totalImages = ref(0)

const fileTypes = [
  { value: 'image', label: $t('fileTypes.image') },
  { value: 'video', label: $t('fileTypes.video') },
  { value: 'document', label: $t('fileTypes.document') }
]

// 计算属性
const filteredImages = computed(() => {
  let filtered = images.value
  
  // 搜索过滤
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    filtered = filtered.filter(img => 
      img.name.toLowerCase().includes(query)
    )
  }
  
  // 文件类型过滤
  if (fileTypeFilter.value) {
    filtered = filtered.filter(img => img.file_type === fileTypeFilter.value)
  }
  
  return filtered
})

const totalPages = computed(() => {
  return Math.ceil(totalImages.value / pageSize.value)
})

// 方法
const loadImages = async () => {
  loading.value = true
  try {
    const response = await mediaService.getMedia({
      page: currentPage.value,
      page_size: pageSize.value,
      is_public: true,
      file_type: fileTypeFilter.value || undefined,
      search: searchQuery.value || undefined
    })
    
    images.value = response.results
    totalImages.value = response.count
  } catch (error: any) {
    console.error('获取媒体文件失败:', error)
    ElMessage.error('获取图片失败')
    images.value = []
    totalImages.value = 0
  } finally {
    loading.value = false
  }
}

const getImageUrl = (image: Media) => {
  // 优先使用 file_url，然后是 file 字段
  const imageUrl = image.file_url || image.file
  
  if (imageUrl?.startsWith('http')) {
    return imageUrl
  }
  
  // 如果是相对路径，添加后端地址
  if (imageUrl) {
    return `http://localhost:8000${imageUrl}`
  }
  
  return '/placeholder-image.jpg'
}

const isSelected = (image: Media) => {
  return selectedImages.value.some(selected => selected.id === image.id)
}

const toggleSelection = (image: Media) => {
  if (isSelected(image)) {
    selectedImages.value = selectedImages.value.filter(img => img.id !== image.id)
  } else {
    if (props.multiple) {
      if (props.maxSelection && selectedImages.value.length >= props.maxSelection) {
        ElMessage.warning(`最多选择 ${props.maxSelection} 张图片`)
        return
      }
      selectedImages.value.push(image)
    } else {
      selectedImages.value = [image]
    }
  }
}

const confirmSelection = () => {
  emit('update:modelValue', selectedImages.value)
  showGalleryDialog.value = false
}

const getFileTypeDisplay = (fileType: string) => {
  const typeMap: Record<string, string> = {
    image: '图片',
    video: '视频',
    document: '文档'
  }
  return typeMap[fileType] || fileType
}

const getFileTypeTagType = (fileType: string) => {
  const typeMap: Record<string, 'success' | 'warning' | 'info' | 'danger'> = {
    image: 'success',
    video: 'warning',
    document: 'info'
  }
  return typeMap[fileType] as 'success' | 'warning' | 'info' | 'danger' | undefined
}

const formatDate = (dateString: string) => {
  return new Date(dateString).toLocaleDateString('zh-CN')
}

const handleImageError = (event: Event) => {
  const img = event.target as HTMLImageElement
  img.src = '/placeholder-image.jpg'
}

// 监听器
watch(showGalleryDialog, (visible) => {
  if (visible) {
    selectedImages.value = props.modelValue ? [...props.modelValue] : []
    loadImages()
  }
})

watch([currentPage, pageSize, searchQuery, fileTypeFilter], () => {
  if (showGalleryDialog.value) {
    loadImages()
  }
})

// 初始化
onMounted(() => {
  if (props.modelValue) {
    selectedImages.value = [...props.modelValue]
  }
})
</script>

<style scoped>
.gallery-select-content {
  min-height: 400px;
}

.gallery-controls {
  display: flex;
  gap: 16px;
  margin-bottom: 20px;
  align-items: center;
}

.gallery-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 16px;
  margin-bottom: 20px;
}

.gallery-item {
  border: 2px solid #ddd;
  border-radius: 8px;
  overflow: hidden;
  cursor: pointer;
  transition: all 0.2s ease;
}

.gallery-item:hover {
  border-color: #409eff;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.gallery-item.selected {
  border-color: #409eff;
  border-width: 3px;
}

.image-container {
  position: relative;
  height: 150px;
  overflow: hidden;
}

.image-container img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.image-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 8px;
  opacity: 0;
  transition: opacity 0.2s ease;
}

.gallery-item:hover .image-overlay {
  opacity: 1;
}

.image-name {
  color: white;
  font-size: 12px;
  text-overflow: ellipsis;
  overflow: hidden;
  white-space: nowrap;
}

.image-meta {
  padding: 8px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #f8f9fa;
}

.image-date {
  font-size: 12px;
  color: #6c757d;
}

.gallery-pagination {
  margin-top: 20px;
  display: flex;
  justify-content: center;
}

.gallery-empty,
.gallery-loading {
  padding: 60px 0;
  text-align: center;
}

.dialog-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
}

.selected-count {
  color: #606266;
  font-weight: 500;
}

@media (max-width: 768px) {
  .gallery-grid {
    grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
    gap: 12px;
  }
  
  .gallery-controls {
    flex-direction: column;
    align-items: stretch;
  }
  
  .gallery-controls .el-input,
  .gallery-controls .el-select {
    width: 100% !important;
    margin-right: 0 !important;
    margin-bottom: 12px;
  }
  
  .dialog-footer {
    flex-direction: column;
    gap: 12px;
  }
}
</style>