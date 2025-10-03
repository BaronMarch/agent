# Catalog Context Aggregate Specification

## 1. 领域目标
围绕产品目录业务，确保产品数据、分类树、导入任务的一致性与可追溯性，为前端展示与其它上下文（如购物车、内容）提供可信赖的主数据。

## 2. 聚合根与实体
- **Product（聚合根）**
  - 标识：`id`
  - 关键属性：`sku`、`name_zh/en/...`、`slug`、`description`、`price`、`status`
  - 不变量：`sku` 全局唯一；`status` 只能为草稿/发布；已发布的产品必须具备至少一张主图。
- **ProductCategory（聚合根）**
  - 标识：`id`
  - 关键属性：`name_xx`、`parent`、`order`
  - 不变量：分类树无环；兄弟节点 `order` 唯一；根节点数量受业务策略控制。
- **ProductMedia（实体）**
  - 归属：隶属 `Product` 聚合，用于记录产品图片与资源。
  - 不变量：同一产品的媒体 `order` 不重复；主图唯一。
- **ImportTask（聚合根）**
  - 标识：`id`
  - 关键属性：`file`、`status`、`error_log`、`created_at`
  - 不变量：导入状态由系统流程驱动（Pending → Processing → Succeeded/Failed）。

## 3. 值对象
- **LocalizedText**：包装多语言文本，提供 fallback 逻辑。
- **Money**（如后续引入）：金额与币种组合，确保价格计算一致。
- **ProductSpec**：产品属性/规格条目，包含键、值、语言。

## 4. 领域服务
- **ProductPublicationService**
  - 功能：校验产品是否满足发布条件（媒体、规格、价格等），触发 `ProductPublished` 事件。
- **CategoryTreeService**
  - 功能：校验分类树结构合法性、批量调整排序。
- **BulkImportService**
  - 功能：读取导入文件、逐条校验产品，调用仓储保存；在失败时生成 `ImportFailed` 报告。

## 5. 仓储（Repository）
- `ProductRepository`
  - 接口：`get_by_id`、`find_by_sku`、`save`、`list_published`、`list_by_category`
- `ProductCategoryRepository`
  - 接口：`get_tree`、`save`、`reorder`
- `ImportTaskRepository`
  - 接口：`create`、`update_status`、`list_recent`

## 6. 领域事件
- `ProductPublished`
  - 载荷：`product_id`、`published_at`、`changed_fields`
  - 消费者：`Media` 上下文用于刷新关联资源；`Content` 上下文更新推荐列表。
- `CategoryTreeUpdated`
  - 载荷：`operator`、`affected_categories`
  - 消费者：`Frontend` 用于刷新树形导航；`Cart` 做产品类别匹配。
- `ImportTaskCompleted`
  - 载荷：`task_id`、`success`、`errors`
  - 消费者：`Ops Agent` 通知、`Communication` 记录管理员消息。

## 7. 应用服务（DRF ViewSet 角色）
- `ProductViewSet`
  - 职责：处理产品的 CRUD、批量导入、状态切换。
  - 需要调用：`ProductRepository`、`ProductPublicationService`、`BulkImportService`。
- `ProductCategoryViewSet`
  - 职责：管理分类树、排序、批量更新。
  - 需要调用：`ProductCategoryRepository`、`CategoryTreeService`。

## 8. 不变量与业务规则
- 产品发布前必须完成：分类绑定、价格、主图、多语言名称。
- 分类删除需保证无子分类、无产品引用。
- 批量导入失败时不得产生部分成功的数据污染，应通过领域事件或事务回滚处理。
- 产品更新若涉及价格变动，需记录审计日志交由 `Ops Agent` 审核。

## 9. 交互与依赖
- 使用 `Media` 上下文获取/验证图片信息。
- 与 `Identity` 协作控制后台管理权限。
- 被 `Cart`、`Communication`、`Content` 等上下文消费用于前端展示和业务逻辑。

## 10. 测试与验收清单
- 创建、更新、删除产品的单元测试覆盖。
- 发布产品触发 `ProductPublished` 事件并被消费者捕获的契约测试。
- 分类树调整后保持无环、排序正确的集成测试。
- 导入任务覆盖成功、部分失败、全部失败三类场景，并验证事务一致性。

## 11. 重构行动项
- 从 `backend/cms/` 中拆分出 `catalog/` 子模块（模型、序列化器、视图、服务）。
- 引入仓储接口与领域服务，减少 `ViewSet` 直接操作 ORM。
- 在 `docs/adr/` 记录目录重组、事件引入等关键决策。
- 为前端创建 `src/modules/catalog/` 目录，封装与产品相关的组件、store、service。
