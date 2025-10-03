# Cart Context Aggregate Specification

> 导航：先阅读 `docs/ddd/overview.md`；按 `docs/ddd/context_manifests/cart.manifest.md` 的最小加载清单执行。

## 1. 领域目标
为采购清单提供统一的领域模型，确保用户购物车在本地与服务器之间一致同步，并支持从购物车导出到客户沟通场景，保持产品信息与权限控制的正确性。

## 2. 聚合根与实体
- **Cart（聚合根）**
  - 标识：`id`
  - 关键属性：`user`、`product`、`quantity`、`notes`、`created_at`
  - 不变量：同一 `user + product` 只允许一条记录；`quantity ≥ 1`；`product` 必须为激活状态。
- **CartSnapshot（待实现的值对象）**
  - 描述一次同步/合并前后的购物车状态，封装 `items[]`、`timestamp`，便于事件记录与审计。

## 3. 值对象
- **CartItemPayload**：前端同步/合并时的单条记录 `{ product: { id }, quantity, notes? }`。
- **MergePolicy**：定义本地与服务器冲突的处理策略（默认服务器优先，仅补充本地缺失项）。

## 4. 领域服务
- **CartSyncService**
  - 功能：从本地提交的购物车批量重建服务器状态。
  - 规则：清空后重建；忽略不存在的产品；返回新建的购物车项清单。
- **CartMergeService**
  - 功能：按策略合并服务器和本地购物车，避免重复项。
  - 规则：服务器优先；本地独有项补充到服务器；保留服务器数量与备注。
- **CartExportService（规划中）**
  - 功能：将购物车内容转换为留言文本或附件，供 `Communication` 上下文使用。

## 5. 仓储（Repository）
- `CartRepository`
  - 接口：`list_by_user(user)`、`get_by_user_product(user, product)`、`bulk_replace(user, items)`、`add_item(user, product, quantity, notes)`、`remove_item(cart_id)`。
- `CartSnapshotRepository`（可选）
  - 接口：`save_snapshot(user, items, source)`、`list_recent_snapshots(user, limit)`。

## 6. 领域事件
- `CartSynchronized`
  - 触发：`sync_from_local` 完成；载荷含 `user_id`、`item_count`、`source`。
  - 消费者：`Communication` 生成默认询价内容；`Ops` 用于留痕审计。
- `CartItemRemoved`
  - 触发：删除或合并过程中移除项；载荷含 `user_id`、`product_id`、`reason`。
  - 消费者：`Catalog` 可监听更新推荐；`Analytics` 统计购物车放弃率。
- `CartMerged`
  - 触发：本地与服务器合并完成；载荷含 `user_id`、`local_count`、`server_count`、`merged_count`。
  - 消费者：`Integration Agent` 进行契约校验。

## 7. 应用服务（DRF ViewSet 角色）
- `CartViewSet`
  - 职责：暴露 CRUD、`sync_from_local`、`merge_with_local` 等应用服务接口。
  - 待优化：将当前直接操作 ORM 的逻辑包裹在 `CartSyncService`、`CartMergeService` 中；引入仓储与事务包装。
- 前端协调：`frontend-app/src/stores/cart.ts` 封装本地存储与服务器 API 调用；`frontend-app/src/views/Contact.vue` 负责导出购物车到留言。

## 8. 不变量与业务规则
- `Cart` 条目必须属于当前登录用户；匿名用户仅存于前端本地。
- 同步时需在事务内完成 `delete → bulk create`，防止部分成功。
- 合并时不得覆盖服务器已有记录；如需更新数量，应显式调用 `PATCH`。
- 导出到留言或邮件时需携带产品名称、数量、备注，确保业务上下文一致。

## 9. 交互与依赖
- **依赖 `Catalog`**：读取产品信息（名称、价格、slug）；合并/同步必须校验产品是否存在及可购买。
- **依赖 `Communication`**：购物车可转换为留言内容；后续计划通过事件触发自动草稿。
- **依赖 `Identity`**：所有服务器端操作要求 Session 登录；前端根据登录态决定同步行为。
- **被谁依赖**：前端产品页、Contact 页面、消息导出流程。

## 10. 测试与验收清单
- 单元测试：`CartSyncService` 覆盖清空重建、忽略非法产品、事务回滚。
- 契约测试：`POST /api/cart/sync_from_local/`、`GET /api/cart/merge_with_local/` 的请求/响应契约；与前端 store 的集成；新增 `backend/cms/tests/test_cart_communication.py::CartCommunicationContractTests` 验证购物车同步后生成留言的契约（当前因本地环境缺少 Django 运行时未能执行，通过前述测试运行后需在此记录结果状态）。
- 集成测试：登录/未登录状态下的合并策略；多用户隔离；空态与错误分支。
- 回归测试：与 `Communication` 导入流程、`Contact.vue` 表单的联动。

## 11. 重构行动项
- 在 `backend/` 下拆出 `cart/` 模块，封装模型、序列化器、领域服务与仓储，实现分层清晰。
- 为领域事件定义轻量实现（可先写入日志或数据库表），为未来异步化做准备。
- 在 `docs/adr/` 中记录同步/合并策略、导出约定及事件设计。
- 为前端创建 `src/modules/cart/` 目录收拢组件与逻辑，配合 Storybook 或文档案例。
