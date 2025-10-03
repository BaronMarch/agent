<template>
  <div class="contact">
    <el-container>
      <el-main>
        <div class="page-header">
          <h1>{{ t('contact.title') }}</h1>
          <p class="description">{{ t('contact.description') }}</p>
        </div>
        
        <!-- 联系方式行 -->
        <div class="contact-info-row">
          <el-card>
            <div v-if="loadingContactInfo" class="loading-contact-info">
              <el-skeleton :rows="3" animated />
            </div>
            <div v-else class="contact-info-content">
              <div v-for="item in contactInfo" :key="item.id" class="contact-info-item">
                <el-icon>
                  <Location v-if="item.contact_type === 'address'" />
                  <Phone v-if="item.contact_type === 'phone'" />
                  <Message v-if="item.contact_type === 'email'" />
                </el-icon>
                <span>{{ getLocalizedValue(item) }}</span>
              </div>
            </div>
          </el-card>
        </div>

        <!-- 留言表单 -->
        <div class="contact-form-container">
          <el-row justify="center">
            <el-col :span="16">
              <el-card class="contact-form-card">
                <template #header>
                  <h3 class="form-title">{{ t('contact.title') }}</h3>
                </template>
                
                <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
                  <el-row :gutter="20">
                    <el-col :span="12">
                      <el-form-item :label="t('contact.name')" prop="name">
                        <el-input v-model="form.name" />
                      </el-form-item>
                    </el-col>
                    <el-col :span="12">
                      <el-form-item :label="t('contact.email')" prop="email">
                        <el-input v-model="form.email" />
                      </el-form-item>
                    </el-col>
                  </el-row>
                  
                  <el-row :gutter="20">
                    <el-col :span="12">
                      <el-form-item :label="t('contact.phone')" prop="phone">
                        <el-input v-model="form.phone" />
                      </el-form-item>
                    </el-col>
                    <el-col :span="12">
                      <el-form-item :label="t('contact.company')" prop="company">
                        <el-input v-model="form.company" />
                      </el-form-item>
                    </el-col>
                  </el-row>
                  
                  <el-form-item :label="t('contact.message')" prop="message">
                    <div class="message-with-cart" v-if="form.message.includes('产品清单')">
                      <el-tag type="success" size="small" class="cart-indicator">
                        <el-icon><ShoppingCart /></el-icon>
                        包含采购清单
                      </el-tag>
                    </div>
                    <el-input 
                      v-model="form.message" 
                      type="textarea" 
                      :rows="8"
                      :placeholder="t('contact.messagePlaceholder')"
                      class="message-textarea"
                    />
                    
                    <div class="import-cart-actions">
                      <el-button 
                        type="primary" 
                        link 
                        @click="importCartItems"
                        class="import-cart-btn"
                      >
                        <el-icon><ShoppingCart /></el-icon>
                        {{ t('cart.importCartItems') }}
                      </el-button>
                      
                      <el-button 
                        type="primary" 
                        link 
                        @click="showFileImport = true"
                        class="import-file-btn"
                      >
                        <el-icon><Upload /></el-icon>
                        {{ t('cart.importFile') }}
                      </el-button>
                      
                      <el-tooltip 
                        content="支持Excel/CSV格式的采购清单文件导入" 
                        placement="top"
                      >
                        <el-icon class="help-icon"><QuestionFilled /></el-icon>
                      </el-tooltip>
                    </div>
                  </el-form-item>
                  
                  <el-form-item>
                    <el-button 
                      type="primary" 
                      @click="submitForm"
                      :loading="submitting"
                      size="large"
                      class="submit-btn"
                    >
                      {{ t('contact.submit') }}
                    </el-button>
                  </el-form-item>
                </el-form>
              </el-card>
            </el-col>
          </el-row>
        </div>
      </el-main>
    </el-container>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { ShoppingCart, Location, Phone, Message, QuestionFilled } from '@element-plus/icons-vue'
import { messageService } from '@/services/messages'
import { useI18n } from 'vue-i18n'
import { useAuthStore } from '@/stores/auth'
import { useCartStore } from '@/stores/cart'
import { useAppStore } from '@/stores/app'
import { apiClient } from '@/services/api'

const { t } = useI18n()
const authStore = useAuthStore()
const cartStore = useCartStore()
const appStore = useAppStore()

const form = ref({
  name: '',
  email: '',
  phone: '',
  company: '',
  message: ''
})

// 自动填充登录用户信息
const autoFillUserInfo = () => {
  if (authStore.isLoggedIn && authStore.user) {
    const user = authStore.user
    form.value.name = user.first_name || user.name || ''
    form.value.email = user.email || ''
    form.value.phone = user.phone || ''
    form.value.company = user.company || ''
  }
}

const formRef = ref<FormInstance>()
const submitting = ref(false)
const contactInfo = ref<any[]>([])
const loadingContactInfo = ref(false)
const showFileImport = ref(false)

// 处理采购清单内容
const handleCartMessage = () => {
  const messageContent = localStorage.getItem('cartMessageContent')
  const totalItems = localStorage.getItem('cartTotalItems')
  
  if (messageContent) {
    form.value.message = messageContent
    
    // 自动生成更有意义的主题
    const itemsCount = parseInt(totalItems || '0')
    
    // 设置表单标题提示
    ElMessage.success({
      message: `采购清单内容已自动填充，共${itemsCount}件产品`,
      duration: 3000
    })
    
    // 清理localStorage
    localStorage.removeItem('cartMessageContent')
    localStorage.removeItem('cartTotalItems')
  }
}

// 导入采购车商品
const importCartItems = () => {
  if (cartStore.items.length === 0) {
    ElMessage.warning('采购车为空，请先添加商品到采购车')
    return
  }
  
  const messageContent = cartStore.generateMessageContent()
  form.value.message = messageContent
  
  ElMessage.success({
    message: `采购车商品已导入，共${cartStore.items.length}种商品`,
    duration: 3000
  })
}

// 获取联系信息
const fetchContactInfo = async () => {
  loadingContactInfo.value = true
  try {
    const response = await apiClient.get('/api/contact-info/')
    contactInfo.value = response.data
    console.log('Contact info loaded:', contactInfo.value)
  } catch (error) {
    console.error('Failed to fetch contact info:', error)
  } finally {
    loadingContactInfo.value = false
  }
}

// 根据当前语言获取本地化值
const getLocalizedValue = (item: any) => {
  if (!item) return ''
  
  if (isChineseLanguage()) {
    return item.value_zh
  } else if (isGermanLanguage()) {
    return item.value_de || item.value_en || item.value_zh
  } else if (isRussianLanguage()) {
    return item.value_ru || item.value_en || item.value_zh
  } else {
    return item.value_en || item.value_zh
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

// 检查是否有采购清单内容
onMounted(() => {
  handleCartMessage()
  autoFillUserInfo() // 自动填充用户信息
  fetchContactInfo() // 获取联系信息
})

// 监听语言变化，重新获取联系信息
watch(() => appStore.locale, () => {
  fetchContactInfo()
})

const rules: FormRules = {
  name: [
    { required: true, message: '请输入姓名', trigger: 'blur' },
    { min: 2, message: '姓名至少需要2个字符', trigger: 'blur' },
    { max: 100, message: '姓名不能超过100个字符', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入有效的邮箱地址', trigger: 'blur' }
  ],
  phone: [
    {
      validator: (_, value, callback) => {
        if (value && !/^[\d\s\-\(\)\+]+$/.test(value)) {
          callback(new Error('电话号码格式不正确'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ],
  company: [
    { max: 200, message: '公司名称不能超过200个字符', trigger: 'blur' }
  ],
  message: [
    { required: true, message: '请输入留言内容', trigger: 'blur' },
    { min: 10, message: '留言内容至少需要10个字符', trigger: 'blur' },
    { max: 2000, message: '留言内容不能超过2000个字符', trigger: 'blur' }
  ]
}

const submitForm = async () => {
  if (!formRef.value) return
  
  try {
    // 验证表单
    const valid = await formRef.value.validate()
    if (!valid) return
    
    submitting.value = true
    
    console.log('Submitting message:', form.value)
    
    // 构建留言数据，如果用户已登录，使用用户信息
    const messageData: any = {
      name: form.value.name,
      email: form.value.email,
      phone: form.value.phone,
      company: form.value.company,
      content: form.value.message
    }
    
    // 如果用户已登录，添加用户标识信息（后端会自动关联用户）
    if (authStore.isLoggedIn && authStore.user) {
      messageData.email = authStore.user.email // 确保使用登录用户的邮箱
      if (authStore.user.name) {
        messageData.name = authStore.user.name
      }
      if (authStore.user.first_name) {
        messageData.name = authStore.user.first_name
      }
    }
    
    const result = await messageService.createMessage(messageData)
    
    console.log('Message submitted successfully:', result)
    ElMessage.success('留言提交成功！我们会尽快与您联系。')
    
    // 重置表单
    formRef.value.resetFields()
    
    // 清空购物车（如果是通过购物车提交的留言）
    const cartStore = useCartStore()
    try {
      await cartStore.clearCart()
    } catch (error) {
      console.warn('购物车清空失败，但留言已提交成功:', error)
      // 购物车清空失败不影响留言提交，只记录警告
    }
    
  } catch (error: any) {
    console.error('Error submitting message:', error)
    
    if (error.response?.data) {
      // 显示后端验证错误
      const errors = error.response.data
      if (typeof errors === 'object') {
        Object.values(errors).forEach((errorMsg: any) => {
          if (Array.isArray(errorMsg)) {
            errorMsg.forEach(msg => ElMessage.error(msg))
          } else {
            ElMessage.error(errorMsg)
          }
        })
      } else {
        ElMessage.error(errors || '提交失败，请重试')
      }
    } else if (error.code === 'ECONNABORTED') {
      ElMessage.warning('网络连接较慢，但消息可能已成功提交。请勿重复提交。')
    } else if (error.message?.includes('Network Error')) {
      // 网络错误但后端可能已收到请求
      ElMessage.warning('网络连接问题，但消息可能已成功提交。请勿重复提交。')
    } else {
      ElMessage.error('提交失败，请重试')
    }
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped>
.contact {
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
  margin-bottom: 2rem;
}

.contact-content {
  max-width: 1000px;
  margin: 0 auto;
}

.message-with-cart {
  margin-bottom: 8px;
}

.cart-indicator {
  margin-bottom: 8px;
}

.cart-indicator .el-icon {
  margin-right: 4px;
}

.import-cart-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 8px;
}

.import-cart-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 14px;
}

.help-icon {
  color: #909399;
  cursor: help;
  font-size: 16px;
}

.help-icon:hover {
  color: #409eff;
}
</style>