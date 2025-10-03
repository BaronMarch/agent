# Backend Spec: 产品目录（Products & Categories）

涵盖 `ProductCategoryViewSet`、`ProductViewSet` 的接口契约与用例。

## 数据模型（Models）
- `ProductCategory`：`id,name_zh,name_en,slug,description_zh,description_en,order,is_active,parent`
- `Product`：`id,category,name_zh,name_en,slug,description_zh/en/de/ru,specifications_zh/en/de/ru,main_image,price,is_featured,is_active,order,created_at,updated_at`

## 序列化（Serializers）
- `ProductCategorySerializer`
  - 字段：见上；含 `children`（递归子分类）。
- `ProductSerializer`
  - 附加：`category_name`（根据 `Accept-Language` 自动选择）、`gallery_images[]`、`main_image_data`。

## 路由与端点（Endpoints）
- 分类（Categories）：`/api/v1/categories/`
  - `GET /?parent=<id|all>`：查询顶级或指定父级的子分类；默认顶级
  - `GET /tree/`：获取完整分类树（只顶级+递归 children）
  - `GET /:slug/`、`POST /`、`PATCH /:slug/`、`DELETE /:slug/`
- 产品（Products）：`/api/v1/products/`
  - `GET /`：列表（支持后续扩展过滤，如 `category=<id>`、`q=`）
  - `GET /:slug/`、`POST /`、`PATCH /:slug/`、`DELETE /:slug/`
  - `POST /bulk_import/`：批量导入 Excel/CSV（字段要求见下）
  - `GET /download_template/`：下载导入模板（xlsx，多工作表）

## 请求与响应示例（Samples）
- GET 分类树：
```http
GET /api/v1/categories/tree/ HTTP/1.1
Accept-Language: zh
```
```json
[
  {
    "id": 1,
    "name_zh": "阀门",
    "slug": "valves",
    "children": [ { "id": 2, "name_zh": "球阀", ... } ]
  }
]
```

- GET 产品明细：
```http
GET /api/v1/products/industrial-valve/ HTTP/1.1
Accept-Language: en
```
```json
{
  "id": 10,
  "category": 1,
  "category_name": "Valves",
  "name_zh": "工业阀门",
  "name_en": "Industrial Valve",
  "slug": "industrial-valve",
  "description_zh": "...",
  "specifications_en": "Material: Stainless steel...",
  "main_image_data": { "id": 88, "file": "/media/valves/xxx.jpg" },
  "gallery_images": [ { "id": 99, "file": "/media/..." } ],
  "price": 1999.99,
  "is_featured": true,
  "is_active": true,
  "order": 1
}
```

- 导入模板下载：
```http
GET /api/v1/products/download_template/ HTTP/1.1
```
返回 `xlsx` 附件，包含字段说明。

- 批量导入：
```http
POST /api/v1/products/bulk_import/ HTTP/1.1
Content-Type: multipart/form-data
file=<xlsx|csv>
```
响应：
```json
{ "success": "成功导入 20 个产品" }
```
或：
```json
{ "warning": "成功导入 18 个产品，但有 2 个错误", "details": ["第5行错误: ..."] }
```

## 校验与边界（Validation & Edge Cases）
- 分类：`name_zh` 必填；`slug` 唯一。
- 产品：`name_zh`,`category` 必填；`slug` 唯一；可带多语言描述与技术参数。
- 导入：必须包含列 `name_zh`,`category`；对空值处理见 `views.ProductViewSet.bulk_import()`。

## 错误与状态码（Errors）
- 400：缺少文件或不支持的格式
- 207 Multi-Status：部分成功（含 `details`）
- 201：成功创建/导入

## 前端集成（Frontend Integration）
- 列表筛选：按分类树懒加载；顶级分类在无 `parent` 参数时返回。
- 文案语言：依赖 `Accept-Language`；前端请求需设置 `Accept-Language` 头或在服务层统一注入。

## 验收标准（Acceptance Criteria）
- 能获取顶级分类与完整分类树；
- 产品详情包含 `main_image_data` 与公开 `gallery_images`；
- 批量导入支持 xlsx/csv，错误行可读；
- 空态：无分类/产品时返回空数组，前端正确渲染空结果。

## 测试用例（Test Cases）
- 分类：顶级、子分类、tree 结构完整性与顺序（`order`）
- 产品：`slug` 查找、`is_active` 过滤、`Accept-Language` 切换 `category_name`
- 导入：必需列缺失、空值处理、部分成功 207

## 时序图（Sequence）
```mermaid
sequenceDiagram
  participant UI
  participant FE as Frontend Service
  participant BE as DRF API
  UI->>FE: 请求分类树
  FE->>BE: GET /categories/tree
  BE-->>FE: 200 JSON 树
  FE-->>UI: 渲染分类与产品筛选
```
