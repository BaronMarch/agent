# 风格与流程规范（Styleguide）

## 代码（Code Style）
- 前端：ESLint + Prettier（Vue/TS 规则）
- 后端：PEP8（可选引入 flake8/ruff）

## 提交与分支（Commits & Branches）
- Conventional Commits：`feat|fix|docs|refactor|test|chore`
- 分支：`main`/`develop`/`feature/*`/`hotfix/*`

## PR 审查（Code Review）
- 可读性、边界条件、错误处理、日志与监控、测试覆盖率

## 设计与 UX（Design & UX）
- UI 组件一致性、空态/加载/错误态场景覆盖

## 相关文档（Related Docs）
- [DEVELOPMENT.md](./DEVELOPMENT.md)
- [FRONTEND.md](./FRONTEND.md)

---

## 前端规范（Frontend Style）
- 语言与框架：Vue 3 + TS；组合式 API（`<script setup lang="ts">`）
- 目录约定：
  - `src/components/` 原子与复合组件；单组件单文件（SFC）
  - `src/views/` 页面；只编排，不堆业务逻辑
  - `src/stores/` Pinia；拆分按领域，避免“万能 store”
  - `src/services/` 纯函数/API 客户端；不得依赖 UI
- 命名与可读性：
  - 组件名帕斯卡式：`ProductCard.vue`；props/emit 使用明确类型
  - 样式使用 SCSS + BEM；禁止内联样式
- UI 状态清单：
  - 必有 Loading/Empty/Error/Success 四态
  - 表单：校验消息、禁用态、重复提交防护
  - 图片：占位图与错误降级

## 后端规范（Backend Style）
- 视图（Views）：细粒度、短小；复杂逻辑下沉到 Service/Serializer/Model 方法
- 序列化（Serializers）：字段校验完备；读写字段分离；必要的衍生字段注释来源
- 分页与过滤：统一使用 DRF 的分页与过滤后端；默认 `page_size≤50`
- 错误：统一响应体（见 `docs/ERROR_HANDLING.md`）
- 日志：关键操作分级记录（见 `docs/OBSERVABILITY.md`）

## 提交信息（Commit Messages）
- 规范：Conventional Commits
- 示例：
  - `feat(cart): add mergeWithServer to reconcile local and remote`
  - `fix(media): reject >10MB uploads with 400 and clear message`
  - `docs(api): add login/message/media examples`

## 组件与文件约定（Conventions）
- 组件导出默认名与文件同名；禁止在组件内直接调用路由跳转（交给外层）
- Store 仅做状态与纯操作；副作用放到 service 层
- Service 不依赖 UI；错误上抛，由调用方统一处理

## UI 规范（Element Plus）
- 表单项：`label-width` 对齐；`size="large"` 用于主流程按钮
- 交互反馈：成功用 `ElMessage.success`，失败用 `ElMessage.error`；避免静默失败

## 交叉引用（Cross Links）
- `docs/modules/*` 各模块“可直接开写”规范
- `docs/API.md` 鉴权与错误码
- `docs/SECURITY_CHECKLIST.md` 上线前核对
