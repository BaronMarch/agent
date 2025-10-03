# Frontend Spec: 采购清单/购物车（Cart）

基于 `frontend-app/src/stores/cart.ts`、`src/services/api.ts`、`src/services/products.ts`。

## 状态（Pinia Store: cart）
- 源：`src/stores/cart.ts`
- State：
  - `items: CartItem[]`（本地购物车项）
  - `isOpen: boolean`（侧栏/抽屉开关）
- 计算：
  - `totalItems: number`（数量总计）
- 方法：
  - `loadFromStorage()` / `saveToStorage()`（持久化到 `localStorage`）
  - `loadFromServer()`（GET `/api/cart/`）
  - `syncToServer()`（POST `/api/cart/sync_from_local/`）
  - `mergeWithServer()`（GET `/api/cart/merge_with_local/?local_items=`）
  - `addItem(product, quantity=1, notes?)`（本地增量 + 登录态自动同步 + 自动打开面板）
  - `removeItem(productId)`（本地删除 + 登录态 DELETE `/api/cart/:id/`）
  - `updateQuantity(productId, quantity)`（本地更新 + 登录态 PATCH `/api/cart/:id/`）
  - `updateNotes(productId, notes)`（本地更新 + 登录态 PATCH `/api/cart/:id/`）
  - `clearCart()`（未登录清空本地；登录态依次 DELETE 服务器项，成功后清空本地，失败回滚）
  - `initializeCart()`（页面加载智能同步：优先本地→合并/拉取）
  - 文本生成：`generateEmailContent()`、`generateMessageContent()`（根据 `locale` 与登录用户信息拼装）

## 服务与接口（Services & APIs）
- 购物车 API 由后端 `CartViewSet` 提供（详见 `spec-backend-cart.md`）
- 鉴权：登录态下 `apiClient.withCredentials=true` 携带 Session Cookie；CSRF 由 `api.ts` 注入 `X-CSRFToken`

## UI/UX 建议
- 入口：产品卡片与详情页提供“加入采购清单”按钮；加入后自动打开侧栏
- 侧栏：列表 + 数量/备注编辑 + 清空/导出（文本/复制）
- 在 `Contact.vue` 中支持“一键导入购物车到留言文本”与跨页导入（`localStorage` 暂存）

## 空态与错误（Empty & Error）
- 未登录：仅本地购物车，合并/同步接口跳过
- 同步失败：保持本地状态并记录日志，不中断用户流程
- 清空失败：服务器出错时回滚本地并提示

## 验收标准（Acceptance Criteria）
- 登录状态变化触发合并/清空策略（`authStore.$subscribe`）
- 加入、删除、更新数量/备注在本地与服务器（登录）均一致
- 文本生成内容包含用户信息（登录态）与商品表格

## 测试（Tests）
- 登录/未登录下的 add/remove/update/clear 分支
- 合并策略：本地独有项被加入；已有项不重复
- 导入到留言与跨页导入
