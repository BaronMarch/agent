# Security Module（安全模块）

## 范围（Scope）
- 认证、授权、权限模型（RBAC）
- 客户端与服务端安全基线（CSRF、CORS、会话、速率限制、审计）

## 前端（Frontend）
- 会话与 CSRF
  - 通过 `apiClient` 携带 Cookie：`withCredentials: true`
  - 若存在 `csrftoken` Cookie，自动注入 `X-CSRFToken` 头（见 `frontend-app/src/services/api.ts`）
  - `401` 响应：拦截器清理本地状态并在非登录页回到首页
- 路由与可见性
  - 受保护路由需登录（参考 `views/user/UserCenter.vue` 的守卫）
  - UI 组件按角色最小化展示（RBAC：仅展示允许的操作）
- 存储与泄漏防护
  - 避免在 `localStorage` 存储敏感信息；仅缓存非敏感 `user_data`
  - 文件上传前进行前置校验（大小、类型），与后端白名单对齐

## 后端（Backend）
- 会话与 CSRF
  - 采用 Session + CSRF；修改类请求必须校验 CSRF
  - 端点：`/api/users/login/`、`/api/users/logout/`、`/api/users/me/`（详见 `docs/API.md`）
- CORS
  - 启用 `django-cors-headers` 并精确配置 `CORS_ALLOWED_ORIGINS`
- 权限与认证
  - DRF `permission_classes`：读多开放、写需认证（`IsAuthenticated`）
  - 针对 `CartViewSet`、`MediaViewSet` 的写操作强制登录
- 速率限制（Rate Limiting）
  - 留言创建：受 `settings.ENABLE_RATE_LIMITING` 控制的 IP 限流（5 分钟内最多 3 次），错误文案按 `Accept-Language` 本地化
- 媒体安全
  - 上传大小 ≤ 10MB；类型白名单（图片/视频/文档）
  - 私有资源建议走签名 URL（生产）
- 审计与日志
  - 记录登录/登出、失败的认证、重要数据操作（导入/删除媒体、权限变更）

## 参考（References）
- `docs/API.md`（鉴权方案与端点）
- `docs/SECURITY.md`（安全基线）
