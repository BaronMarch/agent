# Frontend Spec: 联系页与留言（Contact.vue）

基于 `frontend-app/src/views/Contact.vue`、`src/services/messages.ts`、`src/services/api.ts`、`stores/{auth,cart,app}.ts`。

## 路由（Route）
- path: `/contact`
- name: `Contact`

## 页面结构与组件（Components）
- 页头：`contact.title`、`contact.description`
- 联系信息卡片（contact-info-row）
  - 加载骨架 → `loadingContactInfo`
  - 列表渲染 → `contactInfo[]`，图标按 `contact_type`
- 留言表单卡片（contact-form-card）
  - 表单项：`name,email,phone,company,message`
  - “导入采购清单/Import cart items”与“导入文件/Import file”动作
  - 提交按钮（loading → `submitting`）

## 状态（State）
- 表单：`form = { name,email,phone,company,message }`
- 校验：`rules`（Element Plus 表单规则）
- 加载：`loadingContactInfo`
- 提交：`submitting`
- 其它：`showFileImport`

## 服务与接口（Services & APIs）
- 联系信息：`apiClient.get('/api/contact-info/')`
  - 返回 `ContactInfo[]`，字段见后端 `ContactInfo` 模型
- 提交留言：`messageService.createMessage(message)` → POST `/api/messages/`
  - 后端会自动注入 `ip_address`，且登录态下在 `perform_create()` 里自动关联 `user`
- 依赖 `apiClient` 全局行为
  - `withCredentials: true`（Session 认证）
  - 401 时清理本地并跳转首页（非登录页）

## 交互与行为（Interactions）
- 自动填充登录用户信息：读取 `authStore.user`，填充 `name/email/phone/company`
- 导入采购清单：
  - 来源一：`cartStore.generateMessageContent()` 直接注入 `form.message`
  - 来源二：从 `localStorage` 读取 `cartMessageContent` 和 `cartTotalItems`（跨页传输），并在导入后清理
- 导入文件：当前仅打开占位（`showFileImport=true`），后续接入批量解析/上传
- 提交：
  - 表单验证通过后构建 `messageData`
  - 已登录则强制 `email` 使用登录用户邮箱，`name` 优先 `first_name`/`name`
  - `messageService.createMessage()` 成功后提示、重置表单并尝试 `cartStore.clearCart()`
  - 异常处理包含：后端字段级错误、网络慢/错误的提示与去重策略

## 校验（Validation Rules）
- `name`：必填，≥2，≤100
- `email`：必填，格式 email
- `phone`：可选，允许 `^[\d\s\-\(\)\+]+$`
- `company`：可选，≤200
- `message`：必填，10..2000

## i18n 约定（i18n Keys）
- `contact.title`、`contact.description`、`contact.name`、`contact.email`、`contact.phone`、`contact.company`、`contact.message`、`contact.messagePlaceholder`、`contact.submit`
- `cart.importCartItems`、`cart.importFile`
- `common.retry`

## 空态与错误（Empty & Error）
- 联系信息失败：静默日志，页面继续显示表单
- 提交失败：
  - 字段级后端错误逐条 `ElMessage.error`
  - `ECONNABORTED` 与 `Network Error` 使用“可能已提交成功”的谨慎提示，避免重复提交

## 验收标准（Acceptance Criteria）
- 登录与未登录均可提交；登录时自动回填并后端关联到用户
- 导入采购清单成功写入消息文本并有提示
- 联系信息按语言本地化（`value_zh/en/de/ru`）
- 表单校验、错误提示清晰；成功后重置并尝试清空购物车

## 测试（Tests）
- 表单校验边界（最短/最长/格式）
- 登录态与未登录态提交差异
- 导入购物车文本与 localStorage 覆盖优先级
- 联系信息多语言切换与渲染
