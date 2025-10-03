<template>
  <div class="about">
    <el-container>
      <el-main>
        <div class="page-header">
          <h1>{{ $t('about.title') }}</h1>
          <p class="description">{{ $t('about.description') }}</p>
        </div>
        
        <!-- 加载状态 -->
        <div v-if="loading" class="loading-container">
          <el-skeleton :rows="5" animated />
        </div>
        
        <!-- 错误状态 -->
        <div v-else-if="error" class="error-container">
          <el-result
            icon="error"
            :title="$t('common.error')"
            :sub-title="error"
          >
            <template #extra>
              <el-button type="primary" @click="fetchAboutData">
                {{ $t('common.retry') }}
              </el-button>
            </template>
          </el-result>
        </div>
        
        <!-- 内容展示 -->
        <div v-else class="about-content">
          <!-- 公司简介 -->
          <section v-if="companyIntro" class="section company-intro">
            <h2 class="section-title">{{ companyIntro.localizedTitle }}</h2>
            <div class="section-content">
              <p>{{ companyIntro.localizedContent }}</p>
              <el-image 
                v-if="companyIntro.image" 
                :src="companyIntro.image" 
                :alt="companyIntro.localizedTitle"
                class="intro-image"
              />
            </div>
          </section>
          
          <!-- 发展历程时间轴 -->
          <section v-if="developmentHistory.length > 0" class="section development-history">
            <h2 class="section-title">{{ $t('about.developmentHistory') }}</h2>
            <el-timeline>
              <el-timeline-item
                v-for="(item, index) in developmentHistory"
                :key="index"
                :timestamp="item.localizedTitle"
                placement="top"
              >
                <el-card>
                  <h4>{{ item.localizedTitle }}</h4>
                  <p>{{ item.localizedContent }}</p>
                </el-card>
              </el-timeline-item>
            </el-timeline>
          </section>
          
          <!-- 核心价值观 -->
          <section v-if="coreValues.length > 0" class="section core-values">
            <h2 class="section-title">{{ $t('about.coreValues') }}</h2>
            <el-row :gutter="20">
              <el-col 
                v-for="(value, index) in coreValues" 
                :key="index" 
                :xs="24" 
                :sm="12" 
                :md="8"
              >
                <el-card class="value-card">
                  <h3>{{ value.localizedTitle }}</h3>
                  <p>{{ value.localizedContent }}</p>
                </el-card>
              </el-col>
            </el-row>
          </section>
        </div>
      </el-main>
    </el-container>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed, watch } from 'vue'
import { useAboutStore } from '@/stores/about'
import { useAppStore } from '@/stores/app'

const aboutStore = useAboutStore()
const appStore = useAppStore()
const loading = ref(true)
const error = ref('')

// 添加语言依赖，确保语言切换时重新计算
const companyIntro = computed(() => {
  // 添加语言依赖
  appStore.locale // 依赖语言变化
  const item = aboutStore.aboutContent.find(item => item.section_type === 'company_intro')
  if (!item) return null
  
  return {
    ...item,
    localizedTitle: getLocalizedTitle(item),
    localizedContent: getLocalizedContent(item)
  }
})

const developmentHistory = computed(() => {
  // 添加语言依赖
  appStore.locale // 依赖语言变化
  const items = aboutStore.aboutContent
    .filter(item => item.section_type === 'development_history')
    .sort((a, b) => a.order - b.order)
  
  return items.map(item => ({
    ...item,
    localizedTitle: getLocalizedTitle(item),
    localizedContent: getLocalizedContent(item)
  }))
})

const coreValues = computed(() => {
  // 添加语言依赖
  appStore.locale // 依赖语言变化
  const items = aboutStore.aboutContent
    .filter(item => item.section_type === 'core_values')
    .sort((a, b) => a.order - b.order)
  
  return items.map(item => ({
    ...item,
    localizedTitle: getLocalizedTitle(item),
    localizedContent: getLocalizedContent(item)
  }))
})

// 根据当前语言获取本地化标题
const getLocalizedTitle = (item: any) => {
  if (!item) return ''
  
  if (isChineseLanguage()) {
    return item.title_zh
  } else if (isGermanLanguage()) {
    // 德语：优先显示德语，如果没有德语，显示英文，如果英文也没有，显示中文
    return item.title_de || item.title_en || item.title_zh
  } else if (isRussianLanguage()) {
    // 俄语：优先显示俄语，如果没有俄语，显示英文，如果英文也没有，显示中文
    return item.title_ru || item.title_en || item.title_zh
  } else {
    // 其他语言：显示英文，如果没有英文，显示中文
    return item.title_en || item.title_zh
  }
}

// 根据当前语言获取本地化内容
const getLocalizedContent = (item: any) => {
  if (!item) return ''
  
  if (isChineseLanguage()) {
    return item.content_zh
  } else if (isGermanLanguage()) {
    // 德语：优先显示德语，如果没有德语，显示英文，如果英文也没有，显示中文
    return item.content_de || item.content_en || item.content_zh
  } else if (isRussianLanguage()) {
    // 俄语：优先显示俄语，如果没有俄语，显示英文，如果英文也没有，显示中文
    return item.content_ru || item.content_en || item.content_zh
  } else {
    // 其他语言：显示英文，如果没有英文，显示中文
    return item.content_en || item.content_zh
  }
}

// 检测是否为中文语言
const isChineseLanguage = () => {
  return appStore.locale.startsWith('zh') || appStore.locale === 'zh-CN' || appStore.locale === 'zh-TW'
}

// 检测是否为德语语言
const isGermanLanguage = () => {
  return appStore.locale.startsWith('de') || appStore.locale === 'de-DE' || appStore.locale === 'de'
}

// 检测是否为俄语语言
const isRussianLanguage = () => {
  return appStore.locale.startsWith('ru') || appStore.locale === 'ru-RU' || appStore.locale === 'ru'
}

const fetchAboutData = async () => {
  loading.value = true
  error.value = ''
  
  try {
    await aboutStore.fetchAboutContent()
    console.log('About data loaded:', aboutStore.aboutContent)
  } catch (err) {
    error.value = appStore.locale.startsWith('zh') 
      ? '加载关于页面内容失败，请稍后重试'
      : 'Failed to load about content, please try again later'
    console.error('Failed to fetch about content:', err)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchAboutData()
})

// 监听语言变化，重新计算内容
watch(() => appStore.locale, () => {
  // 不需要重新获取数据，因为数据已经包含所有语言版本
  // 计算属性会自动重新计算，因为依赖了 appStore.locale
})
</script>

<style scoped>
.about {
  min-height: 60vh;
  padding: 20px 0;
}

.page-header {
  text-align: center;
  padding: 2rem 0;
}

.page-header h1 {
  font-size: 2.5rem;
  margin-bottom: 1rem;
  color: #303133;
  font-weight: 600;
}

.description {
  color: #606266;
  font-size: 1.2rem;
  margin-bottom: 3rem;
  max-width: 600px;
  margin-left: auto;
  margin-right: auto;
}

.loading-container,
.error-container {
  padding: 3rem 0;
  text-align: center;
}

.about-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.section {
  margin-bottom: 4rem;
}

.section-title {
  font-size: 1.8rem;
  color: #303133;
  margin-bottom: 2rem;
  text-align: center;
  font-weight: 600;
  position: relative;
}

.section-title::after {
  content: '';
  display: block;
  width: 60px;
  height: 3px;
  background: linear-gradient(90deg, #409EFF, #67C23A);
  margin: 1rem auto;
  border-radius: 2px;
}

.section-content {
  line-height: 1.8;
  font-size: 1.1rem;
  color: #606266;
}

.intro-image {
  margin-top: 2rem;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  max-width: 100%;
  height: auto;
}

.development-history {
  background: #f8f9fa;
  padding: 3rem 2rem;
  border-radius: 12px;
  margin: 3rem 0;
}

.core-values {
  margin-top: 3rem;
}

.value-card {
  height: 100%;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
  border: none;
  border-radius: 12px;
}

.value-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
}

.value-card h3 {
  color: #409EFF;
  margin-bottom: 1rem;
  font-size: 1.3rem;
}

.value-card p {
  color: #606266;
  line-height: 1.6;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .page-header h1 {
    font-size: 2rem;
  }
  
  .description {
    font-size: 1rem;
  }
  
  .section-title {
    font-size: 1.5rem;
  }
  
  .development-history {
    padding: 2rem 1rem;
  }
  
  .section-content {
    font-size: 1rem;
  }
}
</style>