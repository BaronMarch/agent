# Communication Context Aggregate Specification

> 导航：先阅读 `docs/ddd/overview.md`；按最小加载清单执行 `docs/ddd/context_manifests/communication.manifest.md`。

## 1. 领域目标
确保客户留言与站内消息流转可靠、安全、可审计，为用户沟通、售前支持与内部运营提供统一的数据来源和工作流。

## 2. 聚合根与实体
- **Message（聚合根）**
  - 标识：`id`
  - 关键属性：`name`、`email`、`phone`、`company`、`subject`、`content`、`status`、`is_read`、`is_important`、`ip_address`、`user`、`created_at`
  - 不变量：`name` 长度在 2–100 内；`email` 格式合法；`status ∈ {pending, approved, rejected}`；若 `user` 关联则需匹配 `Identity` 中的用户。
- **UserMessage（派生视图）**
  - 基于 `Message` 聚合根的投影，按用户维度呈现消息列表、未读数等信息。
- **MessageExportTask（可选实体）**
  - 描述一次导出/通知操作，记录过滤条件、执行人、结果，用于审计与重放。

## 3. 值对象
- **SubmissionMeta**：封装 `ip_address`、`user_agent`、`accept_language` 等提交上下文，用于限速与多语言错误反馈。
- **MessageFilter**：封装列表/导出时的筛选项 `{ status, start_date, end_date, is_read, is_important }`。

## 4. 领域服务
- **MessageSubmissionService**
  - 功能：处理新留言创建、限速校验、用户关联、通知触发。
  - 输入：`Message` 表单数据 + `SubmissionMeta`。
- **MessageManagementService**
  - 功能：审批、标记重要/已读、批量导出；维护操作日志。
- **UserInboxService**
  - 功能：为登录用户提供收件箱、未读数、重要标记的投影；支撑 `UserMessageViewSet`。

## 5. 仓储（Repository）
- `MessageRepository`
  - 接口：`create(message_data)`、`list(filter)`、`get(id)`、`update_status(id, status)`、`toggle_flags(id, flags)`。
- `UserInboxRepository`
  - 接口：`list_by_user(user, filter)`、`count_unread(user)`、`fetch_sent_by_user(user)`。
- `MessageExportRepository`（可选）
  - 接口：`record(task_info)`、`list_recent(limit)`。

## 6. 领域事件
- `MessageSubmitted`
  - 触发：`MessageSubmissionService` 成功保存留言。
  - 载荷：`message_id`、`user_id?`、`ip_address`、`submitted_at`。
  - 消费者：`Ops Agent` 做通知；`Cart Context` 导入购物车内容。
- `UserMessageDelivered`
  - 触发：站内信投递完成或用户读取。
  - 载荷：`message_id`、`user_id`、`delivered_at`、`channel`。
  - 消费者：`Analytics` 统计消息触达率；`Integration Agent` 用于契约测试。
- `MessageExported`
  - 触发：导出任务完成。
  - 载荷：`task_id`、`filter`、`export_path`、`row_count`。
  - 消费者：`Ops Agent` 存档；通知管理员。

## 7. 应用服务（ViewSet）
- `MessageViewSet`
  - 职责：处理公共留言 CRUD、限速校验、批量导出。
  - 优化方向：把限速、通知逻辑迁移到 `MessageSubmissionService`；导出逻辑抽离为服务/命令对象。
- `UserMessageViewSet`
  - 职责：面向登录用户提供消息列表、未读数；仅读权限。
  - 优化方向：为标记已读/重要、删除等操作增加 PATCH/DELETE 接口，并透出领域事件。
- 前端对应：`frontend-app/src/services/messages.ts`、`frontend-app/src/services/user-messages.ts`、`frontend-app/src/views/user/UserMessages.vue`。

## 8. 不变量与业务规则
- 留言提交必须遵守频率限制（同 IP 5 分钟内 ≤ 3 次），并输出本地化错误文案。
- 登录用户提交留言时自动关联 `user`；匿名用户保持空值。
- 导出功能必须过滤敏感信息（如 `ip_address`）并记录操作人。
- 用户收件箱仅能查看自身留言；管理员操作需鉴权和审计（待强化）。
- `status` 更新需记录操作者与时间，支持追责。

## 9. 交互与依赖
- **依赖 `Cart`**：留言可导入购物车项（生成询价内容）。
- **依赖 `Content`**：展示公司联系方式、业务信息。
- **依赖 `Identity`**：登录态关联、权限控制、限速策略按用户角色调整。
- **被谁依赖**：前端联系表单、用户中心消息页、运维导出流程。

## 10. 测试与验收清单
- 单元测试：留言创建限速、字段校验；状态切换与标记重要；导出包含正确列。
- 契约测试：`POST /api/messages/`、`GET /api/messages/export_messages/`、`GET /api/user-messages/`、`GET /api/user-messages/unread_count/`。
- 集成测试：购物车导入到留言；多语言错误信息；匿名 vs 登录用户提交流程。
- 回归测试：限速开关、日志记录与通知边界。

## 11. 重构行动项
- 拆分 `communication/` 子模块，创建 `services.py`、`repositories.py`、`events.py`，减少 `ViewSet` 复杂度。
- 引入审计日志记录状态变更与导出操作，并在 `docs/adr/` 记录策略。
- 增加领域事件发布机制（同步或异步），为日后集成消息队列做准备。
- 丰富前端 `src/modules/communication/`，分离 Inbox、Sent、Export UI，并补充 Storybook/文档。
