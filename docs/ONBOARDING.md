# Onboarding Guide

本指南帮助新成员在 1 小时内完成环境搭建、运行与基本贡献。

## 环境准备（15min）
- 安装依赖：
  - Python 3.11+、Node 18+、Git、Docker（可选）
- 克隆仓库并阅读：`docs/README.md`、`ARCHITECTURE.md`
- 配置环境变量：复制 `backend/.env.example`（如无可参考 `DEVELOPMENT.md` 中示例）

## 启动项目（20min）
- 后端（`backend/`）
  - `pip install -r requirements.txt`
  - `python manage.py migrate && python manage.py runserver`
- 前端（`frontend-app/`）
  - `npm install && npm run dev`
- 验证：
  - 打开前端开发地址（一般 `http://localhost:5173`）
  - 后端 API 健康检查 `http://localhost:8000/admin/`（如已创建超管）

## 开发任务（15min）
- 创建分支：`feature/<short-desc>`，参见 `BRANCHING.md`
- 选取一个模块规范（`docs/modules/*`）中的小任务按规范完成
- 本地自检：
  - 前端：`npm run build`
  - 后端：`python manage.py check` 与迁移检查
- 调整依赖：如需更新 `backend/requirements.txt`，执行 `make sync-env-doc`（或 `make check-env-doc` 验证）以同步 `docs/ENVIRONMENT.md`。

## 提交贡献（10min）
- 创建 PR：参考 `CONTRIBUTING.md` 与 PR 模板
- 走查：按 `CODE_REVIEW_CHECKLIST.md`

## 常见问题
- 端口冲突：调整前端 dev server 端口或后端端口
- 跨域问题：检查 `backend/settings.py` 中 `CORS_ALLOWED_ORIGINS`
- CSRF：确保请求具备 `X-CSRFToken`（见 `frontend-app/src/services/api.ts`）
