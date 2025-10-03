<template>
  <div class="message-history-list">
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
    
    <div v-else class="messages-container">
      <el-timeline>
        <el-timeline-item
          v-for="message in paginatedMessages"
          :key="message.id"
          :timestamp="formatTime(message.created_at)"
          placement="top"
        >
          <el-card class="message-card">
            <template #header>
              <div class="message-header">
                <span class="message-status" :class="message.status">
                  {{ getStatusText(message.status) }}
                </span>
                <span class="message-date">
                  {{ formatDate(message.created_at) }}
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
        v-if="messages.length > pageSize"
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :page-sizes="[5, 10, 20]"
        :total="messages.length"
        layout="total, sizes, prev, pager, next"
        @current-change="$emit('refresh')"
        @size-change="handleSizeChange"
        class="pagination"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { OfficeBuilding, Phone } from '@element-plus/icons-vue'

const { t } = useI18n()

interface Props {
  messages: any[]
  loading?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  loading: false
})

const emit = defineEmits(['refresh'])

const error = ref('')
const currentPage = ref(1)
const pageSize = ref(10)

const paginatedMessages = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return props.messages.slice(start, end)
})

const formatTime = (time: string) => {
  return new Date(time).toLocaleTimeString()
}

const formatDate = (date: string) => {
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

const handleSizeChange = (size: number) => {
  pageSize.value = size
  currentPage.value = 1
}
</script>

<style scoped>
.message-history-list {
  min-height: 300px;
}

.messages-container {
  padding: var(--spacing-md);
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