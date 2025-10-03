# DDD Overview & Agent Navigation

本页是所有 DDD 相关文档的导航入口，帮助你或自动化 Agent 快速定位当前上下文所需的信息，避免一次读取大量文件，降低 token 消耗。

## 1. 文档地图
- **统一语言**：`docs/GLOSSARY.md`
- **上下文目录**：`docs/ddd/contexts.md`
- **聚合规格（逐步完善）**：
  - Catalog：`docs/ddd/aggregates/catalog.md`
  - Cart：`docs/ddd/aggregates/cart.md`
  - Communication：`docs/ddd/aggregates/communication.md`
  - Content：`docs/ddd/aggregates/content.md`
  - Media：`docs/ddd/aggregates/media.md`
  - Identity：`docs/ddd/aggregates/identity.md`
- **模块规格**：`docs/modules/spec-*.md`
- **API 契约**：`docs/API.md`
- **Agent 模板**：
  - Context Agent：`docs/agents/CONTEXT_AGENT.md`
  - Integration Agent 模板（位于 `docs/agents/`，用于跨上下文验证）
  - Ops Agent 模板（位于 `docs/agents/`，用于部署与质量治理）

> 操作准则：在启动任一 Agent 会话前，先阅读本页并依照导航加载需要的文件，确保最小化上下文读取范围。

## 2. Agent 使用指南
### 2.1 Context Agent
1. 查阅 `docs/ddd/contexts.md` 中的上下文条目，确认职责、依赖与推荐聚合文档。
2. 阅读对应的聚合规格（如 `aggregates/catalog.md`）与模块规格 `docs/modules/spec-*.md`。
3. 依据 `docs/agents/CONTEXT_AGENT.md` 的流程执行：
   - 梳理领域模型与不变量
   - 实现或重构代码
   - 编写/更新测试
   - 更新文档、ADR、CHANGELOG
4. 仅在必要时加载其他上下文资料，保持上下文隔离，降低 token 使用。

### 2.2 Integration Agent
- **启动条件**：当前任务涉及两个及以上上下文的接口协作、事件联动或契约测试。
- **必读资料**：
  - `docs/ddd/contexts.md` 的依赖矩阵
  - `docs/.github/workflows/integration-ci.yml`
  - `docs/TESTING.md` 与涉及上下文的聚合规格
- **交付物**：契约测试执行结果、跨上下文问题列表、回归验证报告。

### 2.3 Ops / Quality Agent
- **启动条件**：需要发布、部署、监控或执行安全与质量审计。
- **必读资料**：
  - `docs/DEPLOYMENT.md`
  - `docs/OPERATIONS.md`
  - `docs/SECURITY.md`
  - `docs/SECURITY_CHECKLIST.md`
- **交付物**：部署记录、监控与验收结论、反馈给相关 Context Agent 的整改项。

## 3. 快速启动流程
1. **选择上下文**：在 `contexts.md` 中找到目标上下文条目。
2. **加载必要文档**：
  - 统一语言：`docs/GLOSSARY.md`
  - 目标上下文聚合规格：`docs/ddd/aggregates/<context>.md`
  - 关联模块规格：`docs/modules/spec-frontend-*.md`、`docs/modules/spec-backend-*.md`、`docs/modules/security-module.md`
  - 补充文档：`docs/API.md`、`docs/SECURITY.md`、`docs/SECURITY_CHECKLIST.md`、`docs/TESTING.md`、`docs/OPERATIONS.md`、`docs/DEPLOYMENT.md`
3. **执行 Agent 模板**：根据 `CONTEXT_AGENT.md` 的 checklist 逐步产出代码、测试、文档。
4. **记录决策**：如有关键架构或业务决策，更新 `docs/adr/`。
5. **集成与交接**：必要时通知 Integration/Ops Agent 进行契约测试、部署。

## 4. 扩展计划
- 基础：为每个上下文定义领域事件与依赖矩阵，并将结果记录在 `docs/ddd/contexts.md`，确保后续里程碑共享一致的上下文视图。
- M2（CMS 核心）：完成 Content、Media、Identity 的聚合规格与 `docs/modules/spec-*.md` 交叉引用，覆盖内容管理、媒体权限与鉴权流程。
- M3（前端页面与交互）：完善 Cart、Communication 聚合规格及其前后端模块规格，支撑采购清单与客户留言等前端页面交付。
- M4（多语言）：校对 `docs/ddd/aggregates/`、`docs/modules/` 与 `docs/I18N.md` 的多语言策略，明确各上下文的文案与回退规则。
- M5（测试与安全）：在 `docs/agents/` 补全 Integration/Ops 模板，并将补充文档（`docs/API.md`、`docs/SECURITY.md`、`docs/SECURITY_CHECKLIST.md`、`docs/TESTING.md`、`docs/OPERATIONS.md`、`docs/DEPLOYMENT.md`）与上下文需求映射，形成可复用的引用清单。

## 5. 使用准则

### 5.1 文档与代码加载策略
- **确定目标上下文**：在 `docs/ddd/contexts.md` 中定位任务所属上下文，记录其聚合规格与模块规格路径。
- **构建加载清单**：为当前会话创建一个显式的文件列表（例如 `context_manifest.md`），只包含：
  - `docs/GLOSSARY.md`
  - 对应的 `docs/ddd/aggregates/<context>.md`
  - 该上下文在 `docs/modules/` 下的前后端规格文件
  - 本任务涉及的补充文档（例如 API、Security、Testing、Operations、Deployment 章节）
- **按清单加载**：在 Agent 提示或自动化脚本中，仅调用文件读取接口加载清单内的文件与相关代码目录（如 `backend/cms/` 中与该上下文对应的模块），避免一次性读取整个仓库。
- **处理完成立即卸载**：任务结束后，释放内存中的文件内容或关闭打开的文件句柄，准备下一上下文的独立会话。

### 5.2 执行流程约束
- 严格按照第 3 节“快速启动流程”执行建模、实现、测试与文档更新步骤。
- 当识别到跨上下文依赖或部署需求时，立即切换到 Integration Agent 或 Ops Agent，并加载第 2 节指定的资料集合。
- 完成交付后，及时更新 `docs/adr/`、`CHANGELOG.md` 以及对应的聚合规格和模块规格，确保知识库与实现一致。

遵循以上准则即可在保持高自动化效率与低 token 消耗的同时，完整执行本页定义的操作路线。
