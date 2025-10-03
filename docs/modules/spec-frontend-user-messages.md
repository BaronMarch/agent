# Frontend Spec: 用户消息中心（UserMessages.vue）

基于 `frontend-app/src/views/user/UserMessages.vue`、`src/services/user-messages.ts`、`src/services/messages.ts`、`src/views/user/UserCenter.vue`。

## 路由（Route）
- 父级：`/user` → `UserCenter.vue`（侧边导航）
- 子路由：`/user/messages` → `UserMessages.vue`
- 其他相关：`/user/profile`、`/user/security`

## 页面结构与组件（Components）
- 页头：标题、描述（`user.messages.title/description`）
- 卡片（messages-card）：Tabs + 列表 + 分页
  - Tabs：`all`（全部）、`unread`（未读）、`important`（重要）、`sent`（我发送的）
  - 列表组件：`MessageList`（收件箱）、`MessageHistoryList`（已发送）
  - 刷新按钮：`refreshMessages()` / `refreshSentMessages()`
  - 分页：`el-pagination`（`currentPage/pageSize/total`）

## 状态（State）
- `activeTab: 'all'|'unread'|'important'|'sent'`（默认根据 `route.query.tab`）
- 收件箱：`messages: UserMessage[]`、`loading: boolean`、`total: number`、`currentPage/pageSize`
- 已发送：`sentMessages: any[]`、`sentLoading: boolean`、`sentTotal: number`、`sentCurrentPage`

## 服务与接口（Services & APIs）
- 收件箱列表：`userMessageService.getMessages({ page, page_size, tab })` → GET `/api/user-messages/`（分页与标签过滤）
- 单条详情：`userMessageService.getMessage(id)` → GET `/api/user-messages/:id/`
- 标记已读：`userMessageService.markAsRead(id)` → PATCH `/api/user-messages/:id/`
- 切换重要：`userMessageService.toggleImportant(id)` → PATCH `/api/user-messages/:id/toggle-important/`
- 删除消息：`userMessageService.deleteMessage(id)` → DELETE `/api/user-messages/:id/`
- 未读数量：`userMessageService.getUnreadCount()` → GET `/api/user-messages/unread-count/`
- 我发送的：`messageService.getUserMessages()` → GET `/api/user-messages/` 或 `/api/messages/`（根据后端约束，当前实现读取 `/api/user-messages/` 外也会调用 `/api/messages/` 获取本人发送的）

说明：当前 `userMessageService` 带有“模拟数据”后备逻辑，真实接口缺失时可先用。

## 交互（Interactions）
- 切换 Tab：更新 `activeTab`，触发收件箱加载；当进入 `all`，确保已发送已加载
- 分页：`handleSizeChange`、`handleCurrentChange`
- 列表项交互（在列表组件内定义）：查看详情、标记已读/未读、标注/取消重要、删除

## i18n 约定（i18n Keys）
- `user.messages.title/description/inbox`
- `user.messages.tabs.all/unread/important/sent`
- `common.refresh`

## 空态与错误（Empty & Error）
- 接口失败时 `ElMessage.error('获取消息失败')`，退回“模拟数据”
- 无数据时列表显示空态（由子组件处理）

## 验收标准（Acceptance Criteria）
- Tabs 切换即时生效，分页可用
- `all` 标签聚合了“接收的 + 我发送的”，并按类型与时间排序（已发送在前、时间倒序）
- `unread/important` 标签筛选准确
- 刷新按钮生效；未读数可通过服务层获取

## 测试（Tests）
- 标签切换与聚合排序
- 分页边界（第一页、最后一页、改变 page_size）
- 错误回退到模拟数据

## 时序（Sequence）
```mermaid
sequenceDiagram
  participant UI
  participant FE as userMessageService
  participant BE as DRF
  UI->>FE: getMessages({tab,page})
  FE->>BE: GET /api/user-messages/?tab=&page=
  BE-->>FE: 200 {results,count}
  alt tab==all
    UI->>FE: getUserMessages()
    FE->>BE: GET /api/messages/ (or /api/user-messages/)
    BE-->>FE: 200 sent[]
    FE-->>UI: merge & render
  end
```
