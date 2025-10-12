# Identity Context Aggregate Specification

> 导航：先阅读 `docs/ddd/overview.md`；按 `docs/ddd/context_manifests/identity.manifest.md` 的最小加载清单执行。

## 1. 领域目标
提供统一的身份认证与会话管理，支撑 Session+CSRF 的安全策略，并为其他上下文提供权限判定、用户资料与审计基础。

## 2. 聚合根与实体
- **User（聚合根）**
  - 标识：`id`
  - 关键属性：`username`、`email`、`password`（散列）、`first_name`、`last_name`、`roles`、`is_active`、`last_login`、`username_last_modified`
  - 不变量：`username`、`email` 唯一；`is_active=True` 才能登录；用户名一年内只能修改一次（参考 `User.can_modify_username()`）。
- **Session（实体）**
  - 使用 Django Session 表和 Cookie 机制表示；与 `User` 一对多。
  - 关键属性：`session_key`、`user_id`、`expire_date`。
- **PasswordResetToken（规划）**
  - 为找回密码等功能提供一次性 token。

## 3. 值对象
- **Credentials**：封装登录所需的 `username/email + password`。
- **AuthResult**：封装登录结果（成功用户、失败原因、需要的动作）。
- **ProfileUpdatePayload**：限制可更新字段（`first_name`、`last_name`、`phone`、`company`）。

## 4. 领域服务
- **AuthenticationService**
  - 功能：支持用户名或邮箱登录，校验密码，返回 `AuthResult`。
  - 业务：使用 `django.contrib.auth.authenticate`；记录失败原因并提供本地化信息。
- **SessionService**
  - 功能：建立、刷新、销毁 Session；在登出时清理。
- **UserProfileService**
  - 功能：更新用户资料、校验字段、控制用户名修改频率。
- **CsrfProtectionService（依赖框架）**
  - 功能：确保前端请求携带 `csrftoken` Cookie 与 `X-CSRFToken` 头。

## 5. 仓储（Repository）
- `UserRepository`
  - 接口：`find_by_username_or_email(identifier)`、`create_user(data)`、`update_user(user, data)`、`set_last_login(user)`。
- `SessionRepository`
  - 接口：`create_session(user, request)`、`destroy_session(request)`、`refresh_session(request)`。

## 6. 领域事件
- `UserAuthenticated`
  - 触发：登录成功；载荷含 `user_id`、`login_at`、`ip_address`。
  - 消费者：`Ops` 记录审计；`Cart` 触发购物车合并。
- `AuthenticationFailed`
  - 触发：登录失败达到阈值（规划）；载荷含 `identifier`、`reason`。
  - 消费者：安全监控、速率限制服务。
- `SessionExpired`
  - 触发：Session 过期或主动登出；载荷含 `user_id`、`expired_at`。
  - 消费者：`Frontend` 清理状态；`Ops` 写入日志。
- `ProfileUpdated`
  - 触发：用户资料更新；载荷含 `user_id`、`changed_fields`。
  - 消费者：`Communication` 更新联系信息、`Content` 更新展示。

## 7. 应用服务（ViewSet / API）
- `UserViewSet`（位于 `backend/core/views.py`）
  - `POST /api/users/register/`：注册，返回用户数据。
  - `POST /api/users/login/`：登录，支持用户名或邮箱。
  - `POST /api/users/logout/`：退出，销毁 Session。
  - `GET /api/users/me/`：查询当前用户；用于前端 `checkAuth()`。
  - `PATCH /api/users/update-profile/`：更新资料；字段受限。
  - `PATCH /api/users/update-username/`：更新用户名（含一年一次限制）。
- 前端协作：`frontend-app/src/services/auth.ts`、`frontend-app/src/stores/auth.ts`、`frontend-app/src/services/api.ts`。

## 8. 不变量与业务规则
- 登录、注册接口临时禁用 CSRF 检查（`request._dont_enforce_csrf_checks`），但正式环境应启用并通过前端 CSRF 注入机制配合。
- 登录失败需返回明确错误（用户名不存在、密码错误、邮箱不存在），便于前端展示。
- `update_username` 必须验证唯一性、修改频率，并记录 `username_last_modified`。
- Profile 更新仅允许预定义字段，防止越权。
- 所有认证接口需考虑速率限制与暴力破解防护（规划）。

## 9. 交互与依赖
- **依赖 `core.User` 模型**：作为聚合根实现；可能扩展自定义字段与权限。
- **被谁依赖**：所有上下文在访问 API 前检查 Session；`Cart` 在登录后合并；`Communication` 关联用户留言；`Content/Media` 后台管理需角色控制。
- **框架依赖**：Django Auth、Session、CSRF 中间件；`frontend` 依赖 Axios 拦截器与 Pinia 状态管理。

## 10. 测试与验收清单
- 单元测试：注册/登录成功与失败分支；用户名修改频率限制；Profile 更新字段校验。
- 契约测试：`POST /api/users/login/`、`POST /api/users/logout/`、`GET /api/users/me/`、`PATCH /api/users/update-profile/`、`PATCH /api/users/update-username/`。
- 集成测试：前端 `checkAuth()`、自动重定向；登录后购物车合并；登出清理。
- 安全测试：CSRF 流程、Session 固定攻击防护（换 Session ID）、暴力破解速率限制（规划）。
- 自动化验证（2025-10-10）：
  - `backend/core/tests.py::LoginAPITestCase` 使用测试账号 `test_login_user` 验证成功登录与密码错误返回。
  - 运行命令：
    ```bash
    .venv/bin/python manage.py test core.tests.LoginAPITestCase
    ```
    期望输出 `Ran 2 tests ... OK`；失败时检查登录端点 `user-login` 是否可用并确认错误文案。
- 测试账号策略：
  - 仅在测试数据库中创建用户，用户名 `test_login_user`、密码 `StrongPass!234`。
  - 若需在手动脚本（如 `test_login.py`）中复现成功登录，可先在本地数据库执行 `python manage.py shell` 创建相同账号或运行上述测试命令以自动生成。

## 11. 重构行动项
- 将登录/注册接口恢复 CSRF 校验，结合前端令牌；记录 ADR。
- 引入角色/权限矩阵，与 `docs/modules/security-module.md` 对齐。
- 支持多因素认证或密码重置流程（未来可选）。
- 为登录失败、会话过期等事件建立审计日志，供 Ops Agent 使用。
- 在前端抽象 `src/modules/identity/` 组件，包含登录、注册、用户资料、权限守卫。
