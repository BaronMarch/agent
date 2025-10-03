<template>
  <div class="user-messages-page">
    <div class="page-header">
      <h2>{{ $t('user.messages.title') }}</h2>
      <p>{{ $t('user.messages.description') }}</p>
    </div>
    
    <el-card class="messages-card">
      <template #header>
        <div class="card-header">
          <span>{{ $t('user.messages.inbox') }}</span>
          <el-button type="primary" size="small" @click="refreshMessages">
            <el-icon><Refresh /></el-icon>
            {{ $t('common.refresh') }}
          </el-button>
        </div>
      </template>
      
      <el-tabs v-model="activeTab" class="messages-tabs">
        <el-tab-pane :label="$t('user.messages.tabs.all')" name="all">
          <message-list 
            :messages="filteredMessages" 
            :loading="loading" 
            @refresh="refreshMessages"
          />
        </el-tab-pane>
        
        <el-tab-pane :label="$t('user.messages.tabs.unread')" name="unread">
          <message-list 
            :messages="unreadMessages" 
            :loading="loading" 
            @refresh="refreshMessages"
          />
        </el-tab-pane>
        
        <el-tab-pane :label="$t('user.messages.tabs.important')" name="important">
          <message-list 
            :messages="importantMessages" 
            :loading="loading" 
            @refresh="refreshMessages"
          />
        </el-tab-pane>
        
        <el-tab-pane :label="$t('user.messages.tabs.sent')" name="sent">
          <message-history-list 
            :messages="sentMessages" 
            :loading="sentLoading" 
            @refresh="refreshSentMessages"
          />
        </el-tab-pane>
      </el-tabs>
      
      <div class="pagination-container" v-if="total > 0">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Refresh } from '@element-plus/icons-vue'
import MessageList from './MessageList.vue'
import MessageHistoryList from './MessageHistoryList.vue'
import { userMessageService } from '@/services/user-messages'
import { messageService } from '@/services/messages'

interface UserMessage {
  id: number
  subject: string
  content: string
  sender: string
  sender_avatar?: string
  is_read: boolean
  is_important: boolean
  created_at: string
  attachments?: number
  message_type?: 'received' | 'sent'
  display_sender?: string
  is_sent?: boolean
  original_data?: any
}

const route = useRoute()
const activeTab = ref<'all' | 'unread' | 'important' | 'sent'>(
  (route.query.tab as 'all' | 'unread' | 'important' | 'sent') || 'all'
)
const loading = ref(false)
const sentLoading = ref(false)
const messages = ref<UserMessage[]>([])
const sentMessages = ref<any[]>([])
const total = ref(0)
const sentTotal = ref(0)
const currentPage = ref(1)
const sentCurrentPage = ref(1)
const pageSize = ref(10)

const filteredMessages = computed(() => {
  // 当查看"全部"标签时，包含接收的消息和已发送的消息
  if (activeTab.value === 'all') {
    // 合并接收的消息和已发送的消息
    const receivedMessages = messages.value.map(msg => ({
      ...msg,
      message_type: 'received' as const,
      display_sender: msg.sender,
      is_sent: false
    }))
    
    const formattedSentMessages = sentMessages.value.map(msg => ({
      id: msg.id,
      subject: msg.name || msg.subject || '未命名消息',
      content: msg.content,
      sender: '我',
      sender_avatar: undefined,
      is_read: true,
      is_important: false,
      created_at: msg.created_at,
      attachments: 0,
      message_type: 'sent' as const,
      display_sender: '我',
      is_sent: true,
      original_data: msg
    }))
    
    // 合并并排序：已发送消息优先，然后按时间排序
    const allMessages = [...formattedSentMessages, ...receivedMessages]
    
    // 按类型和时间排序：已发送消息在前，然后按时间倒序
    return allMessages.sort((a, b) => {
      // 优先按类型排序：已发送消息在前
      if (a.is_sent !== b.is_sent) {
        return a.is_sent ? -1 : 1
      }
      // 相同类型按时间倒序
      return new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
    })
  }
  
  // 其他标签只显示接收的消息
  return messages.value
})

const unreadMessages = computed(() => {
  return messages.value.filter(msg => !msg.is_read)
})

const importantMessages = computed(() => {
  return messages.value.filter(msg => msg.is_important)
})

const loadMessages = async () => {
  loading.value = true
  try {
    const response = await userMessageService.getMessages({
      page: currentPage.value,
      page_size: pageSize.value,
      tab: activeTab.value as 'all' | 'unread' | 'important'
    })
    messages.value = response.results
    total.value = response.count
  } catch (error: any) {
    ElMessage.error('获取消息失败')
    // 使用模拟数据作为后备
    messages.value = [
      {
        id: 1,
        subject: '订单确认通知',
        content: '您的订单 ORD20250001 已确认支付，我们将尽快安排发货。',
        sender: '系统管理员',
        is_read: true,
        is_important: true,
        created_at: '2025-09-10 14:30:00',
        attachments: 0
      }
    ]
    total.value = 1
  } finally {
    loading.value = false
  }
}

const refreshMessages = () => {
  currentPage.value = 1
  loadMessages()
  // 如果当前在"全部"标签，同时刷新已发送消息
  if (activeTab.value === 'all') {
    refreshSentMessages()
  }
}

const handleSizeChange = (size: number) => {
  pageSize.value = size
  loadMessages()
}

const handleCurrentChange = (page: number) => {
  currentPage.value = page
  loadMessages()
}

const loadSentMessages = async () => {
  if (activeTab.value !== 'sent') return
  
  sentLoading.value = true
  try {
    const response = await messageService.getUserMessages()
    sentMessages.value = response
    sentTotal.value = response.length
  } catch (error: any) {
    ElMessage.error('获取发送消息失败')
    // 使用模拟数据作为后备
    sentMessages.value = [
      {
        id: 1,
        name: '技术支持',
        email: 'support@example.com',
        content: '关于产品功能的咨询',
        status: 'approved',
        created_at: '2025-09-10 14:30:00',
        company: '测试公司',
        phone: '13800138000'
      }
    ]
    sentTotal.value = 1
  } finally {
    sentLoading.value = false
  }
}

const refreshSentMessages = () => {
  sentCurrentPage.value = 1
  loadSentMessages()
}

onMounted(() => {
  loadMessages()
  // 预加载已发送消息，确保"全部"标签能显示完整数据
  loadSentMessages()
})

watch(activeTab, (newTab) => {
  if (newTab === 'sent') {
    loadSentMessages()
  }
  // 切换到"全部"标签时确保已发送消息已加载
  if (newTab === 'all' && sentMessages.value.length === 0) {
    loadSentMessages()
  }
})
</script>

<style scoped>
.user-messages-page {
  max-width: 1000px;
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

.messages-card {
  margin-bottom: var(--spacing-xl);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.messages-tabs {
  :deep(.el-tabs__header) {
    margin-bottom: 0;
  }
  
  :deep(.el-tabs__content) {
    padding: var(--spacing-md) 0;
  }
}

.pagination-container {
  margin-top: var(--spacing-lg);
  display: flex;
  justify-content: flex-end;
}

@media (max-width: 768px) {
  .card-header {
    flex-direction: column;
    gap: var(--spacing-sm);
    align-items: flex-start;
  }
  
  .messages-card {
    margin: var(--spacing-md);
  }
}
</style>