# 前端指南（Frontend Guide）

前端基于 Vue 3、Vite、TypeScript 与 Element Plus，使用 Pinia 管理状态、vue-router 管理路由、vue-i18n 进行国际化。

## 依赖与脚本（Dependencies & Scripts）

参见 `frontend-app/package.json`：
- 运行：`npm run dev`
- 构建：`npm run build`
- 预览：`npm run preview`

## 目录结构（Project Layout）

- `frontend-app/src/`
  - `router/`：路由与导航守卫（Routing & Guards）
  - `stores/`：Pinia 状态（State）
  - `views/`：页面（Views）
  - `components/`：通用组件（Components）
  - `locales/`：多语言资源（i18n Locales）
  - `services/`：API 封装（Axios）与业务服务（Services）

## 接口与错误处理（API & Errors）

- 基础地址（Base URL）：通过环境变量 `VITE_API_BASE` 配置
- 拦截器（Interceptors）：统一处理鉴权头与错误提示
- 超时与重试（Timeout & Retry）：可基于业务需求在封装层实现

## UI 规范（UI Conventions）

- 组件库：Element Plus
- 样式：SCSS + BEM 推荐
- 响应式：媒体查询断点与栅格系统

## 国际化（i18n）

- 工程组织：按模块维护语言包，避免单文件过大
- 术语与译名：参见 [GLOSSARY.md](./GLOSSARY.md)

## 相关文档（Related Docs）
- [DEVELOPMENT.md](./DEVELOPMENT.md)
- [API.md](./API.md)
- [I18N.md](./I18N.md)
- [STYLEGUIDE.md](./STYLEGUIDE.md)
