# Error Handling Strategy

统一前后端错误处理与用户反馈策略，提升健壮性与可维护性。

## 后端（Django + DRF）
- 统一错误响应体
  - 格式：`{ code, message, details? }`
  - 字段错误（400）：`{ field: ["error msg"] }`（保持 DRF 兼容）
- 错误码规范（示例）
  - `auth_failed`、`permission_denied`、`not_found`、`rate_limited`、`invalid_payload`、`unsupported_media`
- 异常映射
  - `ValidationError` → 400；`PermissionDenied` → 403；`NotAuthenticated` → 401；`Throttled` → 429
- 本地化
  - 根据 `Accept-Language` 返回本地化 `message`
- 日志
  - 4xx 作为 warn（按需），5xx 作为 error，记录 `path, method, user, ip, payload-hash`

## 前端（Vue + Axios）
- Axios 拦截器
  - 401：清理本地状态并在非登录页回首页
  - 429：以警告级展示，禁用按钮的二次提交；可显示倒计时
  - 400 字段错误：逐字段弹出 `ElMessage.error` 或高亮表单项
  - 5xx：通用错误提示语 + 重试入口
- 表单组件规范
  - 校验在前（长度、格式），与后端规则一致
  - 提交按钮在 pending 时置灰 + loading
- 重试与降级
  - 幂等请求允许自动重试（指数退避，最多 2 次）
  - 数据不可用时显示空态与“刷新/重试”

## 示例响应
```json
{ "code": "rate_limited", "message": "提交过于频繁，请稍后再试" }
```

## 验收
- 常见错误路径均有清晰提示
- 字段错误与全局错误区分显示
- 无敏感信息泄露到前端或日志
