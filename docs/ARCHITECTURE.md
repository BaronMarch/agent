# 架构总览（Architecture Overview）

本项目采用前后端分离架构（Frontend-Backend Separation）：
- 前端（Frontend）：Vue 3 + Vite + TypeScript + Element Plus + Pinia + vue-router + vue-i18n
- 后端（Backend）：Django 5 + Django REST Framework（DRF）
- 数据库（Database）：开发（SQLite），生产（PostgreSQL）
- 存储（Storage）：本地 `media/`；生产建议对象存储（Object Storage, e.g. S3+CDN）
- 认证（Auth）：遵循当前实现方案（See API.md），此处不强制指定（JWT/Session 均可）

## 目录结构（Repository Layout）

- `backend/`：Django 项目与应用（含 `cms/`、`core/` 等）
- `frontend-app/`：Vue 3 应用（`src/`、`public/`、`vite.config.ts`）
- `staticfiles/`、`media/`：静态与媒体目录（开发环境）
- `docs/`：项目文档（本文件与其他指南）
- `Spec/`、`devplan/`：规范与需求/计划文档（历史与依据）

## 运行时数据流（Runtime Data Flow）

1. 浏览器（Browser）在前端路由（vue-router）内导航。
2. 前端通过 Axios 调用后端 REST API（DRF）。
3. 后端视图（Views）经 ORM 访问数据库（DB）。
4. 媒体资源通过媒体库（Media Library）上传与访问。

```mermaid
flowchart LR
  A[Browser
  (Vue3)] -- Axios --> B[DRF API
  (Django)]
  B -- ORM --> C[(DB)]
  B -- Media --> D[(Object Storage/CDN)]
```

## 模块边界（Module Boundaries）

- 后端（Backend）
  - `cms/`：内容管理（Content Management）模型、序列化、管理后台扩展
  - `core/`：通用能力（Common Utilities）、基础配置
  - `urls.py`：统一路由注册（URL Routing）
  - `settings.py`：环境配置（Settings & Env）

- 前端（Frontend）
  - `src/router/`：路由与导航守卫（Routing & Guards）
  - `src/stores/`：状态管理（State via Pinia）
  - `src/locales/`：多语言（i18n）
  - `src/views/`、`src/components/`：页面与组件

## 关键决策（Key Decisions）

- 参见 `docs/decision-log.md` 与 [DECISIONS.md](./DECISIONS.md)
- 生产数据库选型 PostgreSQL；开发默认 SQLite
- 前端使用 Element Plus，统一 UI 规范与交互

## 相关文档（Related Docs）

- [README.md](./README.md)
- [BACKEND.md](./BACKEND.md)
- [FRONTEND.md](./FRONTEND.md)
- [API.md](./API.md)
- [DATABASE.md](./DATABASE.md)
- [SECURITY.md](./SECURITY.md)
