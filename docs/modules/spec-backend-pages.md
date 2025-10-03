# Backend Spec: CMS Pages（页面）

涵盖 `PageViewSet`/`PageSerializer` 的契约与用例。

## 数据模型（Model）
- `Page`：`id,title_zh,title_en,slug,content_zh,content_en,meta_description_zh,meta_description_en,meta_keywords_zh,meta_keywords_en,is_published,created_at,updated_at`

## 端点（Endpoints）
- 列表：`GET /api/pages/` → 仅 `is_published=true`
- 详情：`GET /api/pages/:slug/`（`lookup_field='slug'`）
- 创建/更新/删除：按管理权限策略执行（当前 `AllowAny`，建议后续收紧）

## 语言策略（Language）
- 建议前端依据 `locale` 选择 `title_zh/en` 与 `content_zh/en`
- SEO 元信息：`meta_*` 字段由 CMS 维护

## 验收标准（Acceptance Criteria）
- 列表与详情可按 slug 访问
- `is_published=false` 的页面不出现在默认列表
- 关键页面（如“关于我们”“隐私政策”）可通过 slug 稳定访问

## 测试（Tests）
- slug 唯一性与 404
- 发布状态过滤
- 多语言字段完整性
