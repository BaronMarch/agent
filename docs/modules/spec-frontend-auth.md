# Frontend Spec: 身份认证（Auth）

基于 `frontend-app/src/services/auth.ts`、`src/services/api.ts`、`src/stores/auth.ts`，以及页面 `views/登录.vue`、`views/注册.vue`、`views/user/UserCenter.vue`。

## 路由（Routes）
- 登录：`/login` → `views/登录.vue`
- 注册：`/register` → `views/注册.vue`
- 用户中心：`/user/*` → `views/user/UserCenter.vue`（侧栏导航 + 嵌套路由）

## 状态（Pinia Store: auth）
- 源：`src/stores/auth.ts`
- State：
  - `user: User | null`
  - `isAuthenticated: boolean`
- Getters：
  - `currentUser`
  - `isLoggedIn`
- Actions：
  - `setUser(user)`：设置用户并 `localStorage.setItem('user_data')`
  - `clearAuth()`：清空状态与本地 `user_data`，并移除 `access_token`（为 Session 方案预留）
  - `checkAuth()`：`GET /api/users/me/`（`credentials:'include'`）以 Session 验证登录态，成功时写入 `user_data`

## 服务（Services）
- 源：`src/services/auth.ts`、`src/services/api.ts`
- `apiClient`：
  - `withCredentials: true`（携带 Cookie，用于 Session 方案）
  - 请求拦截：若存在 `csrftoken` Cookie，则注入 `X-CSRFToken`
  - 响应拦截：`401` 时清理本地并（若非登录页）重定向到 `/`
- Auth API：
  - `POST /api/users/login/` → 登录，返回 `{ message, user }`
  - `POST /api/users/register/` → 注册，返回 `{ message, user }`
  - `POST /api/users/logout/` → 退出（清理 Session），本地也清理 `access_token`
  - `GET /api/users/me/` → 当前用户信息（用于会话检查）

## 页面交互（UI/UX）
- 登录页：
  - 表单：`username`、`password`
  - 成功：调用 `useAuthStore().setUser(user)`，跳转首页或用户中心
  - 失败：Toast 显示后端错误
- 注册页：
  - 表单：`username,email,password,first_name?`
  - 成功：同登录，或跳转登录页
- 用户中心访问守卫：
  - 在 `UserCenter.vue` 的 `onMounted()` 中，若 `!isAuthenticated` 跳转到 `/login`

## i18n（Keys）
- 登录/注册表单的 label、占位与错误提示
- 头部用户展示：角色名 `user.roles.*`

## 验收标准（Acceptance Criteria）
- Session + CSRF 生效：登录后 `GET /api/users/me/` 可返回用户信息；未登录返回 `401`
- 登录/注册/退出流程顺畅。本地状态与 LocalStorage 同步
- `401` 时拦截器处理，不在登录页时回首页

## 测试（Tests）
- 成功/失败登录、注册
- `checkAuth()` 在 Cookie 有效与失效时的分支
- 401 响应的拦截与跳转
