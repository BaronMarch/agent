<template>
  <div class="message-list">
    <div class="empty-state" v-if="!loading && messages.length === 0">
      <el-empty description="暂无消息" />
    </div>
    
    <div class="messages" v-else>
      <div 
        v-for="message in messages" 
        :key="message.id" 
        class="message-item"
        :class="{ 
          unread: !message.is_read, 
          important: message.is_important,
          sent: message.is_sent,
          expanded: expandedMessages.includes(message.id)
        }"
      >
        <!-- 消息头部（可点击展开/折叠） -->
        <div class="message-header-section" @click="toggleExpand(message.id)">
          <el-avatar 
            :size="40" 
            :src="message.sender_avatar || '/avatars/default-avatar.png'" 
            class="message-avatar"
          />
          
          <div class="message-content">
            <div class="message-header">
              <span class="message-sender">
                {{ message.display_sender || message.sender }}
                <el-tag v-if="message.is_sent" size="small" type="success" class="sent-tag">
                  已发送
                </el-tag>
              </span>
              <span class="message-time">{{ formatTime(message.created_at) }}</span>
            </div>
            
            <div class="message-subject">{{ message.subject }}</div>
            
            <div class="message-meta">
              <el-tag v-if="!message.is_read && !message.is_sent" size="small" type="danger">
                未读
              </el-tag>
              <el-tag v-if="message.is_important && !message.is_sent" size="small" type="warning">
                重要
              </el-tag>
              <el-tag v-if="message.attachments && message.attachments > 0" size="small" type="info">
                附件: {{ message.attachments }}
              </el-tag>
            </div>
          </div>
          
          <!-- 展开/折叠按钮 -->
          <el-button size="small" class="expand-btn" @click.stop="toggleExpand(message.id)">
            <el-icon>
              <ArrowUp v-if="expandedMessages.includes(message.id)" />
              <ArrowDown v-else />
            </el-icon>
          </el-button>
        </div>
        
        <!-- 展开的内容 -->
        <div v-if="expandedMessages.includes(message.id)" class="message-expanded">
          <div class="message-full-content">
            {{ message.content }}
          </div>
          
          <div class="message-actions">
            <el-button 
              v-if="!message.is_sent"
              size="small" 
              :type="message.is_important ? 'warning' : 'default'" 
              @click.stop="toggleImportant(message)"
            >
              <el-icon><Star /></el-icon>
              {{ message.is_important ? '取消重要' : '标记重要' }}
            </el-button>
            <el-button 
              size="small" 
              type="primary" 
              @click.stop="replyMessage(message)"
              v-if="!message.is_sent"
            >
              <el-icon><Star /></el-icon>
              回复
            </el-button>
            <el-button 
              size="small" 
              type="danger" 
              @click.stop="deleteMessage(message)"
            >
              <el-icon><Delete /></el-icon>
              删除
            </el-button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Star, Delete, ArrowUp, ArrowDown } from '@element-plus/icons-vue'
import { userMessageService } from '@/services/user-messages'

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
}

interface Props {
  messages: UserMessage[]
  loading?: boolean
}

defineProps<Props>()
const emit = defineEmits(['refresh'])

const expandedMessages = ref<number[]>([])

const formatTime = (time: string) => {
  return new Date(time).toLocaleString()
}

const toggleExpand = (messageId: number) => {
  const index = expandedMessages.value.indexOf(messageId)
  if (index > -1) {
    expandedMessages.value.splice(index, 1)
  } else {
    expandedMessages.value.push(messageId)
  }
}

const replyMessage = (_message: UserMessage) => {
  ElMessage.info('回复功能开发中...')
}

const toggleImportant = async (message: UserMessage) => {
  try {
    const updatedMessage = await userMessageService.toggleImportant(message.id)
    message.is_important = updatedMessage.is_important
    ElMessage.success(message.is_important ? '标记为重要' : '取消重要标记')
  } catch (error: any) {
    ElMessage.error(error.response?.data?.error || '操作失败')
  }
}

const deleteMessage = async (message: UserMessage) => {
  try {
    await ElMessageBox.confirm(
      '确定要删除这条消息吗？',
      '确认删除',
      { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }
    )
    
    await userMessageService.deleteMessage(message.id)
    ElMessage.success('消息删除成功')
    emit('refresh')
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}
</script>

<style scoped>
.message-list {
  width: 100%;
}

.empty-state {
  padding: 2rem 0;
  text-align: center;
}

.messages {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.message-item {
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  background: white;
  transition: all 0.3s ease;
}

.message-item:hover {
  border-color: #409eff;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.message-item.unread {
  background: #f0f7ff;
  border-left: 3px solid #409eff;
}

.message-item.important {
  background: #fff7e6;
  border-left: 3px solid #ffc53d;
}

.message-item.sent {
  background: #f6ffed;
  border-left: 3px solid #52c41a;
}

.message-header-section {
  display: flex;
  align-items: flex-start;
  padding: 1rem;
  cursor: pointer;
}

.message-header-section .message-content {
  flex: 1;
  margin-left: 1rem;
  margin-right: 1rem;
}

.message-header-section .message-content .message-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.5rem;
}

.message-header-section .message-content .message-header .message-sender {
  font-weight: 600;
  color: #303133;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.message-header-section .message-content .message-header .message-sender .sent-tag {
  font-size: 0.75rem;
}

.message-header-section .message-content .message-header .message-time {
  font-size: 0.875rem;
  color: #909399;
}

.message-header-section .message-content .message-subject {
  font-weight: 500;
  color: #303133;
  margin-bottom: 0.5rem;
}

.message-header-section .message-content .message-meta {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
}

.message-header-section .expand-btn {
  flex-shrink: 0;
  padding: 4px 8px;
}

.message-expanded {
  border-top: 1px solid #e4e7ed;
  padding: 1rem;
  background: #f5f7fa;
}

.message-expanded .message-full-content {
  margin-bottom: 1rem;
  line-height: 1.6;
  color: #303133;
  white-space: pre-wrap;
  word-wrap: break-word;
}

.message-expanded .message-actions {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .message-header-section .message-content {
    margin-right: 0.5rem;
  }
  
  .message-header-section .expand-btn {
    padding: 2px 6px;
  }
  
  .message-expanded .message-actions {
    flex-direction: column;
  }
  
  .message-expanded .message-actions .el-button {
    width: 100%;
  }
}
</style>