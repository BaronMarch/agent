# 接口规范（API Specification）

- 风格（Style）：RESTful（Django REST Framework）
- 版本（Versioning）：`/api/v1/*`
- 鉴权（Auth）：当前采用 Session + CSRF 方案（前端通过 Cookie 携带会话，使用 `X-CSRFToken` 头）

## 通用约定（Conventions）
- 请求与响应均为 `application/json`
- 分页（Pagination）：`page`、`page_size`（可按 DRF 配置）
- 过滤（Filtering）与排序（Ordering）：统一使用查询参数
- 错误格式（Errors）：`{ code, message, details? }`

## 鉴权方案（Authentication: Session + CSRF）

前端使用 `axios` 客户端（见 `frontend-app/src/services/api.ts`）：
- `withCredentials: true` 以携带会话 Cookie
- 请求拦截器：若存在 `csrftoken` Cookie，则注入 `X-CSRFToken` 头
- 响应拦截器：当响应为 `401` 时，清理本地用户信息并（非登录页）跳转首页

端点规范（按当前实现约定）：
- `POST /api/users/login/`：登录，会话写入 Cookie；响应含 `{ message, user }`
- `POST /api/users/logout/`：登出，清除会话；前端做本地清理
- `GET /api/users/me/`：获取当前用户信息（用于会话校验）

安全注意：
- 需要修改数据的请求必须附带 `X-CSRFToken`，源自 `csrftoken` Cookie
- 跨域访问请在后端启用并配置 `django-cors-headers` 的允许来源

## 端点（Endpoints）示例占位
- Auth：登录、刷新、登出（按现有实现）
- 内容（CMS）：内容列表、详情、创建、更新、删除
- 媒体（Media）：上传、列举、删除

## 文档（API Docs）
- 推荐集成 OpenAPI（Swagger）：`drf-spectacular` 或 `drf-yasg`（后续如采用将在此处更新）

## 相关文档（Related Docs）
- [BACKEND.md](./BACKEND.md)
- [SECURITY.md](./SECURITY.md)
- [I18N.md](./I18N.md)

---

## 常见错误码（Common Error Codes）
- 200 OK：请求成功
- 201 Created：资源创建成功
- 207 Multi-Status：批量导入部分成功（参见 `spec-backend-products.md`）
- 400 Bad Request：参数或负载错误（含字段级校验错误）
- 401 Unauthorized：未认证或会话失效（前端拦截器会处理）
- 403 Forbidden：已认证但无权限
- 404 Not Found：资源不存在
- 415 Unsupported Media Type：上传类型不被支持
- 429 Too Many Requests：命中速率限制（如留言限速）
- 500 Internal Server Error：服务器错误

## 示例：登录（Session + CSRF）
请求：
```http
POST /api/users/login/ HTTP/1.1
Content-Type: application/json
```
```json
{ "username": "demo", "password": "Secret123!" }
```
响应（200）：
```json
{
  "message": "登录成功",
  "user": {
    "id": 1,
    "username": "demo",
    "email": "demo@example.com",
    "first_name": "Demo",
    "last_name": "User",
    "role": "customer",
    "email_verified": true,
    "date_joined": "2024-01-01T00:00:00Z"
  }
}
```
失败（401）：
```json
{ "code": "auth_failed", "message": "用户名或密码错误" }
```

## 示例：创建留言（Message）
请求：
```http
POST /api/messages/ HTTP/1.1
Content-Type: application/json
```
```json
{
  "name": "张三",
  "email": "zhangsan@example.com",
  "phone": "13800138000",
  "company": "测试公司",
  "content": "关于产品功能的咨询"
}
```
成功（201）：返回 `Message` 对象（后端会注入 `ip_address`，登录态自动绑定 `user`）。
失败（400 字段错误）：
```json
{ "email": ["请输入有效的邮箱地址"], "name": ["姓名至少需要2个字符"] }
```
失败（429 限速开启时）：
```json
{ "code": "rate_limited", "message": "提交过于频繁，请稍后再试" }
```

## 示例：上传媒体（Media）
请求（multipart）：
```http
POST /api/media/ HTTP/1.1
Content-Type: multipart/form-data; boundary=xxx
```
表单字段：`file`, `name`, `file_type=image|video|document`, `is_public=true|false`, `product=<id?>`

成功（201）：
```json
{
  "id": 100,
  "name": "产品展示图1",
  "file_url": "/media/gallery/valves_xxx.jpg",
  "thumbnail_url": "/media/gallery/valves_xxx.jpg",
  "file_type": "image",
  "uploaded_by": 1,
  "uploaded_by_username": "admin",
  "is_public": true,
  "created_at": "2025-09-10T10:30:00Z"
}
```
失败（400 体积/类型校验）：
```json
{ "file": ["文件大小不能超过10MB"] }
```
