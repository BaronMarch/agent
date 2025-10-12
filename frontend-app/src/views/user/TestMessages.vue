<template>
  <div class="test-messages">
    <h1>测试消息页面</h1>
    <p>如果你能看到这个页面，说明路由配置是正确的。</p>
    <el-button @click="testRouter">测试路由</el-button>
    <div v-if="testResult">
      <h3>测试结果：</h3>
      <pre>{{ testResult }}</pre>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const testResult = ref('')

const testRouter = () => {
  const result = {
    currentPath: route.path,
    currentName: route.name,
    params: route.params,
    query: route.query,
    fullPath: route.fullPath
  }
  testResult.value = JSON.stringify(result, null, 2)
}
</script>

<style scoped>
.test-messages {
  padding: 2rem;
  max-width: 800px;
  margin: 0 auto;
}

pre {
  background: #f5f5f5;
  padding: 1rem;
  border-radius: 4px;
  overflow-x: auto;
}
</style>