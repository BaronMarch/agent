# Backend Spec: 媒体库（Media Library）

涵盖 `MediaViewSet` 的过滤、创建、校验与统计。

## 数据模型（Model）
- `Media`：`id,name,file,file_type(upload: image|video|document),uploaded_by,product?,is_public,created_at`

## 序列化（Serializer）
- `MediaSerializer`
  - 只读：`created_at, uploaded_by`
  - 派生：`file_url, thumbnail_url, uploaded_by_username, product_name`
  - 校验：
    - `name` 必填且唯一（更新时排除自身）
    - `file` 必填、≤10MB、类型白名单（jpeg/png/gif/webp/mp4/avi/mov/pdf/doc/docx）

## 端点（Endpoints）
- 列表：`GET /api/media/?file_type=&product=&uploaded_by=&search=` → 仅 `is_public=true`
- 详情：`GET /api/media/:id/`
- 创建：`POST /api/media/`（需登录，自动注入 `uploaded_by`）
- 更新：`PATCH /api/media/:id/`
- 删除：`DELETE /api/media/:id/`
- 文件类型统计：`GET /api/media/file_types/` → `[{file_type, count}]`
- 重名检查：`GET /api/media/check_duplicate/?filename=` → `{exists, filename}`

## 请求示例（Create）
- Content-Type: `multipart/form-data`
```
file=<binary>
name=产品展示图1
file_type=image
is_public=true
product=10
```

## 验收标准（Acceptance Criteria）
- 未登录创建返回 401；登录创建成功后 `uploaded_by` 自动为当前用户
- 列表默认只返回 `is_public=true` 的媒体
- `check_duplicate` 正确返回重名状态
- `file_types` 聚合结果正确

## 测试用例（Test Cases）
- `name` 唯一性、`file` 大小与类型校验
- 过滤：`file_type/product/uploaded_by/search`
- 权限：创建需登录；读取公开资源无需登录
