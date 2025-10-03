# Code Review Checklist

## 设计与架构（Design & Architecture）
- 职责单一：模块是否只做一件事？
- 边界清晰：接口/层次边界、依赖方向是否合理？
- 可扩展性：是否为未来变化保留了合理的扩展点？

## 可读性与一致性（Readability & Consistency）
- 命名清晰、注释必要、文档更新（模块规格与 API）
- UI/UX 一致：空态/加载/错误态是否规范？
- 风格一致：遵循 ESLint/Prettier、PEP8 等

## 健壮性与安全（Robustness & Security）
- 错误处理：是否有统一的错误处理与用户提示？
- 输入校验：前后端是否一致？
- 权限/鉴权：是否遵循 `security-module.md`？
- 信息泄露：日志中无敏感数据

## 性能与可观测性（Performance & Observability）
- 关键路径是否存在明显低效？
- 日志、指标、追踪是否可用？

## 测试与发布（Tests & Release）
- 是否有足够的单元/集成/UI 测试？
- CI 是否通过？
- 变更是否更新 `CHANGELOG.md` 并具备回滚方案？
