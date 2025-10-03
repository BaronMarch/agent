# Backend Spec: 关于我们（About）

涵盖 `AboutViewSet` 与 `AboutSerializer` 的契约。

## 数据模型（Model）
- `About`：
  - `section_type: 'company_intro'|'development_history'|'core_values'`
  - `title_zh/en/de/ru`
  - `content_zh/en/de/ru`
  - `image`
  - `order`
  - `is_active`
  - `created_at, updated_at`

## 端点（Endpoints）
- 列表：`GET /api/about/` → `is_active=true`，按 `order, created_at`
- 详情：`GET /api/about/:id/`
- 创建/更新/删除：按权限策略（当前 `AllowAny`，建议仅管理员）

## 验收标准（Acceptance Criteria）
- 列表返回按 `order` 排序的有效区块
- 多语言字段完整，前端可按 `locale` 选择标题与内容

## 测试（Tests）
- 排序与过滤
- 多语言字段与图片上传字段存在性
