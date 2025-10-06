# 发布手册（Release Playbook）

## 准备（Preparation）
- 变更合并完成、测试通过
- 版本号与发布说明（Changelog）
- 确认 `.github/workflows/backend-ci.yml`、前端/集成流水线最近一次运行通过
- 备份数据库与媒体（参见 `backup-restore.md`），记录备份位置
- 校验环境变量：`DJANGO_SECRET_KEY`、`DATABASE_URL`、CORS/CSRF 配置已同步

## 执行（Execution）
1. 打包与构建：
   - 后端：`python manage.py collectstatic --noinput`
   - 前端：`npm run build --prefix frontend-app`
2. 数据库迁移：`python manage.py migrate --noinput`
3. 部署变更与健康检查：
   - 更新容器/进程
   - 运行 `python manage.py check`
   - 运行核心测试脚本：`python manage.py test cms.tests.test_cart_communication`
   - 前端执行 `npm run test --prefix frontend-app`

## 验收（Validation）
- 核心用例、监控指标、日志检查
- 记录部署窗口、负责人、验证结果至 `DDD.md`
- 若发现问题，参考 `rollback.md` 启动回滚流程
