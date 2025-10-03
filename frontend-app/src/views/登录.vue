<template>
  <div class="login">
    <el-container>
      <el-main>
        <div class="page-header">
          <h1>{{ $t('auth.login.title') }}</h1>
          <p class="description">{{ $t('auth.login.description') }}</p>
        </div>
        
        <el-card class="login-card">
          <el-form :model="form" :rules="rules" ref="loginForm">
            <el-form-item :label="$t('auth.usernameOrEmail')" prop="username">
              <el-input 
                v-model="form.username" 
                :placeholder="$t('auth.usernameOrEmailPlaceholder')"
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
            
            <el-form-item>
              <el-button 
                type="primary" 
                @click="submitForm"
                :loading="loading"
                class="login-btn"
              >
                {{ $t('auth.login.submit') }}
              </el-button>
              
              <el-button @click="goToRegister">
                {{ $t('auth.register.title') }}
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
import { ElMessage, ElNotification } from 'element-plus'
import { authService } from '@/services/auth'
import { useAuthStore } from '@/stores/auth'
import type { FormInstance, FormRules } from 'element-plus'

const router = useRouter()
const loginForm = ref<FormInstance>()
const authStore = useAuthStore()

const form = ref({
  username: '',
  password: ''
})

const loading = ref(false)

const rules: FormRules = {
  username: [
    { required: true, message: '请输入用户名或邮箱', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度至少6位', trigger: 'blur' }
  ]
}

const submitForm = async () => {
  if (!loginForm.value) return
  
  const valid = await loginForm.value.validate()
  if (!valid) return
  
  loading.value = true
  try {
    const response = await authService.login({
      username: form.value.username,
      password: form.value.password
    })
    
    // 设置用户信息到store
    authStore.setUser(response.user)
    
    // Session认证，不需要存储token
    // 清除可能存在的旧token
    localStorage.removeItem('access_token')
    // 尝试使用ElMessage，如果失败则使用ElNotification
    try {
      ElMessage.success('登录成功')
    } catch (e) {
      console.warn('ElMessage failed, using ElNotification:', e)
      ElNotification({
        title: '登录成功',
        message: '欢迎回来！',
        type: 'success',
        duration: 2000
      })
    }
    router.push('/')
  } catch (error: any) {
    console.error('Login error:', error)
    
    // 更详细的错误处理
    let errorMessage = '登录失败'
    
    if (error.response) {
      // 服务器返回了错误响应
      const status = error.response.status
      const errorData = error.response.data
      
      console.log('Error response:', { status, errorData })
      
      if (status === 401) {
        if (errorData.error) {
          errorMessage = errorData.error
        } else if (errorData.detail) {
          errorMessage = errorData.detail
        }
      } else if (status === 400) {
        errorMessage = '请求格式错误'
      } else if (status === 500) {
        errorMessage = '服务器内部错误'
      }
    } else if (error.request) {
      // 请求已发送但没有收到响应
      errorMessage = '网络连接失败，请检查网络'
      console.log('Network error:', error.request)
    } else {
      // 请求配置错误
      errorMessage = error.message || '登录失败'
      console.log('Request config error:', error.message)
    }
    
    console.log('Final error message:', errorMessage)
    
    // 尝试使用ElMessage，如果失败则使用ElNotification
    try {
      console.log('Trying ElMessage...')
      ElMessage.error(errorMessage)
      console.log('ElMessage success')
    } catch (e) {
      console.warn('ElMessage failed, using ElNotification:', e)
      ElNotification({
        title: '登录失败',
        message: errorMessage,
        type: 'error',
        duration: 3000
      })
    }
    
    // 同时使用alert作为备选方案
    setTimeout(() => {
      alert(`登录失败: ${errorMessage}`)
    }, 100)
  } finally {
    loading.value = false
  }
}

const goToRegister = () => {
  router.push('/register')
}
</script>

<style scoped>
.login {
  min-height: calc(100vh - 70px);
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--background-light);
  padding: 2rem;
}

.page-header {
  text-align: center;
  padding: 3rem 0 2rem 0;
}

.page-header h1 {
  font-size: 2.5rem;
  margin-bottom: 0.5rem;
  color: var(--primary-black);
  font-weight: 700;
}

.description {
  color: var(--text-secondary);
  font-size: 1.2rem;
  margin-bottom: 2rem;
  opacity: 0.8;
}

.login-card {
  max-width: 440px;
  margin: 0 auto;
  padding: 2.5rem;
  border: none;
  border-radius: 12px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
  background: var(--background-white);
}

.login-card :deep(.el-form-item__label) {
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 0.5rem;
}

.login-card :deep(.el-input__wrapper) {
  border-radius: 8px;
  transition: all 0.3s ease;
}

.login-card :deep(.el-input__wrapper:hover) {
  box-shadow: 0 0 0 1px var(--primary-gold) inset;
}

.login-card :deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 0 0 2px var(--primary-gold) inset;
}

.login-btn {
  width: 100%;
  margin-bottom: 1rem;
  height: 48px;
  font-size: 1.1rem;
  font-weight: 600;
  background: var(--primary-black);
  border: 2px solid var(--primary-gold);
  color: var(--primary-gold);
  border-radius: 8px;
  transition: all 0.3s ease;
}

.login-btn:hover:not(.is-loading) {
  background: var(--primary-gold);
  color: var(--primary-black);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(212, 175, 55, 0.3);
}

.login-card :deep(.el-button:not(.login-btn)) {
  width: 100%;
  border: 1px solid var(--border-color);
  color: var(--text-secondary);
  transition: all 0.3s ease;
}

.login-card :deep(.el-button:not(.login-btn):hover) {
  border-color: var(--primary-gold);
  color: var(--primary-gold);
  background: rgba(212, 175, 55, 0.1);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .login {
    padding: 1rem;
  }
  
  .page-header h1 {
    font-size: 2rem;
  }
  
  .description {
    font-size: 1.1rem;
  }
  
  .login-card {
    padding: 2rem;
    margin: 0 1rem;
  }
}

@media (max-width: 480px) {
  .page-header h1 {
    font-size: 1.8rem;
  }
  
  .description {
    font-size: 1rem;
  }
  
  .login-card {
    padding: 1.5rem;
  }
  
  .login-btn {
    height: 44px;
    font-size: 1rem;
  }
}
</style>