# Media Context Aggregate Specification

> 导航：先阅读 `docs/ddd/overview.md`；按 `docs/ddd/context_manifests/media.manifest.md` 的最小加载清单执行。

## 1. 领域目标
提供稳健的媒体资产管理，涵盖文件上传、元数据、权限与统计，支撑 Catalog、Content 等上下文的图片/视频引用，并保障生产环境的安全与可扩展性。

## 2. 聚合根与实体
- **MediaAsset（聚合根）**
  - 标识：`id`
  - 关键属性：`name`、`file`、`file_type`、`uploaded_by`、`product`、`is_public`、`created_at`
  - 不变量：`name` 全局唯一；`file_type` 必须在白名单内；`uploaded_by` 可为空（历史数据）但优先记录；与 `product` 的关联需校验产品存在。
- **MediaUsage（可选实体）**
  - 描述媒体在 Page/Product 中的使用情况，记录 `context_type`、`context_id`、`usage_type`、`created_at`。
- **MediaUploadPolicy（值对象）**
  - 封装上传限制（大小、类型、来源 IP、用户角色），用于统一校验。

## 3. 值对象
- **FileMetadata**：描述文件大小、MIME 类型、扩展名，用于校验与展示。
- **ThumbnailInfo**：封装缩略图 URL/尺寸，便于前端处理。

## 4. 领域服务
- **MediaUploadService**
  - 功能：校验文件尺寸与类型、生成存储路径、记录上传者。
  - 逻辑：调用 `MediaAsset` 聚合保存前验证；触发病毒扫描（规划）与缩略图生成。
- **MediaDuplicateCheckService**
  - 功能：检查文件名重复、hash 重复，避免覆盖。
- **MediaStatisticsService**
  - 功能：按类型、上传者、时间段统计，用于仪表盘与清理策略。
- **MediaRetentionService（规划中）**
  - 功能：定期清理或归档未使用的媒体资源，通知相关上下文。

## 5. 仓储（Repository）
- `MediaRepository`
  - 接口：`create(asset)`、`list(filter)`、`find_by_name(name)`、`list_by_product(product)`、`delete(id)`。
- `MediaUsageRepository`
  - 接口：`record_usage(asset, context)`、`list_usage(asset)`、`find_unused()`。

## 6. 领域事件
- `MediaUploaded`
  - 触发：媒体成功上传。
  - 载荷：`media_id`、`uploaded_by`、`file_type`、`size`。
  - 消费者：`Catalog` 更新产品图库；`Content` 刷新页面；`Ops` 审计。
- `MediaDeleted`
  - 触发：媒体被删除或归档。
  - 载荷：`media_id`、`deleted_by`、`reason`。
  - 消费者：引用者需降级显示；`Ops` 更新存储统计。
- `MediaUsageRecorded`
  - 触发：媒体被新的上下文引用。
  - 载荷：`media_id`、`context_type`、`context_id`。
  - 消费者：`Integration Agent` 更新契约；避免删除正在使用的资产。

## 7. 应用服务（ViewSet）
- `MediaViewSet`
  - 责任：提供媒体的 CRUD、过滤查询、文件类型统计、重名校验。
  - 优化：将上传校验与重复检查移至 `MediaUploadService`；对 public/private 权限做细分；增加签名 URL 支持。
- 前端消费：`frontend-app/src/services/media.ts`，用于上传、过滤、删除、统计。

## 8. 不变量与业务规则
- `name` 唯一性强制：更新时也需校验，不允许重名覆盖。
- `file_type` 受白名单限制；若为私有资产，需校验上传者角色。
- 删除媒体前需确认不存在引用（或触发降级事件）。
- 上传者字段在匿名上传时需要安全策略（禁止匿名或记录 IP）。
- 生产环境建议使用对象存储（S3/OSS），并启用防病毒扫描、CDN、备份策略。

## 9. 交互与依赖
- **依赖 `Catalog`**：产品图库、主图依赖媒体；上传时需校验产品存在。
- **依赖 `Content`**：About/页面引用图片；需记录使用关系。
- **依赖 `Identity`**：权限控制（上传仅限登录用户）与审计。
- **被谁依赖**：前端展示、后台 CMS、Cart/Communication 可能引用媒体信息。

## 10. 测试与验收清单
- 单元测试：上传校验、重复检查、文件类型/大小限制、缩略图生成。
- 契约测试：`POST /api/media/`、`GET /api/media/?filters`、`GET /api/media/check_duplicate/`。
- 集成测试：产品/页面引用媒体后的删除流程；私有媒体访问控制。
- 回归测试：统计 API、上传失败回滚、对象存储配置变更。

## 11. 重构行动项
- 拆分 `media/` 子模块，引入 `services.py`、`repositories.py`、`events.py`，并添加对象存储适配层。
- 引入病毒扫描、缩略图生成、异步处理的钩子，写入 ADR。
- 在前端划分 `src/modules/media/`，提供上传表单、媒体库、统计面板的组件与 Storybook。
- 构建清理任务（Cron/管理命令）与 MediaUsage 统计，实现资产生命周期管理。
