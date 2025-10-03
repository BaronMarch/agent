<template>
  <div class="user-profile-page">
    <div class="page-header">
      <h2>{{ $t('user.profile.title') }}</h2>
      <p>{{ $t('user.profile.description') }}</p>
    </div>
    
    <el-form 
      :model="formData" 
      :rules="rules" 
      ref="profileForm" 
      label-width="120px"
      class="profile-form"
    >
      <el-row :gutter="24">
        <el-col :span="12">
          <el-form-item :label="$t('user.profile.avatar')" prop="avatar">
            <el-upload
              class="avatar-uploader"
              action="/api/upload/"
              :show-file-list="false"
              :on-success="handleAvatarSuccess"
              :before-upload="beforeAvatarUpload"
            >
              <img v-if="formData.avatar" :src="formData.avatar" class="avatar" />
              <el-icon v-else class="avatar-uploader-icon"><Plus /></el-icon>
            </el-upload>
          </el-form-item>
        </el-col>
        
        <el-col :span="12">
          <el-form-item :label="$t('user.profile.username')" prop="username">
            <div class="username-modifier">
              <el-input 
                v-model="formData.username" 
                :readonly="!canEditUsername" 
                :class="{ 'readonly-input': !canEditUsername }"
              />
              <el-button 
                v-if="!editingUsername && canEditUsername"
                @click="startEditUsername" 
                type="primary" 
                size="small"
                class="edit-username-btn"
              >
                修改
              </el-button>
              <template v-if="editingUsername">
                <el-button @click="cancelEditUsername" size="small">取消</el-button>
                <el-button @click="saveUsername" type="primary" size="small" :loading="savingUsername">
                  保存
                </el-button>
              </template>
            </div>
            <div class="field-help">
              <small v-if="canEditUsername">登录用户名一年只能修改一次</small>
              <small v-else-if="nextUsernameModifyDate">
                用户名修改已锁定，下次可修改时间：{{ nextUsernameModifyDate }}
              </small>
              <small v-else>用户名修改已锁定</small>
            </div>
          </el-form-item>
        </el-col>
      </el-row>

      <el-row :gutter="24">
        <el-col :span="12">
          <el-form-item :label="$t('user.profile.email')" prop="email">
            <el-input v-model="formData.email" type="email" />
          </el-form-item>
        </el-col>
        
        <el-col :span="12">
          <el-form-item :label="$t('user.profile.phone')" prop="phone">
            <el-input v-model="formData.phone" />
          </el-form-item>
        </el-col>
      </el-row>

      <el-row :gutter="24">
        <el-col :span="12">
          <el-form-item :label="$t('user.profile.firstName')" prop="first_name">
            <el-input v-model="formData.first_name" />
          </el-form-item>
        </el-col>
        
        <el-col :span="12">
          <el-form-item :label="$t('user.profile.lastName')" prop="last_name">
            <el-input v-model="formData.last_name" />
          </el-form-item>
        </el-col>
      </el-row>

      <el-form-item :label="$t('user.profile.company')" prop="company">
        <el-input v-model="formData.company" />
      </el-form-item>

      <el-form-item>
        <el-button type="primary" @click="submitForm" :loading="loading">
          {{ $t('common.save') }}
        </el-button>
        <el-button @click="resetForm">
          {{ $t('common.reset') }}
        </el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'
import { authService } from '@/services/auth'
import { userService } from '@/services/user'

interface ProfileForm {
  avatar?: string
  username: string
  email: string
  phone?: string
  first_name?: string
  last_name?: string
  company?: string
}

const authStore = useAuthStore()
const profileForm = ref<FormInstance>()
const loading = ref(false)

// 用户名修改相关变量
const editingUsername = ref(false)
const savingUsername = ref(false)
const canEditUsername = ref(true)
const nextUsernameModifyDate = ref('')
const originalUsername = ref('')

const formData = reactive<ProfileForm>({
  avatar: '',
  username: '',
  email: '',
  phone: '',
  first_name: '',
  last_name: '',
  company: ''
})

const rules: FormRules = {
  email: [
    { required: true, message: '请输入邮箱地址', trigger: 'blur' },
    { type: 'email', message: '请输入有效的邮箱地址', trigger: 'blur' }
  ],
  phone: [
    { pattern: /^1[3-9]\d{9}$/, message: '请输入有效的手机号码', trigger: 'blur' }
  ]
}

const loadUserData = async () => {
  try {
    const user = await authService.getCurrentUser()
    console.log('User data loaded:', user)
    Object.assign(formData, user)
    
    // 更新用户名修改权限信息
    canEditUsername.value = user.can_modify_username || false
    nextUsernameModifyDate.value = user.next_username_modification_date || ''
  } catch (error) {
    console.error('Failed to load user data:', error)
    ElMessage.error('获取用户信息失败')
  }
}

const handleAvatarSuccess = (response: any) => {
  formData.avatar = response.url
  ElMessage.success('头像上传成功')
}

const beforeAvatarUpload = (file: File) => {
  const isJPGOrPNG = file.type === 'image/jpeg' || file.type === 'image/png'
  const isLt2M = file.size / 1024 / 1024 < 2

  if (!isJPGOrPNG) {
    ElMessage.error('头像只能是 JPG 或 PNG 格式!')
  }
  if (!isLt2M) {
    ElMessage.error('头像大小不能超过 2MB!')
  }
  return isJPGOrPNG && isLt2M
}

const submitForm = async () => {
  if (!profileForm.value) return
  
  try {
    await profileForm.value.validate()
    loading.value = true
    
    await userService.updateProfile(formData)
    
    ElMessage.success('个人信息更新成功')
    if (authStore.user) {
      authStore.setUser({ ...authStore.user, ...formData })
    }
  } catch (error: any) {
    ElMessage.error(error.response?.data?.error || '更新失败，请检查表单')
  } finally {
    loading.value = false
  }
}

const resetForm = () => {
  loadUserData()
}

// 用户名修改相关方法
const startEditUsername = () => {
  editingUsername.value = true
  originalUsername.value = formData.username
}

const cancelEditUsername = () => {
  editingUsername.value = false
  formData.username = originalUsername.value
}

const saveUsername = async () => {
  if (!formData.username.trim()) {
    ElMessage.error('用户名不能为空')
    return
  }
  
  try {
    savingUsername.value = true
    
    const apiUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000'
    console.log('Attempting to update username to:', formData.username.trim())
    
    const csrfToken = document.cookie.match(/csrftoken=([^;]+)/)?.[1]
    const response = await fetch(`${apiUrl}/api/users/update-username/`, {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrfToken || '',
      },
      credentials: 'include',
      body: JSON.stringify({
        username: formData.username.trim()
      })
    })
    
    console.log('Response status:', response.status)
    console.log('Response headers:', response.headers)
    
    if (response.ok) {
      const data = await response.json()
      console.log('Update successful:', data)
      ElMessage.success('用户名修改成功')
      editingUsername.value = false
      originalUsername.value = formData.username
      
      // 更新store中的用户信息
      if (authStore.user) {
        authStore.setUser({ ...authStore.user, username: formData.username })
      }
      
      // 重新加载用户数据以获取最新的修改时间信息
      await loadUserData()
    } else {
      const errorData = await response.json()
      console.log('Update failed:', errorData)
      ElMessage.error(errorData.error || errorData.detail || '修改失败')
    }
  } catch (error) {
    console.error('Update username failed:', error)
    ElMessage.error('网络错误，请稍后重试')
  } finally {
    savingUsername.value = false
  }
}

const checkUsernameModifyPermission = async () => {
  try {
    const apiUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000'
    const response = await fetch(`${apiUrl}/api/users/me/`, {
      credentials: 'include'
    })
    
    if (response.ok) {
      const userData = await response.json()
      canEditUsername.value = userData.can_modify_username || false
      nextUsernameModifyDate.value = userData.next_username_modification_date || ''
    }
  } catch (error) {
    console.error('Failed to check username modify permission:', error)
  }
}

onMounted(async () => {
  console.log('UserProfile component mounted')
  await loadUserData()
  await checkUsernameModifyPermission()
})
</script>

<style scoped>
.user-profile-page {
  max-width: 800px;
}

.page-header {
  margin-bottom: var(--spacing-xl);
}

.page-header h2 {
  color: var(--text-primary);
  margin-bottom: var(--spacing-xs);
}

.page-header p {
  color: var(--text-secondary);
  margin: 0;
}

.profile-form {
  background: white;
  padding: var(--spacing-xl);
  border-radius: var(--border-radius-lg);
  box-shadow: var(--shadow-md);
}

.avatar-uploader {
  :deep(.el-upload) {
    border: 2px dashed var(--border-color);
    border-radius: 6px;
    cursor: pointer;
    position: relative;
    overflow: hidden;
    transition: var(--transition-base);
  }
  
  :deep(.el-upload:hover) {
    border-color: var(--primary-color);
  }
}

.avatar-uploader-icon {
  font-size: 28px;
  color: #8c939d;
  width: 120px;
  height: 120px;
  line-height: 120px;
  text-align: center;
}

.avatar {
  width: 120px;
  height: 120px;
  display: block;
  object-fit: cover;
}

@media (max-width: 768px) {
  .profile-form {
    padding: var(--spacing-lg);
  }
  
  :deep(.el-form-item__label) {
    text-align: left !important;
  }
}

.readonly-input {
  :deep(.el-input__inner) {
    background-color: #f5f7fa;
    color: #606266;
    cursor: not-allowed;
  }
}

.field-help {
  margin-top: 4px;
  color: #909399;
  font-size: 12px;
}

.username-modifier {
  display: flex;
  align-items: center;
  gap: 8px;
}

.username-modifier .el-input {
  flex: 1;
}

.edit-username-btn {
  flex-shrink: 0;
}
</style>