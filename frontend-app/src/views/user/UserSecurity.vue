<template>
  <div class="user-security-page">
    <div class="page-header">
      <h2>{{ $t('user.security.title') }}</h2>
      <p>{{ $t('user.security.description') }}</p>
    </div>
    
    <el-card class="security-card">
      <template #header>
        <h3>{{ $t('user.security.password.title') }}</h3>
      </template>
      
      <el-form 
        :model="passwordForm" 
        :rules="passwordRules" 
        ref="passwordFormRef" 
        label-width="120px"
      >
        <el-form-item :label="$t('user.security.password.current')" prop="current_password">
          <el-input 
            v-model="passwordForm.current_password" 
            type="password" 
            :placeholder="$t('user.security.password.currentPlaceholder')"
          />
        </el-form-item>
        
        <el-form-item :label="$t('user.security.password.new')" prop="new_password">
          <el-input 
            v-model="passwordForm.new_password" 
            type="password" 
            :placeholder="$t('user.security.password.newPlaceholder')"
          />
        </el-form-item>
        
        <el-form-item :label="$t('user.security.password.confirm')" prop="confirm_password">
          <el-input 
            v-model="passwordForm.confirm_password" 
            type="password" 
            :placeholder="$t('user.security.password.confirmPlaceholder')"
          />
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" @click="changePassword" :loading="passwordLoading">
            {{ $t('user.security.password.change') }}
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>
    
    <el-card class="security-card">
      <template #header>
        <h3>{{ $t('user.security.sessions.title') }}</h3>
      </template>
      
      <div class="sessions-list">
        <div class="session-item" v-for="session in sessions" :key="session.id">
          <div class="session-info">
            <div class="session-device">
              <el-icon><Monitor /></el-icon>
              <span>{{ session.device }}</span>
            </div>
            <div class="session-details">
              <span class="session-ip">{{ session.ip_address }}</span>
              <span class="session-time">{{ session.last_activity }}</span>
            </div>
          </div>
          <el-button 
            v-if="!session.current" 
            size="small" 
            type="danger" 
            @click="logoutSession(session.id)"
          >
            {{ $t('user.security.sessions.logout') }}
          </el-button>
        </div>
      </div>
    </el-card>
    
    <el-card class="security-card">
      <template #header>
        <h3>{{ $t('user.security.twoFactor.title') }}</h3>
      </template>
      
      <div class="two-factor">
        <p>{{ $t('user.security.twoFactor.description') }}</p>
        <el-switch 
          v-model="twoFactorEnabled" 
          :active-text="$t('user.security.twoFactor.enabled')"
          :inactive-text="$t('user.security.twoFactor.disabled')"
          @change="onTwoFactorChange"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { Monitor } from '@element-plus/icons-vue'
import { userService } from '@/services/user'

interface PasswordForm {
  current_password: string
  new_password: string
  confirm_password: string
}

interface Session {
  id: string
  device: string
  ip_address: string
  last_activity: string
  current: boolean
}

const passwordFormRef = ref<FormInstance>()
const passwordLoading = ref(false)
const twoFactorEnabled = ref(false)
const sessionsLoading = ref(false)

const passwordForm = reactive<PasswordForm>({
  current_password: '',
  new_password: '',
  confirm_password: ''
})

const validateConfirmPassword = (_: any, value: string, callback: any) => {
  if (value !== passwordForm.new_password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const passwordRules: FormRules = {
  current_password: [
    { required: true, message: '请输入当前密码', trigger: 'blur' }
  ],
  new_password: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 8, message: '密码长度至少8位', trigger: 'blur' }
  ],
  confirm_password: [
    { required: true, message: '请确认新密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

const sessions = ref<Session[]>([])

const loadSessions = async () => {
  sessionsLoading.value = true
  try {
    const sessionsData = await userService.getSessions()
    sessions.value = sessionsData
  } catch (error: any) {
    ElMessage.error('获取会话列表失败')
    // 使用模拟数据作为后备
    sessions.value = [
      {
        id: '1',
        device: 'Chrome on Windows',
        ip_address: '192.168.1.100',
        last_activity: '2分钟前',
        current: true
      }
    ]
  } finally {
    sessionsLoading.value = false
  }
}

// 组件挂载时加载会话列表
loadSessions()

const changePassword = async () => {
  if (!passwordFormRef.value) return
  
  try {
    await passwordFormRef.value.validate()
    passwordLoading.value = true
    
    await userService.changePassword({
      current_password: passwordForm.current_password,
      new_password: passwordForm.new_password,
      confirm_password: passwordForm.confirm_password
    })
    
    ElMessage.success('密码修改成功')
    passwordFormRef.value.resetFields()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.error || '密码修改失败')
  } finally {
    passwordLoading.value = false
  }
}

const logoutSession = async (sessionId: string) => {
  try {
    await userService.logoutSession(sessionId)
    ElMessage.success('会话已退出')
    // 重新加载会话列表
    loadSessions()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.error || '退出会话失败')
  }
}

const toggleTwoFactor = async (enabled: boolean) => {
  try {
    await userService.toggleTwoFactor(enabled)
    ElMessage.success(enabled ? '双因素认证已启用' : '双因素认证已禁用')
  } catch (error: any) {
    ElMessage.error(error.response?.data?.error || '操作失败')
    // 恢复开关状态
    twoFactorEnabled.value = !enabled
  }
}

const onTwoFactorChange = async (val: string | number | boolean) => {
  const enabled = Boolean(val)
  await toggleTwoFactor(enabled)
}
</script>

<style scoped>
.user-security-page {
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

.security-card {
  margin-bottom: var(--spacing-lg);
}

.security-card h3 {
  margin: 0;
  color: var(--text-primary);
}

.sessions-list {
  .session-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: var(--spacing-md) 0;
    border-bottom: 1px solid var(--border-color);
    
    &:last-child {
      border-bottom: none;
    }
  }
  
  .session-info {
    flex: 1;
  }
  
  .session-device {
    display: flex;
    align-items: center;
    gap: var(--spacing-sm);
    margin-bottom: var(--spacing-xs);
    font-weight: 500;
  }
  
  .session-details {
    display: flex;
    gap: var(--spacing-lg);
    font-size: 0.9rem;
    color: var(--text-secondary);
  }
  
  .session-ip {
    font-family: monospace;
  }
}

.two-factor {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.two-factor p {
  margin: 0;
  color: var(--text-secondary);
}

@media (max-width: 768px) {
  .two-factor {
    flex-direction: column;
    gap: var(--spacing-md);
    align-items: flex-start;
  }
  
  .session-item {
    flex-direction: column;
    gap: var(--spacing-md);
    align-items: flex-start !important;
  }
  
  .session-details {
    flex-direction: column;
    gap: var(--spacing-xs) !important;
  }
}
</style>