# Content Context Aggregate Specification

> 导航：先阅读 `docs/ddd/overview.md`；按 `docs/ddd/context_manifests/content.manifest.md` 的最小加载清单执行。

## 1. 领域目标
为公司官网的 CMS 能力提供一致的领域模型，管理页面、关于我们区块、联系信息等内容，确保多语言展示、发布流程与媒体依赖的可靠性。

## 2. 聚合根与实体
- **Page（聚合根）**
  - 标识：`id` 或 `slug`
  - 关键属性：`title_xx`、`content_xx`、`meta_*`、`is_published`、`created_at`
  - 不变量：`slug` 全局唯一；发布状态为 `True` 时内容需完整；Meta 字段长度受限。
- **AboutSection（聚合根）**
  - 标识：`id`
  - 关键属性：`section_type`、`title_xx`、`content_xx`、`image`、`order`、`is_active`
  - 不变量：同一 `section_type` 顺序唯一；`image` 可选但若存在需指向有效媒体。
- **HomeContent（聚合根，可选）**
  - 描述首页各区块内容；结构类似 `AboutSection`。
- **ContactInfo（聚合根）**
  - 标识：`id`
  - 关键属性：`contact_type`、`label_xx`、`value_xx`、`icon`、`order`、`is_active`
  - 不变量：同类型排序唯一；值字段按类型验证（如 `email`）。

## 3. 值对象
- **LocalizedText**：封装多语言标题与内容，提供 fallback 逻辑（参考前端 `appStore.locale`）。
- **SeoMeta**：聚合页面的 `meta_description`、`meta_keywords`，便于验证与自动生成。
- **ContactDetail**：封装联系方式，包含 `type`、`label`、`value`、`icon`。

## 4. 领域服务
- **ContentPublishingService**
  - 功能：控制 Page/Section 发布、下线；校验多语言内容与媒体引用。
- **ContentOrderingService**
  - 功能：调整排序，确保同层级顺序唯一且写入审计。
- **ContactSyncService**
  - 功能：同步联系信息到缓存或第三方系统，保证 Contact 页面显示一致。
- **SeoGenerationService（规划中）**
  - 功能：自动生成/更新关键词、描述（`Page.generate_keywords_zh()` 等）。

## 5. 仓储（Repository）
- `PageRepository`
  - 接口：`get_by_slug(slug)`、`list_published()`、`save(page)`、`archive(page)`。
- `SectionRepository`
  - 接口：`list_by_type(section_type)`、`reorder(section_ids)`、`save(section)`。
- `ContactRepository`
  - 接口：`list_active()`、`save(contact)`、`reorder(contact_ids)`。

## 6. 领域事件
- `ContentPublished`
  - 触发：Page 或 Section 发布状态变更为上线。
  - 载荷：`content_type`、`content_id`、`published_at`。
  - 消费者：前端缓存刷新、搜索索引更新、通知 `Communication` 上下文展示最新联系信息。
- `ContactInfoChanged`
  - 触发：联系信息新增/更新/删除。
  - 载荷：`contact_id`、`contact_type`、`changed_fields`。
  - 消费者：`Communication` 页面、Ops 通知。
- `ContentArchived`
  - 触发：页面下线或归档。
  - 载荷：`content_id`、`archived_at`、`reason`。
  - 消费者：`Integration Agent` 更新契约；Ops 记录。

## 7. 应用服务（ViewSet）
- `PageViewSet`
  - 责任：提供页面 CRUD、按 `slug` 访问、`is_published=True` 过滤。
  - 优化：将发布/下线、Meta 生成等逻辑移入 `ContentPublishingService`；支持草稿/审批状态机。
- `AboutViewSet`
  - 责任：管理关于我们区块，按 `order` 排序；支持多语言。
- `ContactInfoViewSet`
  - 责任：暴露联系信息列表；后续需加权限与缓存同步。
- 前端消费：`frontend-app/src/views/About.vue`、`frontend-app/src/views/Contact.vue`、`frontend-app/src/services/api.ts`、`frontend-app/src/stores/app.ts`（语言）。

## 8. 不变量与业务规则
- 页面 `slug` 唯一，修改需同步路由与搜索索引。
- `is_published=True` 的页面必须至少具备主语言内容；多语言缺失时需要 fallback。
- `section_type` 同类型下至少保留 1 条激活记录，防止 About 页面缺块。
- 联系信息的 `contact_type='email'` 必须符合邮箱格式；`phone` 需符合电话校验。
- 所有上线内容必须关联审核流程与审计记录。

## 9. 交互与依赖
- **依赖 `Media`**：About/首页内容引用图片；发布前需校验媒体可用状态。
- **依赖 `Identity`**：管理接口需要权限控制（待加强）；审计需记录操作者。
- **被谁依赖**：前端 About/Contact 页面、`Communication` 留言表单（展示联系方式）、SEO 与搜索引擎。

## 10. 测试与验收清单
- 单元测试：Page slug 唯一、发布状态校验；About 区块排序；ContactInfo 验证。
- 契约测试：`GET /api/pages/:slug/`、`GET /api/about/`、`GET /api/contact-info/`。
- 集成测试：多语言 fallback；媒体资源缺失时的降级；未发布页面不可被前端访问。
- 回归测试：发布/下线流程、排序调整、联系方式变更通知。

## 11. 重构行动项
- 拆出 `content/` 子模块，定义 `services.py`、`repositories.py`、`events.py`，并集中权限控制。
- 实现内容审批工作流（草稿→审核→发布），并记录 ADR。
- 引入缓存（如 Redis）保存已发布内容，减少数据库负载。
- 在前端建立 `src/modules/content/` 目录，封装 About/Contact 组件与 Storybook 文档。
