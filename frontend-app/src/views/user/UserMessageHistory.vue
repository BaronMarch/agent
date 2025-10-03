<template>
  <div class="user-message-history">
    <div class="page-header">
      <h2>{{ $t('user.messageHistory.title') }}</h2>
      <p>{{ $t('user.messageHistory.description') }}</p>
    </div>
    
    <el-card>
      <template #header>
        <div class="card-header">
          <span>{{ $t('user.messageHistory.myMessages') }}</span>
          <el-button 
            type="primary" 
            size="small" 
            @click="refreshMessages"
            :loading="loading"
          >
            <el-icon><Refresh /></el-icon>
            {{ $t('common.refresh') }}
          </el-button>
        </div>
      </template>
      
      <el-alert 
        v-if="error"
        :title="$t('common.error')"
        type="error"
        :description="error"
        show-icon
        closable
        @close="error = ''"
      />
      
      <el-empty 
        v-if="!loading && messages.length === 0"
        :description="$t('user.messageHistory.empty')"
      />
      
      <div v-else class="messages-list">
        <el-timeline>
          <el-timeline-item
            v-for="message in messages"
            :key="message.id"
            :timestamp="formatTime(message.created_at || '')"
            placement="top"
          >
            <el-card class="message-card">
              <template #header>
                <div class="message-header">
                  <span class="message-status" :class="message.status">
                    {{ getStatusText(message.status || '') }}
                  </span>
                  <span class="message-date">
                    {{ formatDate(message.created_at || '') }}
                  </span>
                </div>
              </template>
              
              <div class="message-content">
                <p class="message-text">{{ message.content }}</p>
                
                <div class="message-meta" v-if="message.company || message.phone">
                  <span v-if="message.company" class="meta-item">
                    <el-icon><OfficeBuilding /></el-icon>
                    {{ message.company }}
                  </span>
                  <span v-if="message.phone" class="meta-item">
                    <el-icon><Phone /></el-icon>
                    {{ message.phone }}
                  </span>
                </div>
              </div>
            </el-card>
          </el-timeline-item>
        </el-timeline>
        
        <el-pagination
          v-if="total > pageSize"
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50]"
          :total="total"
          layout="total, sizes, prev, pager, next"
          @current-change="fetchMessages"
          @size-change="handleSizeChange"
          class="pagination"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { Refresh, OfficeBuilding, Phone } from '@element-plus/icons-vue'
import { messageService } from '@/services/messages'
import { useI18n } from 'vue-i18n'

const { t } = useI18n()

interface UserMessage {
  id?: number
  name: string
  email: string
  phone?: string
  company?: string
  content: string
  status?: string
  ip_address?: string
  created_at?: string
}

const messages = ref<UserMessage[]>([])
const loading = ref(false)
const error = ref('')
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)

const fetchMessages = async () => {
  try {
    loading.value = true
    error.value = ''
    
    // 调用用户留言API获取当前用户的留言
    const response = await messageService.getUserMessages()
    messages.value = response
    total.value = messages.value.length
    
  } catch (err: any) {
    error.value = t('user.messageHistory.fetchError')
    console.error('获取留言历史失败:', err)
    console.error('错误详情:', err.response?.data || err.message)
  } finally {
    loading.value = false
  }
}

const refreshMessages = () => {
  currentPage.value = 1
  fetchMessages()
}

const handleSizeChange = (size: number) => {
  pageSize.value = size
  fetchMessages()
}

const formatTime = (time: string) => {
  if (!time) return ''
  return new Date(time).toLocaleTimeString()
}

const formatDate = (date: string) => {
  if (!date) return ''
  return new Date(date).toLocaleDateString()
}

const getStatusText = (status: string) => {
  const statusMap: Record<string, string> = {
    'pending': t('user.messageHistory.status.pending'),
    'approved': t('user.messageHistory.status.approved'),
    'rejected': t('user.messageHistory.status.rejected')
  }
  return statusMap[status] || status
}

onMounted(() => {
  fetchMessages()
})
</script>

<style scoped>
.user-message-history {
  max-width: 800px;
  margin: 0 auto;
}

.page-header {
  text-align: center;
  margin-bottom: 2rem;
}

.page-header h2 {
  color: var(--primary-black);
  margin-bottom: 0.5rem;
}

.page-header p {
  color: var(--text-secondary);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.messages-list {
  min-height: 300px;
}

.message-card {
  margin-bottom: 1rem;
}

.message-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.message-status {
  padding: 0.25rem 0.75rem;
  border-radius: 12px;
  font-size: 0.8rem;
  font-weight: 500;
}

.message-status.pending {
  background-color: #fff3cd;
  color: #856404;
}

.message-status.approved {
  background-color: #d4edda;
  color: #155724;
}

.message-status.rejected {
  background-color: #f8d7da;
  color: #721c24;
}

.message-date {
  color: var(--text-secondary);
  font-size: 0.9rem;
}

.message-content {
  line-height: 1.6;
}

.message-text {
  margin: 0 0 1rem 0;
  white-space: pre-wrap;
  color: var(--text-primary);
}

.message-meta {
  display: flex;
  gap: 1rem;
  flex-wrap: wrap;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  color: var(--text-secondary);
  font-size: 0.9rem;
}

.pagination {
  margin-top: 2rem;
  justify-content: center;
}

@media (max-width: 768px) {
  .message-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 0.5rem;
  }
  
  .message-meta {
    flex-direction: column;
    gap: 0.5rem;
  }
}
</style>