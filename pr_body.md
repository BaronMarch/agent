feat(identity): add domain User aggregate and tests

## 概述
在 Identity 上下文引入最小可测的领域层实现：一个 timezone-aware 的 `User` 聚合（domain 层）及对应的单元测试。保留早期实验实现 `ddd_user.py` 作为备份，避免对现有 Django ORM 造成破坏性修改。

## 变更文件（新增）
- `backend/core/ddd_user.py`
  说明：早期 / 备份实现，用于历史对比或回退参考（非生产使用）。
- `backend/core/domain/user.py`
  说明：领域层 User 聚合（timezone-aware），包含工厂方法、密码校验与序列化辅助。
- `backend/core/tests/test_user_model.py`
  说明：针对 domain User 的最小单元测试（pytest）。

## 主要内容（What）
- 新增 domain 层 `User` 聚合，聚焦领域逻辑（字段与业务行为）：
  - 字段：`id`, `username`, `email`, `hashed_password`, `roles`, `created_at`（带时区）
  - 方法：`create()`（工厂方法）、`verify_password()`（密码验证）、`to_dict()`（测试/序列化辅助）
- 保留一份早期实现 `ddd_user.py` 作为备份，不替换现有 Django 模型文件，避免破坏性变更。
- 添加了针对上述聚合的最小 pytest 单元测试，确保行为可验证且可重复。

## 为什么要这样做（Why）
- 将业务核心（领域逻辑）从 Django ORM 解耦，按 DDD 把“业务本体”放在 domain 层，便于单元测试与快速迭代。
- 支持“按上下文（context）”独立开发与测试，降低对其它模块的运行时依赖，提高开发速度与可测性。
- 该最小可测单元将作为模板，便于后续在其它上下文（Catalog、Cart、Content、Media、Communication）复用同样流程。

## 本地测试（How tested）
在本地虚拟环境中运行（示例操作）：
```bash
python -m venv .venv
source .venv/bin/activate
pip install pytest
pytest backend/core/tests/test_user_model.py -q
```
测试结果：`3 passed`（本地通过）

> 说明：本次测试为该领域的局部单元测试，避免触发整个仓库的测试收集（仓库其他 heavy 依赖可能导致全量测试收集失败）。

## 回归风险与防护（Risk & Mitigation）
- **风险等级：低**
  本次变更仅为新增文件，不修改现有数据库迁移或 Django ORM 模型，主应用路径不受影响。
- **可能的回归点：**
  - 若后续合并并添加 Adapter/ORM 映射，错误的映射可能导致持久化/数据不一致。
  - CI 如果默认跑全量测试，仓库中的其他未满足依赖项可能导致 CI 假阳性失败，需在 CI 层做分片或按域运行。
- **防护措施：**
  1. 本 PR 仅包含 domain 层与单元测试（无迁移/设置改动），合并风险最小。
  2. 在 CI 中为本 PR 建议只运行受影响的单元测试（或新增按 context 的测试分片）。
  3. 若引入 Adapter，先在独立分支中完成并运行集成测试，再合并到主线。
  4. 保持备份文件 `ddd_user.py` 不删除，必要时用于回退或参考。
- **回滚策略：**
  - 若出现问题，可通过关闭 PR 或 revert 合并提交回退改动；对于生产影响，按常规回滚流程回退部署并修复后重试合并。

## 合并后可选的验证步骤（Post-merge checks）
1. 在 dev 环境运行一次 domain-level smoke-test（验证基本 API/服务能返回预期结构）。
2. 检查应用日志中是否出现异常（与新 domain 无关的错误应单独评估）。
3. 若添加 Adapter，进行一次迁移前的 dry-run（确保迁移安全）。

## 后续建议（Next steps）
1. 编写 Adapter/Repository 层（薄层），把 Domain `User` 映射到 Django ORM（即实现持久化适配器）。
2. 将本次“domain + tests + adapter”模式模板化，复制到其它上下文（Catalog、Cart、Content、Media、Communication）。
3. 在 CI 中实现按 Context 的测试分片（只运行受影响的 tests），避免全量收集失败阻塞。
4. 考虑把生成-测试-PR 的流程部分自动化（agent runner），以提高跨上下文复制效率。

## Checklist（合并前建议）
- [x] 新增單元測試並在本地通過
- [ ] CI/Workflow（如存在）已能按域運行或不會因全量測試失敗阻止合併
- [ ] 指定合適 reviewer（建議：後端維護者 + DDD 設計者）
- [ ] 若合併，考慮在後續 commit 中加入 Adapter（如果需要持久化）

## 備註（Notes）
- 本實現使用了確定性哈希用於測試（示例/測試用法：`sha256(username + password)`）。此實現僅用於單元測試示例，不適合生產環境。生產請使用行業推薦的安全哈希（argon2 / bcrypt / PBKDF2 等）。
- 建議 reviewer 重点关注领域边界与 Adapter 设计（不在本 PR 中实现 Adapter 是故意的最小化策略）。


