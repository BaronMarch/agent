<template>
  <div class="simple-messages">
    <h1>我的消息</h1>
    <p>这是一个简化的消息页面，用于测试路由功能。</p>
    <el-button @click="testClick">测试按钮</el-button>
    <div v-if="clicked">
      <p>按钮点击成功！页面工作正常。</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const clicked = ref(false)

const testClick = () => {
  clicked.value = true
}
</script>

<style scoped>
.simple-messages {
  padding: 2rem;
  max-width: 800px;
  margin: 0 auto;
  text-align: center;
}

h1 {
  color: #409eff;
  margin-bottom: 1rem;
}
</style>