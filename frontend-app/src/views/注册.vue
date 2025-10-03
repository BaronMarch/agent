<template>
  <div class="register">
    <el-container>
      <el-main>
        <div class="page-header">
          <h1>{{ $t('auth.register.title') }}</h1>
          <p class="description">{{ $t('auth.register.description') }}</p>
        </div>
        
        <el-card class="register-card">
          <el-form :model="form" :rules="rules" ref="registerForm">
            <el-form-item :label="$t('auth.username')" prop="username">
              <el-input 
                v-model="form.username" 
                :placeholder="$t('auth.usernamePlaceholder')"
              />
            </el-form-item>
            
            <el-form-item :label="$t('auth.firstName')" prop="first_name">
              <el-input 
                v-model="form.first_name" 
                :placeholder="$t('auth.firstNamePlaceholder')"
              />
            </el-form-item>
            
            <el-form-item :label="$t('auth.email')" prop="email">
              <el-input 
                v-model="form.email" 
                type="email"
                :placeholder="$t('auth.emailPlaceholder')"
              />
            </el-form-item>
            
            <el-form-item :label="$t('auth.password')" prop="password">
              <el-input 
                v-model="form.password" 
                type="password"
                :placeholder="$t('auth.passwordPlaceholder')"
                show-password
              />
            </el-form-item>
            
            <el-form-item :label="$t('auth.confirmPassword')" prop="confirmPassword">
              <el-input 
                v-model="form.confirmPassword" 
                type="password"
                :placeholder="$t('auth.confirmPasswordPlaceholder')"
                show-password
              />
            </el-form-item>
            
            <el-form-item>
              <el-button 
                type="primary" 
                @click="submitForm"
                :loading="loading"
                class="register-btn"
              >
                {{ $t('auth.register.submit') }}
              </el-button>
              
              <el-button @click="goToLogin">
                {{ $t('auth.login.title') }}
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-main>
    </el-container>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { authService } from '@/services/auth'
import type { FormInstance, FormRules } from 'element-plus'

const router = useRouter()
const registerForm = ref<FormInstance>()

const form = ref({
  username: '',
  email: '',
  password: '',
  confirmPassword: '',
  first_name: ''
})

const loading = ref(false)

const validatePassword = (_rule: any, value: string, callback: any) => {
  if (value === '') {
    callback(new Error('请确认密码'))
  } else if (value !== form.value.password) {
    callback(new Error('两次输入密码不一致'))
  } else {
    callback()
  }
}

const rules: FormRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, message: '用户名长度至少3位', trigger: 'blur' }
  ],
  first_name: [
    { required: true, message: '请输入姓名', trigger: 'blur' },
    { min: 2, message: '姓名长度至少2位', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱地址', trigger: 'blur' },
    { type: 'email', message: '请输入有效的邮箱地址', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度至少6位', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    { validator: validatePassword, trigger: 'blur' }
  ]
}

const submitForm = async () => {
  if (!registerForm.value) return
  
  const valid = await registerForm.value.validate()
  if (!valid) return
  
  loading.value = true
  try {
    await authService.register({
      username: form.value.username,
      email: form.value.email,
      password: form.value.password,
      first_name: form.value.first_name
    })
    
    // Session认证，不需要存储token
    ElMessage.success('注册成功')
    router.push('/')
  } catch (error: any) {
    console.error('Register error details:', error)
    console.error('Error response:', error.response)
    console.error('Error message:', error.message)
    
    if (error.response?.data) {
      // 处理字段级错误
      const errorData = error.response.data
      if (typeof errorData === 'object') {
        const errorMessages = []
        for (const [_, messages] of Object.entries(errorData)) {
          if (Array.isArray(messages)) {
            errorMessages.push(...messages)
          } else if (typeof messages === 'string') {
            errorMessages.push(messages)
          }
        }
        if (errorMessages.length > 0) {
          ElMessage.error(errorMessages.join('，'))
        } else {
          ElMessage.error(errorData.message || '注册失败')
        }
      } else if (typeof errorData === 'string') {
        ElMessage.error(errorData)
      } else {
        ElMessage.error('注册失败')
      }
    } else if (error.message) {
      ElMessage.error(error.message)
    } else {
      ElMessage.error('注册失败，请检查网络连接')
    }
  } finally {
    loading.value = false
  }
}

const goToLogin = () => {
  router.push('/login')
}
</script>

<style scoped>
.register {
  min-height: 60vh;
  display: flex;
  align-items: center;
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

.register-card {
  max-width: 400px;
  margin: 0 auto;
  padding: 2rem;
}

.register-btn {
  width: 100%;
  margin-bottom: 1rem;
}
</style>