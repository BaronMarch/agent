# 项目总览（Overview）

本项目是企业官网（Corporate Website）与内容管理系统（CMS）的综合解决方案，前后端分离：
- 后端（Backend）：Django 5（Django REST Framework）
- 前端（Frontend）：Vue 3 + Vite + TypeScript + Element Plus
- 数据库（Database）：本地默认 SQLite，生产使用 PostgreSQL
- CI/CD：GitHub Actions

更多规范参见：`Spec/服务规范.md`、`Spec/本地项目软件工程规范.md`。

## 快速开始（Quick Start）

- 后端（backend/）
  1) 创建并激活 Python 虚拟环境（Virtualenv）
  2) 安装依赖：`pip install -r backend/requirements.txt`
  3) 迁移数据库：`python backend/manage.py migrate`
  4) 运行开发服务：`python backend/manage.py runserver`

- 前端（frontend-app/）
  1) 安装依赖：`npm install`
  2) 开发启动：`npm run dev`
  3) 构建产物：`npm run build`

注意：敏感配置使用 `.env`（Environment Variables），请参考 `backend/.env` 与 `frontend-app/.env` 示例说明。

## 文档导航（Documentation Index）

- 架构与开发
  - [ARCHITECTURE.md](./ARCHITECTURE.md)
  - [DEVELOPMENT.md](./DEVELOPMENT.md)
  - [BACKEND.md](./BACKEND.md)
  - [FRONTEND.md](./FRONTEND.md)
  - [DATABASE.md](./DATABASE.md)
  - [API.md](./API.md)
  - [I18N.md](./I18N.md)
  - [SECURITY.md](./SECURITY.md)
  - [TESTING.md](./TESTING.md)
  - [DEPLOYMENT.md](./DEPLOYMENT.md)
  - [OPERATIONS.md](./OPERATIONS.md)
  - [STYLEGUIDE.md](./STYLEGUIDE.md)

- 项目治理
  - [DECISIONS.md](./DECISIONS.md)（索引，引用 `docs/decision-log.md`）
  - [CHANGELOG.md](./CHANGELOG.md)
  - [GLOSSARY.md](./GLOSSARY.md)
  - [ROADMAP.md](./ROADMAP.md)（与 `docs/ Spec Ver 1.0.1.md` 对齐）
  - [SPEC.md](./SPEC.md)（规格总汇，引用 `Spec/` 与 `devplan/`）

- 运维手册（Playbooks）
  - 目录：`docs/PLAYBOOKS/`
  - 值班（On-call）、事故响应（Incident Response）、发布与回滚（Release & Rollback）、备份恢复（Backup & Restore）

- 模块文档（Modules）
  - 目录：`docs/modules/`
  - 各子系统/功能独立文档，便于分模块开发与查验

## 路线图（Roadmap）

参见 [ROADMAP.md](./ROADMAP.md) 与 `docs/ Spec Ver 1.0.1.md`。

## 许可证（License）

（根据项目实际情况填写）
